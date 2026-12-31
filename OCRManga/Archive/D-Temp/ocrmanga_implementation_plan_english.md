# OCRManga | One-click ON/OFF implementation draft

December 19, 2026 · Windows, Chrome MV3, RawKuma, Sugoi via YOJET · Reference 0.2.1

**Product decision.** After initial installation, the user opens a RawKuma chapter and clicks the OCRManga icon once. Visible panels immediately enter the queue and results replace images in place. Click the icon once more to restore the original images, cancel jobs, and shut down processes started by OCRManga. YOJET remains running under user control.

**Scope of work.** This is a plan for the implementing agent. There are no product changes or live verification on Windows yet. The release version follows the latest source. The first priority is to complete one ON → translate → OFF → ON cycle on the target machine.

## 1. User experience contract

| Moment | What the user sees | Mandatory behavior |
|---|---|---|
| Initial installation | Per-user installer and Chrome's built-in consent if prompted | Locate the correct installation, install the local connector, check extension identity, and prepare recovery. No copying tokens, typing domains, or guessing ports. |
| OFF | Gray icon labeled OFF | No OCR, page monitoring, periodic checks, image downloads, or automatic startup. |
| Click while OFF | Badge `…` and tooltip "Preparing translator" | Give immediate feedback. Start or reuse backend, authenticate, check worker and YOJET automatically. Clicking again during preparation cancels startup. |
| ON | Badge `ON` and count of panels currently processing in tooltip | Active across all RawKuma chapter tabs in this profile. Prioritize visible tabs and panels. New chapters join automatically. Do not read images on other sites. |
| YOJET not ready | Badge `WAIT` and message "Waiting for YOJET. Click to stop." | Recheck economically while the user still wants ON. When ready, resume automatically without Refresh. |
| Click while ON or WAIT | Original images return immediately. Badge `…` then `OFF` | Cancel jobs and wait for confirmation that session-owned processes have stopped. Must still work when the backend has issues. |
| Failed | Badge `!` and brief cause with one recovery action | If startup fails, clean up session-owned processes. If shutdown fails, show "Not stopped yet" and make the next click retry OFF. |

Proposed defaults to test with the user are a global toggle per profile, OFF on a new Chrome session, and ON remaining active when switching chapters or when the MV3 service worker reloads within the same session. Closing one tab simply releases that tab's jobs. Diagnostics are available through Options. Remove the popup from the primary click.

## 2. Freeze reference before writing code

All 44 ZIP payload files match byte-for-byte with the 0.2.1 working copy used for this draft.

| Reference file | SHA-256 |
|---|---|
| `OCRManga(1).rar` | `c6263b66ec7756ea6016a0947910db9d2992a58d5fc889cde6a92526787cd01b` |
| `OCRManga-0.2.1-Patch.zip` | `75d06e2ca192cce49edefaee0c1712e8a6a1aa2c620ba3afcc99bc084dddac1e` |

1. Use the latest upload or latest working copy designated by the owner as the primary source. Compare against the 0.2.1 result. Do not overwrite new changes with old patches. If the latest source is not yet available, prepare tests on an isolated copy and mark integration as pending.
2. Inventory root, `ocrmanga-extension/`, and the separate repo `manga-image-translator/`, including untracked files. The active extension builds to `ocrmanga-extension/dist`. Do not mistakenly edit the old extension. Save Git status, diff, hashes, backups, and how to restore both trees.
3. Prove initial blockers. Manifest sets `default_popup`. Popup waits for a token and provides a single-image picker. Options asks for a manual origin. `start_translator.bat` runs the server in a console. `GET /health` 200 proves the API responds. Test worker readiness, pairing, and translation output separately.

## 3. Implementation order

### A. Complete ON and OFF before adding panel automation

**Extension.** Modify `public/manifest.json`, `src/background/service-worker.ts`, `src/shared/{storage,protocol,types}.ts`, popup, and options. Remove `action.default_popup` so `chrome.action.onClicked` receives clicks. Register listeners at the top level. Provide status via badge, tooltip, and brief reader messages. Do not require opening settings.

