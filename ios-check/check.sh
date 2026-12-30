#!/bin/bash
# Disposable, offline probe. Only public inputs. No credentials or signing.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy PYTHONDONTWRITEBYTECODE=1
if [[ $(uname) == Darwin ]]; then
  if [[ -d /Applications/Xcode_16.4.app ]]; then
    export DEVELOPER_DIR=/Applications/Xcode_16.4.app/Contents/Developer
  fi
  xcodebuild -version
  echo "::notice::$(xcodebuild -version | head -1)"
  sdk=$(xcrun --sdk iphoneos --show-sdk-path)
  xcrun swiftc -parse-as-library -target arm64-apple-ios15.0 -sdk "$sdk" -swift-version 5 -emit-object native/Bridge.swift -o "$tmp/Bridge.o"
  echo "::notice::Swift ARM64 object compiled"
fi
python3 -m pip --disable-pip-version-check install --no-cache-dir --only-binary=:all: --no-deps --require-hashes -r wheel-hashes.txt --target "$tmp/packages"
export PYTHONPATH="$tmp/packages"
fetch(){
  if [[ -n ${LOCAL_SDK_FILES:-} ]]; then
    cp "$LOCAL_SDK_FILES/$1" "$tmp/$1"
  else
    curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "https://github.com/renpy/renpy/releases/download/7.8.7.25031702/$1" -o "$tmp/$1"
  fi
  (cd "$tmp" && printf '%s  %s\n' "$2" "$1" | shasum -a 256 -c -)
}
fetch renpy-7.8.7-sdk.tar.bz2 65466068af7c181a143f13d84b0ddf7a6aa58dd8d26e7ccd97cdcadecabcae5a
fetch renpy-7.8.7-renios.zip faaabec4ec65efa8803a5a7222f6e40183c5fe8354c1ee4eeb78e978826cee86
tar -xjf "$tmp/renpy-7.8.7-sdk.tar.bz2" -C "$tmp"
engine="$tmp/renpy-7.8.7-sdk"
unzip -q "$tmp/renpy-7.8.7-renios.zip" -d "$engine"
modules="$tmp/CLTest/game/python-packages/clios"
mkdir -p "$modules"
cp native.py "$modules/"
touch "$modules/__init__.py"
cp script.rpy "$tmp/CLTest/game/"
cp ios-icon.png "$tmp/CLTest/ios-icon.png"
env -u PYTHONPATH "$engine/renpy.sh" "$tmp/CLTest" compile
env -u PYTHONPATH "$engine/renpy.sh" "$engine/launcher" ios_create "$tmp/CLTest" "$tmp/project" >"$tmp/create.log"
python3 scripts/attach.py "$tmp/project" "$tmp/linked" CLTest
cd "$tmp/linked"
cp "$engine/LICENSE.txt" "$tmp/linked/base/RENPY-LICENSE.txt"
cp "$OLDPWD/NOTICE.txt" "$tmp/linked/base/"
test -s base/game/script.rpyc
test -s base/game/python-packages/clios/native.py
test -s base/lib/python2.7/ctypes/__init__.pyo
grep -Fq 'Bridge.swift in Sources' CLTest.xcodeproj/project.pbxproj
for name in start poll cancel drop free; do
  grep -Fq -- "-Wl,-u,_cl_$name" CLTest.xcodeproj/project.pbxproj
done
echo "::notice::Ren'Py 7.8.7, CLTest, ctypes and Swift source references checked"
cd - >/dev/null
if [[ $(uname) != Darwin ]]; then echo 'Project only. Apple SDK required.'; exit 2; fi
# Emit only compiler diagnostics, stripping absolute paths and control characters.
diagnose(){
  python3 - "$tmp/build.log" <<'PYTHON'
import re, sys
seen=set()
for line in open(sys.argv[1],errors='replace'):
    if not re.search(r'error:|ld:|undefined symbols|referenced from:|clang:|fatal error|error::|failed|unavailable|could not|invalid|Traceback|CalledProcessError|Error:|assertion failed|^ValueError',line,re.I):
        continue
    line = re.sub(r'(?:/[^\s/:]+)+/', '',line.strip())
    line = re.sub(r'[^A-Za-z0-9_ .:,()<>+@#=-]',' ',line)[:320]
    if line not in seen and len(seen)<12:
        print("::error::"+line)
        seen.add(line)
PYTHON
}
/usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName CL Alpha 3" "$tmp/linked/Info.plist"
if [[ ${SIM_ONLY:-} == 1 ]]; then
  mv "$tmp/linked" "$RUNNER_TEMP/probe-sim"
  unset SDL_AUDIODRIVER SDL_VIDEODRIVER PYTHONPATH
  bash simulator.sh >"$tmp/build.log" 2>&1 || {
    status=$?
    grep '^::notice::' "$tmp/build.log" || true
    diagnose
    exit "$status"
  }
  grep '^::notice::' "$tmp/build.log"
  exit 0
fi
xcodebuild -quiet -project "$tmp/linked/CLTest.xcodeproj" -scheme CLTest -configuration Release \
  -sdk iphoneos -destination 'generic/platform=iOS' -derivedDataPath "$tmp/build" \
  PRODUCT_BUNDLE_IDENTIFIER=br.clivre.ios.probe3 ARCHS=arm64 ONLY_ACTIVE_ARCH=NO \
  CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" build >"$tmp/build.log" 2>&1 || { status=$?; diagnose; exit "$status"; }
echo "::notice::Xcode device target built"
app="$tmp/build/Build/Products/Release-iphoneos/CLTest.app"
python3 scripts/package.py "$app" "$tmp/CLTest.ipa" >"$tmp/build.log" 2>&1 || { diagnose; exit 1; }
echo 'Unsigned device IPA validated: iOS, ARM64, exports, libraries, Payload and CRC'
digest=$(shasum -a 256 "$tmp/CLTest.ipa" | cut -d" " -f1)
echo "::notice::ARM64 IPA validated. SHA256 $digest"
if [[ -z ${GITHUB_ACTIONS:-} && -n ${LOCAL_OUTPUT:-} ]]; then
  test ! -e "$LOCAL_OUTPUT"
  cp "$tmp/CLTest.ipa" "$LOCAL_OUTPUT"
fi
if [[ ${GITHUB_ACTIONS:-} == true ]]; then
  out="$RUNNER_TEMP/verified"
  mkdir "$out"
  cp "$tmp/CLTest.ipa" "$out/ConversaLivre-iOS-Alpha3-Prova.ipa"
  cp "$engine/LICENSE.txt" "$out/RENPY-LICENSE.txt"
  cp NOTICE.txt "$out/"
  (cd "$out"; shasum -a 256 *.ipa >SHA256SUMS.txt)
  mv "$tmp/linked" "$RUNNER_TEMP/probe-sim"
fi
