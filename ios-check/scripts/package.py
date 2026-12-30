"""Only package an unsigned, device-only build produced locally by Xcode."""
import os
import hashlib
from pathlib import Path
import plistlib
import re
import struct
import subprocess
import sys
import tempfile
import zipfile


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def device(path, kind=2):
    with path.open('rb') as f:
        magic, cpu, _, filetype, count, size, _, _ = struct.unpack('<8I', f.read(32))
        check((magic,cpu,filetype)==(0xfeedfacf,0x100000c,kind), 'Expected thin ARM64 Mach-O kind %d, found %x %x %d' % (kind,magic,cpu,filetype))
        check(0 < size <= 16777216 and count <= size//8, 'Invalid load commands')
        data = f.read(size)
    check(len(data)==size, 'Truncated load commands')
    cursor = 0
    platform = None
    for i in range(count):
        cmd, n = struct.unpack_from('<II',data,cursor)
        check(n>=8 and cursor+n<=size, 'Invalid command size')
        if cmd==0x25 and kind==6:
            # MetalANGLE in renios 7.8.7 uses LC_VERSION_MIN_IPHONEOS.
            # Accept only the legacy iOS framework case, never the app.
            check(n==16 and platform is None, 'Invalid legacy platform command')
            platform = 2
        if cmd==0x32:
            check(platform is None, 'Conflicting platform commands')
            check(n>=24, 'Short LC_BUILD_VERSION')
            platform = struct.unpack_from('<I',data,cursor+8)[0]
        if kind==2:
            check(cmd!=0x1d, 'Unexpected code signature')
        cursor += n
    check(cursor==size and platform==2, 'Only physical iOS builds allowed')


def resource(app, path):
    check(not path.is_symlink(), 'Unexpected symlink')
    if path.relative_to(app).as_posix() == 'base/lib/python2.7/certifi/cacert.pem':
        check(hashlib.sha256(path.read_bytes()).hexdigest() ==
              'fa883829ebb8cd2a602f9b21c1f85de24cf47949d520bceb1828b4cd1cb6906c',
              'Unexpected certifi trust bundle')
        return
    check(path.suffix.lower() not in
          {'.rpa','.exe','.dll','.mobileprovision','.appex','.p12','.pem','.keystore','.key','.pfx'},
          'Unexpected resource type '+path.suffix[:12])


def thin_device(binary, kind=2):
    # Some XCFrameworks retain a universal container after Xcode embedding.
    # Strip only extra device ARM slices on the unsigned build, before ZIP.
    with binary.open('rb') as f:
        fat = f.read(4) in (b'\xca\xfe\xba\xbe', b'\xca\xfe\xba\xbf')
    if fat:
        archs = subprocess.check_output(['xcrun','lipo','-archs',binary],text=True).split()
        check('arm64' in archs and set(archs) <= {'arm64','armv7','armv7s','arm64e'},
              'Unexpected universal architecture')
        with tempfile.TemporaryDirectory(dir=binary.parent) as tmp:
            out = Path(tmp)/'arm64'
            subprocess.run(['xcrun','lipo',binary,'-thin','arm64','-output',out],check=True)
            device(out,kind)
            out.chmod(binary.stat().st_mode & 0o777)
            out.replace(binary)
    device(binary,kind)


def inspect(app):
    check(app.is_dir() and app.suffix=='.app' and not app.is_symlink(), 'Missing app')
    p = plistlib.loads((app/'Info.plist').read_bytes())
    check(p['CFBundleIdentifier']=='br.clivre.ios.probe3' and p['CFBundlePackageType']=='APPL','Bundle')
    check(p['CFBundleSupportedPlatforms']==['iPhoneOS'] and p['MinimumOSVersion']=='15.0','Platform')
    check(not p.get('NSAppTransportSecurity'), 'Unexpected ATS settings')
    for path in app.rglob('*'):
        resource(app,path)
    for name in ('main.py','game/script.rpyc','game/python-packages/clios/native.py','lib/python2.7/ctypes/__init__.pyo'):
        check((app/'base'/name).stat().st_size>0, name)
    check(Path(p['CFBundleExecutable']).name==p['CFBundleExecutable'],'Executable')
    exe = app/p['CFBundleExecutable']
    check(os.access(exe,os.X_OK),'Not executable')
    thin_device(exe)
    symbols = subprocess.check_output(['xcrun','dyld_info','-exports',exe],text=True)
    for symbol in ['cl_start','cl_free','cl_cancel','cl_poll','cl_drop']:
        check(re.search(r'\b_'+symbol+r'\b',symbols), 'Missing dynamic export '+symbol)
    libs = app/'Frameworks'
    binaries = [exe]+list(libs.glob('*.dylib'))+[f/f.stem for f in libs.glob('*.framework')]
    for binary in binaries:
        if binary!=exe:
            thin_device(binary,6)
        lines = subprocess.check_output(['xcrun','otool','-L',binary],text=True).splitlines()
        for line in lines[1:]:
            dep = line.strip().split(' (')[0]
            if dep.startswith(('/System/Library/','/usr/lib/')):
                continue
            check(dep.startswith('@rpath/') and libs.is_dir() and
                  (libs/dep[7:]).resolve() in binaries,'Unresolved dynamic dependency')


def package(app, dest):
    app = app.resolve()
    inspect(app)
    check(not dest.exists() and app not in dest.resolve().parents,'Choose a new output')
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        archive = Path(tmp)/'device.ipa'
        prefix = 'Payload/'+app.name+'/'
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
            for f in sorted(app.rglob('*')):
                z.write(f,prefix+str(f.relative_to(app)))
        with zipfile.ZipFile(archive) as z:
            check(z.testzip() is None and all(n.startswith(prefix) for n in z.namelist()),'ZIP integrity')
            info = plistlib.loads(z.read(prefix+'Info.plist'))
            check((z.getinfo(prefix+info['CFBundleExecutable']).external_attr>>16)&0o111,'Lost executable flag')
        archive.rename(dest)


if __name__=='__main__':
    package(Path(sys.argv[1]),Path(sys.argv[2]))
