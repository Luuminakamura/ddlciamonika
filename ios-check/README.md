# Conversa Livre · Alpha 3 standalone check

Offline Ren’Py 7.8.7 and Swift input/launch counter test, independent of MAS and DDLC. No network provider, credentials or external game files. Original test code is available for personal use, modification and relinking with compatible replacement libraries under their respective licenses. See NOTICE.txt.

Only the verified standalone IPA, notices and checksum are retained for 21 days. Download the Actions artifact while signed into GitHub and extract it before personal signing. No release. The simulator check runs separately after delivery.

On macOS with Xcode and Python 3.10+ with pip, run from the root of this branch:

```sh
LOCAL_OUTPUT="$PWD/CLTest.ipa" bash ios-check/check.sh
```

Trigger only by explicit request.txt update on ios-alpha3-device in this public repo. No paid runner. No signing certificate.

For an explicit device request, put a single line starting with `device ` followed by a unique description in ios-check/request.txt on the test branch. Any other request runs only the simulator. The downloadable 9abf311 artifact is tied to that commit and expires separately. The manual button requires registration on the default branch. Keep all private sources out of this branch.
