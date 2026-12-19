# OCR-05P-M1-V4 Final Live Verification

Result **PASS**. Both live API translations completed with the R2 preset, including one after controlled worker recovery.

## Source identity

- Branch `ocrmanga/sugoi-ja-en-only`.
- Initial and final HEAD `d7ede06e605a52a8918929c13ae8b24a719ec3ba`.
- Initial and final working-tree SHA-256 `b5c560b09a30c0e89a55b66f8505ea8a211f87b69304eeac1497d0f7fd666c04`.
- Identity used the V3 algorithm. Both values matched V3.
- Reused V2's 27 passing regression tests and V3's passing native UI gate. No regression suites or UI verification were repeated.
- [V3 historical report](OCR-05P-M1-V3_FINAL_VERIFICATION_REPORT.md) remains intact. Its 48px UI default is outside the approved API preset.

## Live API preset

Started the owned `start_translator.bat` launcher with offline flags and existing cached models. Authenticated health reported offline mode true.

The exact submitted JSON was parsed with the same Config JSON validation used by the server. The parsed values were detector `ctd`, OCR `mocr`, translator `sugoi`, target `ENG`, inpainter `none`, upscale ratio null, revert upscaling false and colorizer `none`. The server forwards the parsed Config to the worker. No separate worker configuration dump was available.

- First authenticated streaming request returned HTTP 200, terminal frame 0 and a successfully decoded 960 × 540 RGBA PNG (44,716 bytes).
- Live logs showed MangaOCR loading on CUDA, `ModelMangaOCR` inference and `SugoiTranslator` translating into English.
- The parsed config and worker logs establish the requested preset and actual OCR and translation execution. The worker log did not independently print every config field.

## Controlled worker recovery

- Terminated only verification-owned worker PID 37424 (venv launcher PID 40604).
- A request after termination produced terminal frame 2, as expected for the deliberately dead worker. This request triggered recovery.
- Replacement worker PID 26580 (venv launcher PID 28552) became ready. Authenticated health reported status ok, alive true, locked false, degraded false, recovering false and restarts 1.
- A distinct subsequent request with the same preset returned HTTP 200, terminal frame 0 and a decoded 960 × 540 RGBA PNG (44,716 bytes).
- Across both successful requests, logs contained six MangaOCR inference records and two Sugoi execution records. No 48px OCR records appeared.

## Cleanup

Stopped only the verification-owned launcher and its process tree. Ports 8000 and 8001 had no remaining listeners. Final source identity matched the initial identity. No source edits, regression reruns, installations, downloads or Git mutations were performed. No authentication secrets are included.
