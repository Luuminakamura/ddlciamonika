#!/bin/bash
set -euo pipefail
if [[ -d /Applications/Xcode_16.4.app ]]; then
  export DEVELOPER_DIR=/Applications/Xcode_16.4.app/Contents/Developer
fi
cd "${SIM_PROJECT:-$RUNNER_TEMP/probe-sim}"
test -s CLNative/Bridge.swift
device=$(xcrun simctl list devices available -j | python3 -c 'import json,sys
devices=json.load(sys.stdin)["devices"]
print(next(d["udid"] for r in sorted(devices,reverse=True) if "iOS-18-" in r for d in devices[r] if "iPhone" in d["name"]))')
echo "::notice::iOS 18 simulator selected"
xcrun simctl boot "$device" || xcrun simctl bootstatus "$device" -b
trap 'xcrun simctl shutdown "$device" || true' EXIT
xcodebuild -quiet -project CLTest.xcodeproj -scheme CLTest -configuration Debug -sdk iphonesimulator \
  -destination "generic/platform=iOS Simulator" -derivedDataPath "$RUNNER_TEMP/sim-build" \
  PRODUCT_BUNDLE_IDENTIFIER=br.clivre.ios.probe3 ARCHS=x86_64 ONLY_ACTIVE_ARCH=NO ENABLE_DEBUG_DYLIB=NO \
  CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" build
echo "::notice::Simulator Debug build complete"
app="$RUNNER_TEMP/sim-build/Build/Products/Debug-iphonesimulator/CLTest.app"
xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" "$app"
id=br.clivre.ios.probe3
for count in 1 2; do
  xcrun simctl launch "$device" "$id"
  dir="$(xcrun simctl get_app_container "$device" "$id" data)/Library/Application Support/ConversaLivre"
  for attempt in {1..45}; do
    if [[ -f "$dir/ready" ]] && grep -Eq "\"count\":[ ]*$count[}]" "$dir/probe.json"; then break; fi
    sleep 1
  done
  test -f "$dir/ready" && grep -Eq "\"count\":[ ]*$count[}]" "$dir/probe.json" || { echo "::error::No Swift root or persisted launch count $count"; exit 1; }
  echo "::notice::RenPy ctypes Swift root and launch count $count verified"
  sleep 2
  xcrun simctl terminate "$device" "$id"
done
