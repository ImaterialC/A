# OCR-05P-R2 — OCRManga Architecture and Reliability Plan
**Reconstructed reference edition — 2026-12-18**

> Provenance: The original approved `implementation_plan(2).md` is no longer visible in Library. This document reconstructs its decisions from the previously read R2 artifact, the project handovers, the M1 verification reports, and the owner's subsequent decisions. It is **not a byte-for-byte recovery**, not R3, and does not introduce a new architecture approval cycle. Where a literal R2 detail could not be recovered, the document explicitly calls for checking the accepted local source rather than treating an assumed detail as a verified contract.

**Current checkpoint:** M0 approved; M1 accepted at the exact reported local working-tree identity; M2 authorized next. The owner explicitly instructed that nothing be committed and to proceed directly. No stage, commit, push, merge, fork, submodule conversion, release, or publication is authorized.

**Agent use:** Read this plan and implement only the active milestone. Do not repeat completed M0/M1 planning or regression verification when the accepted source identity is unchanged. M2 implementation is authorized, not M3–M8 implementation.

---

## 1. Goal and product boundaries

Deliver a maintainable, free, local-first Japanese-to-English manga image translation system for Google Chrome, using the validated local Sugoi backend and locally cached MangaOCR and CTD models.

- Reuse the existing Python inference pipeline with minimal, evidence-driven reliability/security changes. Preserve Sugoi source, tests, model assets and the existing offline launcher.
- Create a new clean-room Chrome Manifest V3 TypeScript extension, not a patch on the retired proof of concept.
- Support manual translation of multiple manga pages, automatic viewport-prioritized translation, non-destructive original/translated viewing, chapter transitions, retry, cancellation, and persistent bounded caching.
- Support native online readers, optional installed third-party scrolling viewers, and a built-in continuous-scrolling reader for downloaded folders and ZIP/CBZ archives.
- Use declarative site profiles and a generic fallback. Do not require a handcrafted profile for every site, execute imported script code, or embed external UI/CDN dependencies.
- Do not introduce paid translation, remote inference, unexpected model downloads, unsolicited extension-initiated navigation, or automatic clicks on host-site links. Host website advertising/popunder behavior is a distinct problem.
- ZIP/CBZ and folders are the initial local formats. RAR/CBR/7Z are deferred.
- Maintain bounded resource use at each layer: source image acquisition, archive inflation, IPC, backend upload, queue, inference, terminal result retention, browser cache, and DOM/blob lifetimes.
- Preserve a clear evidence distinction: directly inspected source; agent-reported local runtime; static inference; and unverified assumptions.

The revised R2 architecture closes authoritative job identity/reconciliation; mandatory localhost authentication; worker lifecycle correctness; strict stream framing; aggregate memory/security limits; and independently testable milestones.

## 2. Repository, runtime, and authority

| Role | Location / identity | Scope |
|---|---|---|
| Owner project root | `D:\OCRManga`, `ImaterialC/OCRManga`, branch `main` | Tracks `start_translator.bat`, root ignore rules, and new `ocrmanga-extension/`. Reconcile actual current root HEAD/status locally rather than using historic root SHAs. |
| Backend | `D:\OCRManga\manga-image-translator`, standalone repository, branch `ocrmanga/sugoi-ja-en-only` | Accepted M1 backend; must remain unchanged during M2. Historical origin is upstream `https://github.com/zyddnys/manga-image-translator.git`. Do not push there or create a fork without explicit owner authorization. |
| Retired proof of concept | `D:\OCRManga\manga-image-translator-chrome-extension` | Read-only reference. Do not modify, copy built bundle wholesale, or reuse broken lifecycle design. |
| New extension | `D:\OCRManga\ocrmanga-extension` | New MV3 TypeScript codebase; tracked under the owner's root repo; ignore generated `dist/`. |
| Reports | `D:\A\OCRManga\Reports` and `https://github.com/ImaterialC/A/tree/main/OCRManga/Reports` | Historical verification evidence. Local reports may not be published. Do not overwrite existing history. |

The two existing nested repositories are intentionally ignored by the root repository. No submodules are introduced. A root commit would not preserve edits in the nested backend. Nevertheless the owner's latest explicit instruction is **no commits**. Keep dirty/untracked work intact.

### Reported Windows runtime

