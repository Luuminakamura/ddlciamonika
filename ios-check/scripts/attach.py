"""Add native sources to a new sibling copy of the generated host directory."""

from pathlib import Path
import argparse, shutil, re, plistlib
from pbxproj import XcodeProject

native = Path(__file__).resolve().parents[1] / "native"


def attach(source, dest, target):
    source = source.resolve()
    if dest.exists() or source in dest.resolve().parents:
        raise ValueError("Choose a new destination outside the input folder")
    projects = list(source.glob("*.xcodeproj"))
    if len(projects) != 1:
        raise ValueError("Expected one Xcode project at host root")
    project = projects[0].name + "/project.pbxproj"
    original = XcodeProject.load(str(source / project))
    obj = original.get_target_by_name(target)
    if not obj or obj.productType != "com.apple.product-type.application":
        raise ValueError("Choose the iOS application target")
    shutil.copytree(source, dest, symlinks=True)
    # The engine ships TLS unit-test fixtures, including development keys.
    # Remove only this test tree in the generated copy, never the trust store.
    tests = dest / 'base/lib/python2.7/future/backports/test'
    if tests.exists():
        if tests.is_symlink() or not tests.resolve().is_relative_to(dest.resolve()):
            raise ValueError('External test directory')
        shutil.rmtree(tests)
    path = dest / project
    if not path.resolve().is_relative_to(dest.resolve()) or path.is_symlink():
        raise ValueError("External project")
    shutil.copytree(native, dest / "CLNative")
    # renios 7.8.7 ships libpython2.7.a but its Release prototype can still name 3.9.
    if (dest / "prebuilt/release/libpython2.7.a").exists():
        data = path.read_text()
        if "-lpython" not in data:
            raise ValueError("Unrecognized Python link settings")
        path.write_text(re.sub(r"-lpython[0-9.]+", "-lpython2.7", data))
    info = dest / "Info.plist"
    if info.is_file():
        if info.is_symlink():
            raise ValueError("External plist")
        metadata = plistlib.loads(info.read_bytes())
        if metadata.get("NSAppTransportSecurity", {}).get("NSAllowsArbitraryLoads"):
            raise ValueError("Review the host ATS settings before linking")
    app = XcodeProject.load(str(path))
    for file in sorted((dest / "CLNative").glob("*.swift")):
        if not app.add_file(str(file.resolve()), target_name=target):
            raise ValueError("Failed to link " + file.name)
    for k, v in {
        "SWIFT_VERSION": "5.0",
        "CLANG_ENABLE_MODULES": "YES",
        "IPHONEOS_DEPLOYMENT_TARGET": "15.0",
        "DEAD_CODE_STRIPPING": "NO",
        "GCC_SYMBOLS_PRIVATE_EXTERN": "NO",
        "STRIP_INSTALLED_PRODUCT": "NO",
        "ALWAYS_EMBED_SWIFT_STANDARD_LIBRARIES": "YES",
    }.items():
        app.set_flags(k, v, target_name=target)
    app.add_other_ldflags(
        ["$(inherited)", "-Wl,-export_dynamic"]
        + (["-lsharpyuv"] if (dest / "prebuilt/release/libsharpyuv.a").is_file() else [])
        + ["-Wl,-u,_cl_" + symbol for symbol in ("start", "poll", "free", "cancel", "drop")],
        target_name=target,
    )
    app.save()
    loaded = XcodeProject.load(str(path))
    if not loaded.get_target_by_name(target):
        raise ValueError("Re-open failed")
    print(path.parent)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("dest", type=Path)
    ap.add_argument("target")
    args = ap.parse_args()
    attach(args.source, args.dest, args.target)