- Separate user intent (`desiredOn`) from actual state (`OFF, STARTING, WAITING, ON, STOPPING, ERROR`). Store session number and operation generation. Serialize intent changes, do not hold locks while awaiting network. Last decision wins. Reject results from stale generations.
- When the MV3 worker wakes back up, reconcile session state with the local connector. Do not spawn duplicate processes. Ensure the reconciliation alarm currently created on install/startup is only active when needed. When OFF, also reject requests from old ports.
- Make clicking OFF an explicit operation in `job-coordinator.ts`. Currently port disconnect only releases subscribers. Stop accepting jobs, abort fetches and queues, release every session subscriber, then use existing cancellation for jobs that are no longer used. Preserve shared jobs belonging to other clients. Ignore late results even if external inference cannot be stopped.

**Windows.** Primary proposal is Chrome Native Messaging with a dedicated OCRManga host. Test a minimal prototype on Chrome Windows first. Do not install permanent services or schedule Windows startup.

1. The installer registers the host in HKCU for the current user. Restrict `allowed_origins` to the correct installed extension ID. Verify the ID for unpacked builds, including when the folder moves. Do not guess the ID from screenshots. Ensure reinstall and uninstall restore previous registration. If the host is missing, direct to a single install-repair action.
2. Allow only fixed operations such as open session, get status, and close session through the trusted service worker. Do not accept shell commands, executable paths, URLs, or PIDs from pages. Use a verified local channel for automatic session-scoped authentication. Keep token, origin, and API access checks. Do not place the master token in bundles, URLs, logs, page content, or artifacts.
3. Use relative installation paths, `.venv` Python, GPU options, and the correct offline environment from the launcher. Avoid interactive consoles. Cross-process startup lock. Verify an already-active service before using it. If a port is occupied by a foreign process, stop with a clear message. Do not send credentials to a listener whose identity is unproven.
4. Record who started the backend and worker, process identity, generation, and active consumers. Track replacement workers via `server/instance.py`. In `server/main.py`, stop accepting jobs and respawns, shut down gracefully via a private control channel, then wait for the process to exit. Proposed timeout 10 seconds. If needed, terminate only verified session-owned processes not used by other clients. Never kill processes by port number or Python name.
5. Distinguish host disconnect from an OFF command. Test `connectNative` connections, session recovery, and a bounded grace period when Chrome crashes, the extension is disabled, or the connection drops. Ensure no processes are left behind. If the backend was started manually, display "OFF · external backend remains running". Never shut down YOJET or Toolkit.

### B. Discover an already-running YOJET

Work in `manga-image-translator/manga_translator/utils/sugoi_providers.py`, `manga_translator/translators/sugoi.py`, `server/main.py`, and `ocrmanga_check.py`. The extension only talks to OCRManga. Do not grant direct access to provider ports.

- For this user's automatic profile, prioritize YOJET. Respect explicit choices: CLI > environment > saved config > default. Distinguish old Toolkit defaults from explicit choices. Migrate old defaults reversibly. Do not overwrite custom configs or silently switch engines.
- Use trusted local configuration to locate the endpoint. Reference for YOJET is `C:\Tool\YOJET` and loopback `14467`. Verify process owner, configuration, model, `GET /status` equal to `READY`, `GET /config` for `ja → en`, then run a brief `POST /translate` check once per generation that needs verification. Do not send images for testing.
- Port `14366` seen active in logs is a Toolkit candidate. Port `14467` could also be used by another component. An open port alone is not enough. Do not send translation requests to a clipboard bridge. Do not change firewalls, ports, assets, external installations, or launch a second copy.
- Bound the duration of each check. When YOJET is not yet up, use progressive backoff up to a maximum of 30 seconds between checks. Stop checks on OFF. When identity changes, revalidate before new jobs and separate caches by fingerprint.

### C. Remove permission forms and translate directly on RawKuma