- Launcher: `D:\OCRManga\start_translator.bat`; public server `127.0.0.1:8000`, shared/internal worker `127.0.0.1:8001`.
- Existing Python `.venv`, GPU launcher flags, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`.
- Observed historic environment: Pillow 13.0.0, Pydantic 2.14.0, FastAPI/aiohttp/httpx, standard-library unittest; pytest was not installed. Node v26.13.1 and npm 11.20.0 were reported; inspect current versions only as necessary.
- GPU: NVIDIA RTX 3080 10 GB reported. Existing model cache/junctions must remain untouched.
- Cached CTD detector; MangaOCR and 48px OCR; local Sugoi JA→EN model and SentencePiece models. Do not infer the runtime selection from inventory.
- No inpainting/upscaling/colorization weights required for the R2 preset.
- Local Chrome DevTools MCP successfully used historically. If available, reuse an isolated or dedicated test profile. Do not install/configure unrelated global tooling or use the personal browser profile.

### Protected backend source and assets

`manga_translator/translators/sugoi.py` and `test/test_sugoi.py` are pre-existing local changes. Preserve both (including their dirty/untracked state) and all model assets. Do not reset, clean, stash, overwrite, or normalize unrelated content.

## 3. Evidence and checkpoint reconciliation

### Historical defects motivating R2 (not instructions to reopen completed work)

- Metadata-rich Pillow images serialized `fractions.Fraction` through `IFDRational`; restricted deserialization rejected them after a worker lock had been acquired, leaving a wedged worker.
- `simple_execute` could double-release its lock after serialization failure. Worker progress queues and stale frames were shared between requests.
- Main server availability could disagree with actual worker lock state, creating apparent availability and HTTP 429 downstream.
- Public streaming HTTP 200 can carry terminal status 2; old clients incorrectly treated this as progress/success.
- Legacy extension ephemeral `processingList` and reconnect behavior could strand keys, miss listeners, duplicate work, or apply results after chapter switches.
- Public wildcard CORS, no token authentication, missing internal nonce propagation, unbounded/unsafe remote image fetching and raw pickle response decoding were security and correctness issues.
- Old extension had broad privileges, JSON-heavy image transfers, external dependencies, and weak reader/Shadow DOM lifecycle handling.
- Rawkuma popunders were observed originating from site scripts, including when the legacy extension was disabled. This does not excuse extension-origin navigation, but the extension cannot guarantee suppression of host capture-phase behavior.

### Completed M0/M1

The owner approved the R2 secure-by-default local authentication baseline and M1. M1 is implemented locally and accepted based on the following reports; these are not a new instruction to rerun tests.

- V1: F01 fingerprint/key mismatch failed (HTTP 200 instead of 409); F02 event-loop-bound synchronization caused a stall.
- F01/F02 repair: hardened fingerprint check ahead of reuse logic; fixed restricted Context fixtures and terminal assertions; loop-local lazy synchronization; queue position recheck; budget release before terminal delivery.
- V2: 11 Sugoi + 16 lifecycle regression tests passed in one process; no stalls/event-loop errors. Live authenticated GPU inference, disconnect and same-key reconciliation, decoded terminal PNG, subsequent job and local UI unlock passed. Eight protected Sugoi source/test/model hashes matched repair evidence.
- V3: native Chrome UI actually uploaded and translated a synthetic Japanese image and rendered a 960×540 PNG. The UI used 48px OCR; this did not prove the approved API preset, so crash verification was stopped. R2 does not require the native UI default to equal the extension preset.
- V4: explicit R2 API preset parsed with the server Config validator; live logs showed `ModelMangaOCR` on CUDA and `SugoiTranslator` to English. Two successful requests returned terminal status 0 and decoded 960×540 RGBA PNGs. The verification-owned worker PID 37424 was terminated; the triggering request produced terminal status 2; replacement PID 26580 reached healthy readiness with restart count 1; a distinct subsequent request succeeded using the same preset. No separate complete worker-config dump was available; parsed values and actual OCR/translator logs are the evidence. No 48px OCR records in these V4 successful requests. Only owned processes were stopped; ports 8000/8001 were clear.

**M1 accepted locally; not committed or published.** Lead has read reports, not directly executed the owner's GPU/Windows runtime. The previous V3 failure is preserved as historical evidence and the specific R2 preset is satisfied by V4. Do not treat report acceptance as Git authorization.

### Exact accepted backend identity

- Branch: `ocrmanga/sugoi-ja-en-only`
- HEAD: `d7ede06e605a52a8918929c13ae8b24a719ec3ba`
- Working-tree SHA-256: `b5c560b09a30c0e89a55b66f8505ea8a211f87b69304eeac1497d0f7fd666c04`
- Tracked diff SHA-256: `5fc755c23d4d65526f4dd2bd98e97867d671664523a7dc143442bde6e659b76c`
- Identity algorithm: SHA-256 of the raw `git diff --binary` bytes followed by each untracked file in `git status --short` order as path + NUL + lowercase SHA-256 of file bytes + LF.

M1 scope was 13 files: `manga_translator/mode/share.py`; `server/auth.py`; `server/jobs.py`; `server/request_extraction.py`; `server/sent_data_internal.py`; `server/instance.py`; `server/streaming.py`; `server/myqueue.py`; `server/args.py`; `server/main.py`; `server/index.html`; `server/manual.html`; `test/test_server_lifecycle.py`. The two pre-existing Sugoi files are outside that set.

References:
- https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1_VERIFICATION_REPORT.md
- https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1-F01-F02_REPAIR_REPORT.md
- https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1-V2_VERIFICATION_REPORT.md
- `D:\A\OCRManga\Reports\OCR-05P-M1-V3_FINAL_VERIFICATION_REPORT.md`
- `D:\A\OCRManga\Reports\OCR-05P-M1-V4_FINAL_VERIFICATION_REPORT.md`

The last two were supplied to Lead as an attachment/pasted report; do not assume repository publication.

## 4. Approved local API security and compatibility (M0/M1)

### Mandatory public localhost token authentication

- Default bind strictly to loopback `127.0.0.1`. Public endpoints on port 8000.
- Validate the Host header against explicit loopback host/port forms, e.g. `127.0.0.1:8000` / `localhost:8000`. Reject non-allowed Host with 403. DNS rebinding protection is explicit, not CORS alone.
- Validate Origin against explicit loopback origins and permitted Chrome extension origins. Do not use wildcard CORS or permit arbitrary origins. R2 allowed a strict Chrome-extension-origin pattern only when coupled with mandatory token authentication; follow the actual implemented M1 pairing/allowlist mechanism rather than assuming one variation.
- Generate a 256-bit token in a user-only local file, historically `%LOCALAPPDATA%\OCRManga\api_token`, when `OCRMANGA_API_TOKEN` is unset. Print the token path, not its value. Do not put token in command-line args, query strings, logs, reports, page JS, or content-script globals.
- Protected calls use `Authorization: Bearer <token>` or `X-OCRManga-Token: <token>`. The local web UI uses the authenticated `POST /auth/session` flow with an HttpOnly/SameSite=Strict loopback session cookie, including image/result URLs.
- One-time extension pairing uses trusted extension contexts. A debugging-only unauthenticated option is non-default and is not enabled by the launcher.
- Expose minimal unauthenticated health information only as implemented; use authenticated detailed health for queue, worker status, offline mode and reconciliation. Do not expose secrets.
- Internal worker uses distinct nonce authentication (`MT_INTERNAL_NONCE`, `X-Nonce`, constant-time comparison), environment transport rather than command-line secret, explicit RPC allowlist, and job correlation. Extension must never call the internal worker directly or acquire its nonce.

### Intentional public API changes

| Contract | Required behavior |
|---|---|
| Remote URL submission to backend | Reject; no server-side remote URL fetching in MVP. Upload validated bytes/data via supported routes. |
| Broken public unqueued batch RPC routes | Removed. New extension must go through authoritative queue/translation API, never bypass admission. |
| Wildcard CORS | Removed; explicit Host/Origin/token policy. |
| Existing local UI | Retain authenticated compatibility, including result gallery and protected result paths. |
| Public multipart streaming/non-streaming translation | Preserve supported endpoints and validated configuration; inspect accepted source for exact request field names. |
| Result/job access | Authenticated, bounded, job-correlated; prevent path traversal. |
| Invalid input / security / resource errors | Correct HTTP or terminal failure; never treat HTTP 200 alone as success. |

Inspect current `server/main.py`, `server/auth.py`, `server/request_extraction.py`, `server/jobs.py`, and `server/streaming.py` for exact route signatures, response fields, correlation headers, serialized models, and limits. The accepted backend is authoritative for interface details; no M2 backend edits are authorized.

## 5. Backend job identity, admission, and worker lifecycle

### Authoritative backend jobs

The backend, not MV3 ephemeral memory, owns job identity, global GPU admission, result retention, and completion.

- `BackendJobStore` supplies server-assigned UUID job IDs and validated optional `X-Idempotency-Key` (hex/base64url, max 128 characters).
- States: queued -> running -> completed / failed / cancelled. A completed job without retained result may require explicit recovery policy after expiry; it is not automatically a fresh job.
- Same key + same effective request while active attaches to existing broadcast; same retained completed request returns the cached result without inference.
- Same key + different effective request fingerprint (payload, config, endpoint, model as implemented) returns HTTP 409 before checking whether the prior job is reusable. Do not convert 409 into a blind retry.
- Retry same effective request only after authoritative reconciliation and permitted terminal/expired state. Never resubmit active jobs because a client vanished.
- Live subscriber fan-out uses bounded subscriber queues (R2: maxsize 64). A dropped subscriber is not a cancelled worker or released GPU lease.
- Completed-job result retention: max 8 items, 64 MB total, 300 s TTL, LRU/TTL pruning; no retained payload for failed/cancelled jobs.
- Backend terminal result cap is 32 MB per R2/M1 contract. Reconcile current source constants before implementation; do not claim a 32 MB image can be sent through a 25 MB Port cap without a defined rejection or supported strategy.

### Worker admission and lease ownership

- One actual GPU inference at a time across all clients, including native online pages, local reader, tabs, manual/automatic translation and extension restarts.
- Queue limits: R2 maximum depth 32 and aggregate queued bytes 128 MB. Return 429 on resource saturation; bounded admission, no unbounded retry loops.
- Validate method, body, image and restricted deserialization before worker lock where appropriate. Use per-request bounded progress queues (R2: maxsize 256), release the worker lock exactly once even on serialization/send failure, and clean up on all paths.
- Normalize decoded image pixels and EXIF orientation; remove unsafe/unneeded metadata; ensure valid RGB/RGBA; reject malformed or oversized input. Do not broaden pickle permissions gratuitously. Restrict trusted internal deserialization and RPC.
- HTTP transport disconnect/cancellation must not relinquish the actual worker lease before completion or confirmed termination/recovery. A client may detach; shared subscribers remain independent. Do not let one subscriber's cancellation destroy another's valid request.
- Explicit cancellation semantics: queued jobs can cancel safely; running jobs get cooperative cancel signals. Watch actual worker state; no premature unlock on stream EOF.
- Timeout/crash recovery: R2 180 s inference timeout, terminate/kill only owned worker, wait for process exit, spawn replacement with fresh nonce, ensure readiness; circuit breaker after repeated crashes (R2: 3/60 s; degraded health 503). Distinguish busy, dead, recovering, and unhealthy.
- Job completion and budget release are tied to actual worker completion/confirmed termination; release reservation before terminal notification as verified in M1 repair.

M1 fixed and tested these contracts. M2 must consume them without refactoring them.

## 6. Stream protocol and API consumption

Use the existing binary framed backend stream. Its status contract recovered from R2 and M1:

| Status | Meaning |
|---|---|
| 0 | Terminal success; valid decodable image required. |
| 1 | Progress. |
| 2 | Terminal failure; never mark page translated even if HTTP transport is 200. |
| 3 | Queue position. |
| 4 | Waiting. |

- Implement a strict incremental binary parser over split/coalesced chunks. Parse header, announced length, status and payload according to actual `server/streaming.py` / `server/sent_data_internal.py` / lifecycle tests, not guessed endianness or integer length.
- Validate per-status caps before allocating/concatenating buffers; reject unknown statuses, oversized frames, invalid payloads, truncated headers/payloads, premature EOF, duplicate/conflicting terminal outcomes, and corrupt/non-image success bytes.
- Treat HTTP errors separately from framed terminal outcomes and capture backend job correlation (e.g. `X-Job-Id`) as soon as available.
- Do not mark success without exactly valid terminal semantics and a decoded bounded result. Blob MIME alone is insufficient.
- Bound retry policy (R2: at most two retries for explicitly retryable errors, zero for HTTP 401/403/422; 409 is a conflict to reconcile/report). Reconcile job status before any automatic retry.
- Preserve usable error categories: authentication, permission, invalid input/preset, capacity, interrupted work, remote fetch/redirect, malformed stream, terminal server failure, expired result/cache, and cancelled/superseded work.
- Do not turn frame errors into silent success or infinite processing state. Clear local dedup state in a finally/terminal path; keep authoritative ledger records needed for safe reconciliation.

**Reconstruction boundary:** Literal frame header byte order and exact non-image per-status byte caps were not recovered from the lost artifact. They must be read from the accepted backend source/tests and enforced, not invented or weakened. Record the derived protocol contract in the M2 implementation handoff.

## 7. Verified offline Sugoi configuration serialization

The R2 artifact explicitly recorded read-only Pydantic 2.14.0 parsing of the following minimal input. V4 used this exact effective preset successfully:

```json
{
  "detector": {"detector":"ctd"},
  "ocr": {"ocr":"mocr"},
  "translator": {"translator":"sugoi","target_lang":"ENG"},
  "inpainter": {"inpainter":"none"},
  "upscale": {"upscale_ratio":null,"revert_upscaling":false},
  "colorizer": {"colorizer":"none"}
}
```

The original R2 canonical serialized offline configuration (for extension `src/shared/defaults.ts`) was:

```json
{
  "detector": {
    "detector": "ctd",
    "detection_size": 2048,
    "text_threshold": 0.5,
    "det_rotate": false,
    "det_auto_rotate": false,
    "det_invert": false,
    "det_gamma_correct": false,
    "box_threshold": 0.7,
    "unclip_ratio": 2.3
  },
  "ocr": {
    "use_mocr_merge": false,
    "ocr": "mocr",
    "min_text_length": 0,
    "ignore_bubble": 0,
    "prob": null
  },
  "translator": {
    "translator": "sugoi",
    "target_lang": "ENG",
    "no_text_lang_skip": false,
    "skip_lang": null,
    "gpt_config": null,
    "translator_chain": null,
    "selective_translation": null,
    "enable_post_translation_check": true,
    "post_check_max_retry_attempts": 3,
    "post_check_repetition_threshold": 20,
    "post_check_target_lang_threshold": 0.5
  },
  "inpainter": {
    "inpainter": "none",
    "inpainting_size": 2048,
    "inpainting_precision": "bf16"
  },
  "upscale": {
    "upscaler": "esrgan",
    "revert_upscaling": false,
    "upscale_ratio": null
  },
  "colorizer": {
    "colorization_size": 576,
    "denoise_sigma": 30,
    "colorizer": "none"
  },
  "render": {
    "renderer": "default",
    "alignment": "auto",
    "disable_font_border": false,
    "font_size_offset": 0,
    "font_size_minimum": -1,
    "direction": "auto",
    "uppercase": false,
    "lowercase": false,
    "gimp_font": "Sans-serif",
    "no_hyphenation": false,
    "font_color": null,
    "line_spacing": null,
    "font_size": null,
    "rtl": true
  },
  "filter_text": null,
  "force_simple_sort": false,
  "kernel_size": 3,
  "mask_dilation_offset": 20
}
```

The null upscale ratio is intentional. Although the serialized default upscaler enum is `esrgan`, a null ratio skips preparation/execution; do not substitute invalid `upscaler="none"` or a numeric ratio. Colorizer none and inpainter none require no weights. Backend offline validation rejects uncached selections with HTTP 422. No fallback to remote or unexpected model downloads.

M2 must verify the canonical serialized object against actual accepted backend Config parsing and test parity. The local native UI may retain its historical 48px default; do not change it as part of M2.

## 8. M2 — New Chrome MV3 extension foundation

### Scope

Scaffold the new extension in `D:\OCRManga\ocrmanga-extension` using TypeScript, Vite, Vitest, Manifest V3, bundled assets and actual PNG icons. Build output is generated under `dist/`; root ignore rules should ignore that output. No remote CDN/script loading or unsafe-eval requirement. Add minimal functional pairing and settings UI. Do not implement production reader/site adapters, automatic scheduling or local archives in M2.

R2's component layout (pointers, not a mandate to create empty placeholder modules):

- `src/shared/`: `defaults.ts`, `protocol.ts`, `types.ts`, `storage.ts`, `hash.ts`.
- `src/background/`: `service-worker.ts`, `job-coordinator.ts`, `trust-validator.ts`, `image-fetcher.ts`, `api-client.ts`, `cache-db.ts`.
- `src/content/`: enough Port client/test wiring for M2's verified job transport/reconnect; full native overlay, navigation and reader behavior is M3.
- `src/popup/`, `src/options/`: minimal pairing/configuration experience required to drive M2. Full site registry/settings UI is M6.
- `src/sites/`, `src/viewers/`, `src/reader/`: later milestones. Do not implement or claim acceptance of these features early.

### 8.1 Pairing, least privilege, and storage trust

- Restrict `chrome.storage.local` access to `TRUSTED_CONTEXTS` before writing API token; ensure ordering on first install, migration, worker restart, and pairing. The token is accessed only in trusted extension pages/service worker.
- Do not use content-script globals, page DOM, URLs, Web-accessible resources, Port messages directed to content scripts, or log/console as token transport. Content scripts submit typed requests; only trusted backend client inserts auth header.
- Pair against local backend using its real M1 authentication/pairing contract. Validate readiness/auth status. Do not persist credentials from untrusted page data.
- Keep localhost permission minimal and request per-site/necessary CDN host permissions explicitly from owner action. No blanket all-URLs privilege by default.
- Limit message handlers/Port acceptance to expected extension identities/contexts. Validate sender tab/frame, ownership and bounded typed message content; no page-to-service-worker arbitrary privileged fetch.
- Restrict content script registration, permissions, and exposed functionality to granted origins and scope. External messages are not a general RPC gateway.
- Do not attempt to weaken backend Origin/Host restrictions to make pairing pass. Report a genuine contract mismatch.

### 8.2 Trust validator and safe image acquisition

- Validate source URL and allowed origin/CDN against actual granted permissions. Permit only supported legitimate image sources; reject malformed, privileged/special schemes and arbitrary internal resources.
- Prevent confused-deputy fetching of localhost, private-network addresses and other privileged destinations from untrusted page requests. Handle redirects hop by hop with an explicit policy; recheck destination permission/security at each hop; bound redirect count. Do not forward the localhost API token or inappropriate credentials to a manga site or CDN.
- Chrome MV3 fetch with manual redirect may produce opaque redirect responses. Verify actual supported behavior. If the target cannot be validated, fail closed with a precise permission/redirect failure; never bypass permission checks or silently switch to automatic unrestricted redirect following.
- Preserve legitimate CDN use where permissions and browser security allow; do not claim all cross-origin images work without user approval.
- Validate MIME and real decoded image properties; enforce actual read/stream byte limits independent of Content-Length; reject corrupt or malicious data before upload.
- Limits recovered from R2: upload <=25 MB, decoded image <=40 MP / 16384 px edge (where applicable). Backend limits remain authoritative; inspect exact units/constants.
- Browser source fetch concurrency is not GPU concurrency. Only global server admission owns inference resources.

### 8.3 Authoritative job coordinator and idempotency

At submission:
1. Validate source and acquire bounded image bytes.
2. Derive deterministic content identity from the exact input bytes, canonical effective configuration and model asset fingerprint. R2 expresses the idempotency key as SHA-256(bytes + canonicalConfig + modelFP). Canonicalization must be stable, test-covered and unambiguous; inspect existing backend fingerprint/API contract. Do not introduce a mismatched backend fingerprint algorithm or silently fall back to image URL keys.
3. Use same content/config/model identity for persistent result cache. Multiple page/tab subscribers may share a single backend job, but each keeps its own ownership (tab/frame, page ID, chapter epoch, request identity).
4. Persist reconciliation metadata in trusted `chrome.storage.session` (jobId when known, idempotency key, service worker instance ID, subscriber/epoch metadata as needed); never store large image bytes in Chrome storage.
5. Check valid persistent cache, then submit through authenticated backend with idempotency key. Capture authoritative job ID from response header. Avoid duplicate inference even across lost submission response.

On service worker cold start or Port reconnect:
- Detect stale worker-instance records and mark pending work reconciling. Do not treat old SW in-memory locks as authoritative.
- Query `GET /jobs/{job_id}` or `GET /jobs/by-key/{idempotencyKey}` **before retry** as applicable.
- If queued/running, attach to `GET /jobs/{job_id}/stream`. Do not re-enqueue it.
- If completed and result_available, retrieve `GET /jobs/{job_id}/result`, validate and cache; no inference duplicate.
- If failed/cancelled/not found/expired, clear local stuck dedup state and distinguish interrupted/failed. Permit only bounded, reconciled retry when appropriate.
- Reattach Port listeners correctly, guard obsolete connections, and avoid repeated listener registration. Reconcile epoch/page identity before delivering any result.
- A closed client does not cancel other subscribers; explicitly distinguish detach from cancellation. Never cancel a shared backend job on behalf of only one subscriber.
- If a result completes for an inactive epoch, a validated result may populate cache but must not be applied to that obsolete page; content side rejects stale epoch and detached DOM targets.
- All failure paths clean up local state and resource references.

```mermaid
sequenceDiagram
    participant C as Content/Reader client
    participant SW as MV3 worker
    participant B as Backend :8000
    participant W as Inference worker
    C->>SW: Typed translation request + page/epoch
    SW->>SW: Validate bytes, derive key, persist ledger
    SW->>B: Authenticated upload + idempotency key
    B-->>SW: Authoritative job ID + framed stream
    B->>W: Queued actual inference
    Note over SW,B: Service worker disconnect/restart
    W-->>B: Terminal result, actual worker completion
    B->>B: Retain bounded result
    C->>SW: Reconnect and reconcile pending jobs
    SW->>B: Query job ID or key BEFORE retry
    alt Existing active job
        SW->>B: Reattach stream
    else Completed retained job
        SW->>B: Retrieve validated result
    else Failed/cancelled/expired
        SW-->>C: Interrupted or bounded retry decision
    end
    SW->>SW: Cache valid result
    SW-->>C: Bounded result transport
