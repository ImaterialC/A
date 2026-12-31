# Annex — Phase 3A: Downloader, Path Safety, Disk Preflight and RAW Handoff (v1.6)

## Untrusted logical path contract

Manifest logical paths are untrusted input. Before using a path in any filesystem join:
- Require a relative POSIX path.
- Reject empty path, absolute path, drive prefix, UNC, backslash, NUL, control characters and any .. segment.
- Reject URL schemes, query strings and fragments.
- Normalize POSIX segments and reject ambiguous dot segments.
- Join under the configured root and prove the resolved target remains inside that root.
- Apply Windows reserved-name/trailing-dot/trailing-space handling to each generated filesystem component.
- Detect collisions where two distinct logical paths sanitize to the same output; do not overwrite.

Never trust the URL path or manifest path as a direct local path.

## Downloader

- URL uses pool and url_hash: /dl/pool/{pool}/{url_hash[:2]}/{url_hash}.
- Cache path is data/cache/<pool>/<md5_hash>.
- Send Accept-Encoding: identity and Unity User-Agent.
- Use thread-local requests.Session and in-flight dedupe keyed by (pool,md5_hash).
- Cache hit verifies exact size and MD5; same-size corruption is a cache miss.
- Download to .part. Resume only if offset < expected size.
- For HTTP 206, validate Content-Range start equals local offset, end/total are coherent, response body length matches range and the final received byte count equals expected size before append/promotion.
- For HTTP 200 when resuming, restart from byte zero; do not append the full response to a partial file.
- If .part size >= expected size, verify before requesting. If invalid, delete only that part and restart.
- Transient network/5xx retries use bounded exponential backoff.
- 403/404/410 from the bundle URL are terminal unavailable with error_code and detail; do not misclassify as decoder failures.
- A resumed MD5 mismatch gets one clean retry from byte zero. ENOSPC is terminal.
- Pause preserves .part; Cancel removes only the current job's .part/temp files.
- Promote verified cache via same-directory replace_with_retry.
- Inventory writes happen in parent/AppServices, never child decoder workers.

## Disk preflight

For the selected jobs report:
- total item count and source bytes;
- already verified cached bytes;
- new download bytes;
- estimated extract and convert working bytes;
- free space for cache and workspace target volumes;
- warnings for low disk, unavailable entries, duplicate outputs or path collisions.

Use configurable reserve multipliers (defaults: download 1.15, extract 4.0, convert 5.0). For each operation calculate ceil(required_input_bytes × multiplier). Keep separate stage totals. If cache and workspace resolve to the same volume, sum the requirements for that volume before comparing with free space. Label every non-exact amount as an estimate. Never claim the estimate guarantees sufficient space.

## RAW handoff

Copy only original unmodified .unity3d files. Stage a unique hidden temp in handoff_dir, verify exact size and MD5, then atomically publish under the original CDN basename.

Conflict:
- Existing same basename + same MD5: no-op and report already present.
- Existing same basename + different MD5: report HANDOFF_CONFLICT; never silently overwrite.
- Non-unity input: reject.
- No BepInEx redirect, rename or patch logic.

## Terminal inventory

Record 403/404/410 as stage=unavailable with error_code, detail, expected cache path and null output_path. Automatic batch runs skip the same unavailable identity unless explicit retry is requested. Changed MD5 is a new identity.

## Tests

Path traversal/absolute/UNC/drive/NUL/control rejection, sanitizer collision, target-root containment, Content-Range correct/wrong start/wrong total/body mismatch, 206 append, 200 restart, cache integrity, same-size corruption, 403/404/410 reason persistence, retries, pause/cancel, in-flight dedupe, ENOSPC, disk estimate on separate/shared drives and RAW handoff same/different MD5.