1. Declare minimal access to `https://rawkuma.net/*` and `https://cdn.rawkuma.com/*` in the manifest alongside required backend loopback access. Both already appear allowed in screenshots. Remove runtime permission prompts, domain forms, Grant/Revoke buttons, and unused broad optional patterns. Keep actual access checks. If Chrome revokes access, respect that decision and explain the constraint once. Do not pop up repeated prompts. Chrome's built-in consent on install or update still applies.
2. Match chapter structure and image URLs against valid actual examples. Run scripts only on supported reader main documents when ON. Inject into already-open tabs and handle new tabs, chapter navigation, and dynamic loading. Use one instance per document. No page reload needed. Do not inject into CDNs or other sites.
3. Reuse `src/content/{client,single-image}.ts`, `src/background/{image-fetcher,trust-validator,job-coordinator}.ts`, and the `vite.content.config.ts` pipeline. Monitor chapter images with `IntersectionObserver` and `MutationObserver`. Handle lazy loading, `currentSrc`, `srcset`, and reused elements. Skip logos, ads, avatars, thumbnails, and unready images. For unsupported canvas or iframe elements, state the limitation specifically.
4. Start with one active inference job and a bounded queue. Prioritize visible panels. Deduplicate by image identity and model. Preserve authentication, redirect validation, payload limits, cache policy, and idempotency. When the CDN fails, leave the original image and continue with other panels. Avoid unbounded retries.
5. Render results at original position and size without shifting the page. Preserve original state. On OFF, navigation, or source change, detach observers and listeners, remove overlays, revoke object URLs, and restore DOM without overwriting newer changes from the reader.

## 4. Mandatory acceptance tests to report

| ID | Scenario | Passing evidence |
|---|---|---|
| U01 | Clean profile and upgrade from 0.2.1 | After install, one icon click. Zero token/domain entry, zero permission prompts from extension UI, zero terminal, Refresh, Test, or Select actions. Record Chrome dialogs separately. |
| U02 | Backend off, YOJET already active, chapter open | One backend and one worker ready. Real translation appears in place without reload. Record time from click to first panel. |
| U03 | YOJET opened later or port occupied by another service | WAIT recovers automatically when YOJET is valid. Wrong service receives no text or credentials. No silent fallback. |
| U04 | OFF during startup, download, inference, and after results appear | Original images return. No new jobs, late results, polling, or leftover session-owned processes. YOJET remains usable. Record time to stop. |
| U05 | Manual backend and two tabs sharing images | Closing one tab does not cancel the other tab's jobs. OFF releases all tabs in the profile. Manual backend and other clients stay alive. |
| U06 | Rapid ON → OFF → ON, MV3 restart, Chrome crash, disable | Final decision is consistent. No duplicate or orphan processes. New Chrome session starts OFF. |
| U07 | Long scroll, chapter change, CDN denies access, unknown domain | Correct panels, no duplicates or layout shifts. Failed panels stay original. No repeated permission prompts or access expansion. |
| U08 | Missing host, wrong registration, auth rejected, worker fails to stop | Accurate message, no false success status or secrets in logs. OFF remains available when processes need cleanup. |
| U09 | Reinstall, path with spaces, and recovery | Build, app-owned registration, and original files can be restored. User changes remain intact. |

From the extension folder run `npm run typecheck`, `npm test`, `npm run build`. Inspect the built manifest and bundles. From the backend folder run with the appropriate `.venv` Python:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s test -p "test_server_lifecycle.py" -v
.\.venv\Scripts\python.exe -m unittest discover -s test -p "test_sugoi*.py" -v
```

Add new tests for the Windows host, cancellation, state transitions, DOM, and permission behavior. Repeat available configuration parity checks. Historical results of 47 extension tests and 42 Python tests with some dependencies mocked serve only as a baseline. Real tests must be distinguished from simulations. Report `PASS`, `FAIL`, or `NOT TESTED` per row with redacted evidence. Keep relevant M2.5 gate reporting.

## 5. Handover

- Deliver source changes for both repos including new files, built `dist`, tested installer and restorer, checksums, a one-page guide, and the U01–U09 test report. Include an emergency way to stop only app-owned processes if Chrome becomes unresponsive.
- Do not package `.venv`, `node_modules`, models, tokens, private logs, or junction targets. Do not clean up old installations. Do not mark ready for use until the ON → real result → OFF cycle is proven on Windows, Chrome, RawKuma, and YOJET.
- If there are conflicts with newer sources, explain the changed files and adapt the implementation. Separate reproduced issues from assumptions.

### Chrome implementation references

- [Action and popup behavior when icon is clicked](https://developer.chrome.com/docs/extensions/reference/api/action)
- [Native Messaging, Windows registration, and connection lifetime](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)
- [Declaring site access and Chrome warnings](https://developer.chrome.com/docs/extensions/develop/concepts/declare-permissions)