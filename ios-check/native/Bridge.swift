import UIKit
import Darwin

typealias Packet = [String: Any]
typealias Reply = (Packet) -> Void

func presenter() -> UIViewController? {
    let scenes = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
    var top = scenes.first { $0.activationState == .foregroundActive }?.windows.first { $0.isKeyWindow }?.rootViewController
    while let next = top?.presentedViewController { top = next }
    return top
}

func privateRoot() throws -> URL {
    let fm = FileManager.default
    var root = try fm.url(for: .applicationSupportDirectory, in: .userDomainMask,
                          appropriateFor: nil, create: true).appendingPathComponent("ConversaLivre", isDirectory: true)
    try fm.createDirectory(at: root, withIntermediateDirectories: true,
                           attributes: [.protectionKey: FileProtectionType.complete])
    var flags = URLResourceValues()
    flags.isExcludedFromBackup = true
    try root.setResourceValues(flags)
    return root
}

func local(_ p: Packet, _ pt: String, _ en: String, _ es: String) -> String {
    switch p["lang"] as? String {
    case "pt-BR": return pt
    case "es": return es
    default: return en
    }
}

final class Bridge {
    static let shared = Bridge()
    private let lock = NSLock()
    private var token = ""
    private var result: Data?
    // Main queue only. No drafts for credentials or profile editors.
    private var drafts: [String:String] = [:]
    var abort: (() -> Void)?
    private init() {
        NotificationCenter.default.addObserver(self, selector: #selector(background),
            name: UIApplication.didEnterBackgroundNotification, object: nil)
    }
    @objc func background(_ notification: Notification) {
        lock.lock()
        let id = token
        lock.unlock()
        cancel(id)
    }
    func cancel(_ id: String) {
        lock.lock()
        guard token == id, result == nil, !id.isEmpty else { lock.unlock(); return }
        result = Data(#"{"error":"cancel"}"#.utf8)
        lock.unlock()
        let stop = abort
        abort = nil
        stop?()
    }
    func take(_ id: String) -> Data? {
        lock.lock()
        defer { lock.unlock() }
        guard token == id else { return Data(#"{"error":"busy"}"#.utf8) }
        guard let data = result else { return nil }
        token = ""
        result = nil
        return data
    }
    func active(_ id: String) -> Bool {
        lock.lock()
        defer { lock.unlock() }
        return token == id && result == nil
    }
    func start(_ id: String, _ p: Packet) -> Bool {
        lock.lock()
        guard token.isEmpty else { lock.unlock(); return false }
        token = id
        lock.unlock()
        DispatchQueue.main.async {
            guard self.active(id) else { return }
            let done: Reply = { packet in
                DispatchQueue.main.async {
                    guard self.active(id) else { return }
                    self.abort = nil
                    self.lock.lock()
                    self.result = (try? JSONSerialization.data(withJSONObject: packet)) ?? Data("{}".utf8)
                    self.lock.unlock()
                }
            }
            self.handle(p, id, done)
        }
        return true
    }
    func handle(_ p: Packet, _ id: String, _ done: @escaping Reply) {
        guard UIApplication.shared.applicationState == .active else { done(["error":"inactive"]); return }
        switch p["op"] as? String {
        case "root":
            do { done(["path":try privateRoot().path]) } catch { done(["error":"storage"]) }
        case "input":
            guard let view = presenter() else { done(["error":"ui"]); return }
            let box = UIAlertController(title: "Conversa Livre", message: p["prompt"] as? String, preferredStyle: .alert)
            box.view.tintColor = UIColor(red: 0.72, green: 0.12, blue: 0.39, alpha: 1)
            let limit = min(4096, max(1, p["limit"] as? Int ?? 500))
            let draft = (p["draft"] as? String).flatMap { ["demo","chat"].contains($0) ? $0 : nil }
            box.addTextField { text in
                text.text = draft.flatMap { self.drafts[$0] } ?? (p["initial"] as? String)
                text.autocorrectionType = .no
                text.spellCheckingType = .no
                text.autocapitalizationType = .sentences
                text.clearButtonMode = .whileEditing
                text.smartQuotesType = .no
                text.smartDashesType = .no
                text.adjustsFontForContentSizeCategory = true
            }
            guard let field = box.textFields?.first else { done(["error":"ui"]); return }
            let save: () -> Void = { [weak field] in
                if let key = draft, let value = field?.text {
                    self.drafts[key] = String(value.prefix(4096))
                }
            }
            box.addAction(UIAlertAction(title: local(p,"Cancelar","Cancel","Cancelar"), style: .cancel) { _ in
                save()
                done(["error":"cancel"])
            })
            let submit = UIAlertAction(title: "OK", style: .default) { _ in
                if let key = draft { self.drafts.removeValue(forKey:key) }
                done(["text":field.text ?? ""])
            }
            let refresh: () -> Void = { [weak field, weak submit, weak box] in
                let count = field?.text?.utf16.count ?? 0
                submit?.isEnabled = count <= limit
                box?.message = (p["prompt"] as? String ?? "") + "\n\(count) / \(limit)"
            }
            field.addAction(UIAction { _ in refresh() }, for:.editingChanged)
            box.addAction(submit)
            refresh()
            abort = { [weak box] in
                save()
                box?.dismiss(animated: false)
            }
            view.present(box, animated: true)
        default: done(["error":"unsupported"])
        }
    }
}

@_cdecl("cl_start")
public func startCommand(_ key: UnsafePointer<CChar>, _ raw: UnsafePointer<CChar>) -> Int32 {
    guard let p = try? JSONSerialization.jsonObject(with: Data(bytes: raw, count: strlen(raw))) as? Packet else { return 0 }
    return Bridge.shared.start(String(cString: key), p) ? 1 : 0
}
@_cdecl("cl_poll")
public func pollCommand(_ key: UnsafePointer<CChar>) -> UnsafeMutablePointer<CChar>? {
    guard let data = Bridge.shared.take(String(cString: key)) else { return nil }
    return strdup(String(decoding: data, as: UTF8.self))
}
@_cdecl("cl_free")
public func releaseCommand(_ value: UnsafeMutablePointer<CChar>) { free(value) }

@_cdecl("cl_cancel")
public func cancelCommand(_ key: UnsafePointer<CChar>) {
    let id = String(cString: key)
    DispatchQueue.main.async { Bridge.shared.cancel(id) }
}

// Abandon both the operation and its unread packet if Ren'Py unwinds the caller.
@_cdecl("cl_drop")
public func dropCommand(_ key: UnsafePointer<CChar>) {
    let id = String(cString: key)
    DispatchQueue.main.async {
        Bridge.shared.cancel(id)
        _ = Bridge.shared.take(id)
    }
}
