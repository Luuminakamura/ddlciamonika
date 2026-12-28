# Developing Conversa Livre

The repository contains the source used for the experimental 0.3.3 bridge and clients. Use a separate game profile and synthetic conversations during development. Keep configuration files, provider credentials, pairing codes, exports and signing material outside the repository.

## Layout

| Directory | Purpose |
| --- | --- |
| `submod/ConversaLivre` | Windows Ren’Py client, UI and language catalog |
| `bridge` | Python HTTP bridge, dialogue, local storage, provider adapters and setup |
| `android/ConversaLivre` | MASL client and resources |
| `android/mobile.py`, `android/apk/session.py` | Mobile bridge and lifecycle |
| `android/recovered` | Recovered Smali for the Android application |
| `tests`, `auditoria` | Unit tests, local flows and route checks |

## Run from source

Use Python 3.12 with Tk. In an isolated environment, run from the repository root.

```sh
python -m pip install Pillow pypdf==6.21.4
python -B -m unittest discover -s tests
python -B auditoria/rotas.py
```

On a headless Linux host, run the unit suite under `xvfb-run -a`. On Windows the batch entry points are `configurar_api.bat`, `start_bridge.bat` and `teste_local.bat`. The demo uses scripted messages. Keep one local bridge running at a time. Do not expose its port to the network.

For static checks against a trusted local copy of MAS 0.12.20, use `python -B verify_mas.py "/path/to/Monika After Story/game"`. The script checks expression identifiers against dialogue references. Native testing still needs a game installation, backup, and checks for input, rendering, F8, affection, persistence and compatibility with other submods.

## Distribution builds

See [build instructions in Portuguese](RECONSTRUIR.md). Use CPython 3.14 to run `python -B build_release.py /path/to/bases`. The script verifies input digests before assembling the three Windows ZIPs and an **unsigned** intermediate APK in `dist/`. The original authenticated 0.2.11 runtime inputs are private and are not in this repository. A checkout alone supports source tests, but cannot reproduce the packaged runtimes independently. The old Gradle and Java files are historical references. The optional Smali path uses `--rebuild-dex`.

Use `verify_release.py` only with trusted packages. It loads code from them. Run `python -B auditoria/reproduzir.py` after assembling the distributions. The checks use synthetic data. The published APK is signed with the original release certificate. Never commit a signing key or place passwords in command arguments.

## Release checks

The second audit counted 304 complete, 218 partial and 13 untested planning entries out of 535, including test and documentation requirements. The 189 source tests were repeated against each Windows package's extracted modules. The signed APK's extracted Python modules ran 145 tests. These 901 executions include repeated cases and simulated providers. Neither native MAS nor MASL acceptance has been completed.

The updater queries GitHub's latest stable release. The four asset names match the selector, but pre-releases require manual downloads. Verify the four player assets against `SHA256SUMS.txt` from the same release, for example with `sha256sum -c SHA256SUMS.txt` or compare `Get-FileHash -Algorithm SHA256` results on Windows.