```

**Recoverable ambiguity:** The exact model fingerprint transport/source and literal canonical JSON/hash byte representation were not retained in the available R2 excerpt. Inspect the accepted backend and any existing project artifacts; do not invent server fields or claim a hash contract without test evidence. If the backend cannot expose/confirm a stable required identity, stop that affected scope and report the mismatch instead of modifying M1.

### 8.4 Blob transfer and cache

- Use bounded chunked Port transport with approximately 1 MB chunks (R2 contract) and explicit transfer/job identifiers, chunk sequence/size, total expected bytes and terminal completion.
- R2 Port result cap: 25 MB. Backend result cap: 32 MB. Explicitly reconcile the difference: reject unsupported over-Port-cap results safely, or use an already approved compatible bounded path if one exists; never silently truncate, allocate unbounded buffers, or mark a rejected transfer successful.
- Validate announced and actual accumulated bytes; reject mismatched IDs, duplicates, invalid ordering, truncation, over-cap transfers, and stale epochs. Free buffers on failures, cancellation, disconnect, and normal completion.
- Use IndexedDB for binary image results; R2 bounded LRU 250 MB with validated content/config/model fingerprint keys. Enforce total size, update LRU/access metadata, handle eviction and transaction/quota failures, validate result before caching, and treat missing/corrupt records safely.
- Avoid JSON-heavy binary storage in `chrome.storage.local` or polling large result payloads. Chrome storage is only for small configuration/ledger metadata.
- Cache stale-epoch valid results only if safe; never deliver to a superseded page. No memory or object URL leaks.
- Provide reliable pairing and minimal controls to demonstrate/inspect behavior. The full user-facing cache/site options and local reader are later milestones.

### 8.5 Implementation and verification boundary

Smart Agent: implementation only, no new planning cycle. Read this plan and actual accepted local interfaces. Stop after core coding and provide test coverage added, changed files, rationale, unresolved risks, and explicit Remaining Tests (commands, environment, expected evidence). Do not silently mark tests run if not executed.

Chores Agent: build and automated tests; live unpacked Chrome pairing in an isolated test profile; actual service-worker lifecycle stop/restart with authoritative job reconciliation, and a valid translated result/one inference. Use bounded synthetic authorized inputs; no need to visit third-party raw manga sites in M2. Do not exhaustively verify M3+ or repeat M1.

**M2 exit:** successful `npm run build`, `npm test`, meaningful G1/G5/G7 M2 coverage, actual unpacked extension pairs with the accepted local server, and actual SW stop/restart reconciliation without duplicate inference. Record evidence for negative trust/redirect behavior in actual MV3 where possible; mark any unsupported live gate UNVERIFIED rather than assuming success.

## 9. Later reader milestones (not authorized for M2)

### M3 — Native online readers/manual chapter lifecycle

- Site adapters for Themesia/Rawkuma, Madara, FoolSlide, and conservative generic heuristic. Reverify actual Rawkuma DOM/CDN rather than hardcoding historical class/selectors. Exclude logos, banners, ads, placeholders, irrelevant images.
- Detect ordered pages in the active chapter; handle lazy-loaded images and DOM movement, MPA/SPA navigation. Manual one-page pill/context-menu, toolbar command/hotkey, and manual chapter batch.
- Non-destructive Shadow DOM overlay with ResizeObserver and Original/Translated toggle; retain original page image, user-visible progress and Retry pill. Do not overwrite source image bytes or use destructive DOM replacement.
- Chapter epoch and page identity; abort/detach invalidated jobs, avoid stale delivery, revoke object URLs, disconnect observers, clean up ports/overlays and subscriber state. Gate auto scheduling until this is correct.
- Multi-tab isolation: one tab closing cannot cancel another's result. Keep one authoritative backend inference irrespective of number of tabs.
- No unsolicited new tabs/windows, site navigation, external URLs or synthetic site link clicks. Own overlay event isolation helps only within its boundary; capture-phase site popunder handlers are not reliably suppressible. Prefer zero-host-click toolbar/hotkey actions as safer user controls.
- Verify live native manual multipage, chapter switching/cancellation, retry, SW restart, cross-tab isolation and navigation attribution.

### M4 — Automatic viewport scheduler

- Add IntersectionObserver/viewport-prioritized scheduling only after M3 manual lifecycle passes.
- Visible pages first, configurable bounded lookahead N, lazy image acquisition on dispatch, manual preemption, pause/resume, bounded per-tab pending work and fair sharing across tabs.
- Coordinate with authoritative backend admission; do not mistake concurrent fetches for concurrent GPU inference.
- Rapid scrolling/chapter switches and multi-tab operation must not duplicate jobs, create stale overlays, saturate uncontrolled queue or retain unbounded image memory.

### M5 — Optional viewer interoperability

- Verify actual installed MangaOnlineViewer and MangaLoader versions/contracts, light DOM vs open/closed Shadow DOM, active chapter/page order and dynamic activation using live evidence. Historic sample scripts are reference only.
- Add optional adapters with explicit precedence/activation handoff over native detection. Avoid duplicate jobs or overlay ownership during viewer transitions. Unknown/closed inaccessible contracts must fall back safely, not pretend support.
- No wholesale copying or execution of user-supplied JavaScript/scripts. Preserve original userscripts and external viewer behavior.
- Verify live optional-viewer use, native-to-viewer transition, page identity and cancellation. Deferred if required viewer installation/contracts are unavailable.

### M6 — Extensible site registry/options

- Declarative validated SiteProfile rules for known templates and generic fallback. User-supplied rule import/export is untrusted JSON; allow constrained selectors/matchers, never arbitrary executable scripts.
- Explicit precedence of profile override, template and heuristic. Config UI for validated offline preset and uncached-model warning, pairing/token rotation, actual permission management per site/CDN, cache stats/purge, safe import/export.
- Activate valid custom rule without rebuild; reject invalid/untrusted/incompatible profiles; revoke permission and respect current runtime permission state.
- Preserve no blanket all-URLs defaults and no external UI CDN.

### M7 — Local scrolling manga reader

- Extension reader page for user-selected folders or ZIP/CBZ, deterministic natural numeric order, continuous vertical scrolling.
- Use same chapter lifecycle, manual/auto translation, cache, original/translated toggle, queue, auth and authoritative global inference admission as online readers.
- No silent extraction onto disk, remote upload, arbitrary archive paths, or execution of archive content.
- R2 archive pre-check: archive <=1 GB (soft warning 512 MB), <=2,000 entries, declared single entry <=25 MB, declared compression ratio <=100:1; reject path traversal/absolute paths, skip `__MACOSX/` and dotfiles, allow image formats .jpg/.jpeg/.png/.webp/.gif/.avif/.bmp.
- Runtime streaming inflate (R2 proposed fflate): enforce **actual** uncompressed per-entry <=25 MB, actual ratio <=100:1, active chapter inflated memory <=256 MB. Header checks alone are insufficient; abort spoofed-header zip bombs before full expansion.
- Decoded image <=40 MP / 16384 px max edge; validate actual bytes/decoding. Reject corrupt, encrypted, unsupported or excessive inputs with clear error.
- Chapter-scoped object URL registry revokes all original/translated URLs and releases Uint8Array buffers on chapter switch, archive close and pagehide/beforeunload. Bound cache and decoded memory.
- Verify real folders/ZIP/CBZ, natural ordering, malicious archives/limits, repeated chapter transitions and concurrent local + online readers.

### M8 — Final integrated acceptance

- Integrated end-to-end actual Windows/CUDA backend, unpacked paired extension, native Rawkuma manual and auto, optional verified viewers, multiple tabs, local CBZ/folder reader, SW termination/restart, worker crash/timeout, unexpected disconnect, offline operation, authentication negatives.
- Full backend unittest suites and extension build/tests at the exact final tested revision, no protected Sugoi regression, actual observed walkthrough artifact.
- No release, external publication, merge or Git mutation without explicit owner authorization.

## 10. Component summary and approved milestone sequence

| Milestone | Depends on | Scope | Exit gate |
|---|---|---|---|
| M0 — Architecture approval | — | Secure-by-default auth, repo topology, proposed route removals, R2 lock | Owner explicit approval — completed |
| M1 — Backend reliability/security | M0 | Jobs, lifecycle, bounded queue, auth, nonce, offline model guard, UI compatibility | Protected 11 Sugoi + 16 lifecycle tests; live offline GPU/auth/UI/reconciliation/recovery — accepted |
| M2 — MV3 core/trust boundary | M1 | Scaffold, pairing, defaults, fetch/trust, strict stream, coordinator, session ledger, bounded Port and cache | Extension build/tests + live pairing/SW restart/no duplicate inference — active |
| M3 — Native online/manual lifecycle | M2 | Native adapters, overlays, manual multipage/chapter, retry/cancel/multi-tab | Live Rawkuma manual multipage, chapter cancel, SW restart, no unwanted extension navigation |
| M4 — Auto viewport scheduler | M3 | Viewport ordering, prefetch/lookahead, manual preemption, fairness | Auto-scroll and rapid switch/multi-tab; zero duplicate inference, bounded resources |
| M5 — Optional third-party viewers | M3, M4 | Verified installed MOV/MangaLoader adapters and handoff | Actual viewer contract and live transition test |
| M6 — Site registry/options | M3 | Declarative site profiles, safe rule import/export, permissions/cache/config | Schema/security tests; custom rule activates without rebuild |
| M7 — Local folder/ZIP/CBZ reader | M2, M3, M4 | Natural sorting, runtime inflation/memory guard, unified scrolling/translation | Archive safety tests + live local/online concurrency |
| M8 — Final integrated QA | M1–M7 | All supported flows together and final verification | All G1–G11 with evidence, zero regressions |

This is the R2 numbering; earlier historical planning used different milestone numbers and is superseded.

## 11. Acceptance gates (G1–G11)

| Gate | Requirement | Automated evidence | Live/manual evidence |
|---|---|---|---|
| G1 | No duplicate inference & SW reconciliation | Mock worker stop mid-job then new coordinator resolves job by ID/key, attaches/retrieves; actual backend stub inference count exactly 1 | Stop active MV3 worker; client reconnects and receives existing result with exactly one GPU inference |
| G2 | Live client disconnect & actual worker completion | Abort A during execute/simple_execute while B waits; lease held until real completion, no stale A frames to B | Abort live request mid-GPU; next distinct page succeeds without stale progress/429 wedge |
| G3 | Worker crash/timeout recovery | Stub crash/hang, controlled terminate/wait, fresh worker/nonce, bounded circuit breaker after 3 crashes/60s, readiness and next request succeed | Controlled terminate verification-owned child worker; replacement PID/readiness and subsequent successful translation |
| G4 | Queue saturation, aggregate budget, concurrent readers | Exceed 32 jobs or 128 MB queued budget -> 429 without OOM; concurrent clients max inference 1 | Online + local-reader/multiple-tab auto jobs serialize without cross-tab result mix |
| G5 | Authentication, Host/Origin, redirects & nonce | Missing/wrong token 401; invalid Host/Origin 403; UI cookie/result; nonce rejection; RPC allowlist; disabled remote URL fetching; result traversal; denied redirect/private IP | Verify actual extension pairing, browser origin rejection, no token in content scripts, permitted/unpermitted redirects; native UI unlock |
| G6 | Malformed, metadata-rich, oversized images | EXIF IFDRational/Fraction/orientation, RGB/CMYK/palette/16-bit normalization, corrupt image 422, >25 MB 413, >40 MP 422; injected deserialization/serialization failure does not wedge lock | Corrupt and EXIF-rich inputs followed by valid real translation |
| G7 | Malformed streams/frame limits & terminal failure | Oversized/unknown/truncated frames, HTTP 200 + status 2, corrupt status-0 image; no false success, bounded retries <=2 for retryable failures and zero for 401/403/422 | Stop backend mid-stream, visible failure and explicit Retry after recovery |
| G8 | Chapter, multi-tab and viewer lifecycle | Epoch changes, SPA/MPA, viewer/native handoff, cancel and cleanup, obsolete results cached but not overlaid | Live chapter switching and viewer transition; zero orphan overlays, duplicate jobs or extension-origin unsolicited navigation |
| G9 | Archive safety & runtime decompression | Declared and spoofed-header zip bomb, actual >25 MB/>100:1/>256 MB guard; traversal, oversized bitmap, URL registry cleanup | Read multiple folders/archives, repeated chapter switches, no leaked blob URLs |
| G10 | Protected Sugoi & offline operation | Sugoi tests unchanged; exact validated defaults test; offline guard rejects uncached detector/inpainter/model configurations | Start offline with cached models, translate actual image, no download attempts; final integration verify outbound-network-disabled operation as feasible |
| G11 | Final integrated QA | Full green backend unittest suites + extension build/test at pinned final identity | Real end-to-end combined flows including GPU, SW restart, crash/recovery, offline, site and local reader |

M1-specific gates are accepted based on V2–V4; extension-specific or full integrated parts remain open. A passing unit simulation cannot substitute for explicitly required live results. Do not infer unsupported redirect behavior or successful browser rendering from an HTTP response.

## 12. Verification commands and handoff rules

M1 historical regression commands (do **not** repeat for M2 unless identity changed or concrete regression warrants it):

```powershell
D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s D:\OCRManga\manga-image-translator\test -p "test_sugoi.py" -v
D:\OCRManga\manga-image-translator\.venv\Scripts\python.exe -m unittest discover -s D:\OCRManga\manga-image-translator\test -p "test_server_lifecycle.py" -v
```

M2:
```powershell
cd D:\OCRManga\ocrmanga-extension
npm run build
npm test
```

Use declared reproducible dependencies/toolchain for this new extension; no new model downloads, unrelated packages or global configuration changes. Report blockers if required tools/dependencies are missing. Live verification runs only against the accepted local launcher and an owned dedicated Chrome profile/worker. Reconcile source identity before and after; stop only owned test processes.

### Verification reporting

Record actual commands, exit codes, target revision/working-tree identity, relevant test names, observed outcomes, actual browser/runtime evidence, missing gates and cleanup. Explicit statuses: PASS, FAIL, BLOCKED, UNVERIFIED, NOT APPLICABLE. Do not invent evidence or downgrade a required unverified gate to pass.

For M2 behavior that touches actual Chrome permission/redirect behavior, service worker suspension/restart or live result delivery, verify real Chrome rather than assuming mock behavior generalizes.

### Quota-first orchestration

- Lead handles orchestration, remote read-only checks, evidence reconciliation and acceptance.
- Smart Agent only critical core/GUI implementation, stops after coding with Remaining Tests.
- Chores Agent handles bounded deterministic Windows/Chrome/GPU tests and cleanup.
- No repeated plan loop, no unnecessary independent review or extra agent tracks for already resolved M1.
- Single writer per overlapping scope. Separate work where truly independent and explicitly authorized.
- User chooses exact model/platform. No assertion that a local runtime or remote agent is accessible without evidence.

## 13. Immediate M2 execution briefing

**Goal:** implement only M2 foundation against the accepted M1 local backend and this R2 reference.

**Preflight:** reconcile backend HEAD and working-tree hash; if mismatch stop and report exact differences. Inspect actual M1 API route signatures, Config serialization, correlation/header fields, auth/pairing, offline fingerprint source, protocol frame layout and caps. Reconcile root status and new extension directory state without disturbing anything unrelated.

**Implement:** new clean-room MV3 TypeScript/Vite/Vitest extension, bundled manifest/assets and PNG icons, R2 canonical preset, secure trusted-only pairing, validated per-origin/CDN fetches and fail-closed redirects, strict response/protocol handling, robust SW ledger/reconciliation and subscriber dedup, bounded chunked Port transport and IndexedDB LRU, minimal pairing/config UI. Add focused unit/integration test source for the M2 invariants.

**Do not:** modify M1 backend/protected Sugoi/model files/retired extension, change local native UI defaults, implement M3–M8, weaken auth/security to make tests pass, download models, reset/clean/stash unrelated files, stage/commit/push/merge or publish.

**Deliver:** changed files, rationale, any reconstructed contract details derived from local source (especially exact stream wire layout/caps, fingerprint source/canonicalization, and redirect behavior), remaining risk/blockers, and explicit Remaining Tests checklist. If coding hits a genuine M1 API incompatibility, stop the affected work and report evidence rather than redesign the backend.

---

## Reconstruction limitations and source pointers

The unrecoverable original document was reported as 430 lines / 53,598 bytes at its prior Library version. This reconstructed text preserves the known R2 decisions, canonical config, milestones, gates, security boundaries and current authorization, but may not reproduce every literal code example, old line offset, sequence diagram, API response field, or numerical limit not recorded in the accessible history. The accepted local backend and preserved reports are authoritative for such implementation/interface details.

Original unavailable pointer: `implementation_plan(2).md` (Library ID `libfile_fde3_f-a81060c354fc8191baff829ccb1ac3a4_5eba8e5cf9888191a7521d85fc31458b`).

Recovered supporting sources:
- OCRManga_OCR-05P_Context_Handover.md (historical preapproval; later R2 and M1 supersede its status).
- OCRManga_OCR-05P_M1-V2_Context_Handover_2026-12-18.md.
- V1/F01-F02/V2 published evidence at the above URLs.
- V3 uploaded verification report and V4 owner-supplied full report.
- Owner's latest instruction: no commit; proceed directly to M2.

This is a reconstruction of R2, not a new revision. If a missing detail materially affects implementation, seek the exact local evidence rather than inventing policy or reopening completed architecture.
