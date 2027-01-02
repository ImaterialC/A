# Main `e4d2148` Live Android 15 QA — Blocked on ADB Connectivity

- **Release:** `ImaterialC/Eris-Release@nightly` (`e4d214851fd5367f2d795b33c1e297399e405760`, `versionCode 970`)
- **Target Device:** MuMu #0 (`Eris_Test`, `127.0.0.1:16384`)
- **Status:** `BLOCKED` (ADB connectivity refused; no device changes made, `config.json` untouched)

## Downloaded Nightly Assets (SHA-256 Verified)
Both assets were downloaded cleanly into `D:\Eris-Artifacts\qa-e4d2148\` and match the expected digests:
- `eris-app-senbei-e4d2148.apk`: `c0cce2727c44e34e32cdb6176daaa15da146ff72fc161f42a9fc3741c2564c22` (MATCH)
- `liberis-arm64-v8a-e4d2148.so`: `36dc341dbb3e2d6dbcda4e8997e80e34e1638944a06a51cc8008a75d8747a49c` (MATCH)

## ADB Connectivity Evidence
- `C:/[Emulator]/MuMuPlayerGlobal/nx_main/adb.exe connect 127.0.0.1:16384` failed with:
  `cannot connect to 127.0.0.1:16384: No connection could be made because the target machine actively refused it. (10061)`
- `C:/[Emulator]/MuMuPlayerGlobal/nx_device/15.0/shell/adb.exe devices -l` returned an empty device list.
- `netstat -ano | grep -E "16384|16416|5555|7555"` returned no active listeners.

## Actions Not Taken
Per guardrails, the VM was **not** launched, rebooted, created, cloned, or deleted, and `D:\Eris` was untouched. Once MuMu #0 is running and listening on `127.0.0.1:16384`, the downloaded assets in `D:\Eris-Artifacts\qa-e4d2148\` are ready for immediate installation and QA.
