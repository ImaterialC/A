# OCR-05P-M1-V3 Final Live Verification

Result **FAIL**. The native UI rendered a translated image. The live worker used 48px OCR, and verification stopped before crash injection.

## Identity and regression evidence

- Repository `D:\OCRManga\manga-image-translator`, branch `ocrmanga/sugoi-ja-en-only`.
- Initial and final HEAD `d7ede06e605a52a8918929c13ae8b24a719ec3ba`.
- Initial and final working-tree SHA-256 `b5c560b09a30c0e89a55b66f8505ea8a211f87b69304eeac1497d0f7fd666c04`.
- Computed using `git diff --binary` bytes followed by each untracked path in status order, NUL, lowercase file SHA-256, LF. The tracked diff SHA-256 was `5fc755c23d4d65526f4dd2bd98e97867d671664523a7dc143442bde6e659b76c`.
- V2's 11 Sugoi and 16 lifecycle tests were reused as instructed. No suites were rerun.
- [V2 verification report](https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1-V2_VERIFICATION_REPORT.md)

## Live gates

| Gate | Status | Evidence |
|---|---|---|
| Authenticated native UI upload, translation and rendering | PASS | Started `start_translator.bat` with cached models. Authenticated through the UI, selected a synthetic Japanese PNG with Chrome DevTools `DOM.setFileInputFiles`, and clicked Start Translating. The worker translated three regions with Sugoi. The visible gallery image loaded from the generated final PNG with natural dimensions 960 × 540. |
| Live worker crash recovery | UNVERIFIED | The initial worker was PID 13568 (venv launcher PID 22980). No crash was induced after the OCR mismatch. No replacement PID or post-recovery translation was observed. |
| Effective offline configuration | FAIL | The worker logged `Model48pxOCR` during the UI translation. The required OCR was `mocr`. Offline mode was true in authenticated health details. The mismatch stopped verification. |

## Configuration evidence

| Setting | Required | Evidence from this run |
|---|---|---|
| Detector | ctd | UI selected ctd. |
| OCR | mocr | Live OCR log identified 48px. The UI omits OCR from its submitted configuration and the source default is 48px. |
| Translator | sugoi | Live Sugoi translation log. |
| Target | ENG | UI selected ENG and worker logged translation into English. |
| Inpainter | none | UI selected none. |
| Colorizer | none | Omitted by UI; source default is none. Effective value was not independently observed at runtime. |
| Upscale ratio | null | Omitted by UI; source default is null. Effective value was not independently observed at runtime. |

Installed model inventory was not used as proof of effective settings. No authentication secrets are included.

## Cleanup and disposition

Only verification-launched server and Chrome process trees were terminated. No listeners remained on ports 8000 or 8001. Final HEAD, working-tree identity and status matched the initial values. Existing reports were preserved. No source or test edits, dependency installs, model downloads, staging, commits, pushes or merges were performed. Normal runtime output includes the generated result and server log in ignored runtime locations.

The required mocr runtime configuration and live recovery remain open. Verification stopped on the unexpected OCR mismatch as instructed.
