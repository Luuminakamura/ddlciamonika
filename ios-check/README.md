# Conversa Livre · iOS offline bridge check

Isolated build check for the Swift input and local storage routes and the Ren’Py 7.8.7 ctypes adapter. No game, user data, network provider or signing identity. This test does not run MAS. Only a launch count is saved.

The dedicated branch uses the standard public macos-15-intel runner. A deliberate change to request.txt on ios-alpha2-public-check requests a build. Manual workflow_dispatch is also declared for use if registered on the default branch. No cache, artifact upload or release. Each run deletes its temporary output. Logs are public.

On macOS with Xcode and Python 3.10+ with pip, use the following command from the repository root for a personal, unsigned test package.

```sh
LOCAL_OUTPUT="$PWD/CLTest.ipa" bash ios-check/check.sh
```

Do not commit the result. Respect all engine and library license obligations before any redistribution. See the official [Ren’Py license](https://www.renpy.org/doc/html/license.html). The root license applies to original project code.
