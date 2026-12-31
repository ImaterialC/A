# Annex — Phase 3A: Two-Hash Downloader, Path Safety, Disk Preflight and RAW Handoff (v1.7)

## Checksum prerequisites

Read the accepted Phase 0 per-pool manifest verification matrix. Do not infer checksum policy from field length alone.

Keep two distinct identifiers:
- url_hash: URL-addressing field used to construct the pool URL.
- md5_hash: integrity/cache key only if Phase 0 proves it is the MD5 of downloaded bytes for that pool.

If a pool's checksum policy is unverified, its verified-download operation is BLOCKED. Do not report success after size-only comparison.

## Untrusted logical paths

Before any filesystem join:
- require a relative POSIX path;
- reject empty, absolute, drive-prefix, UNC, backslash, NUL, control characters and any .. segment;
- reject URL scheme, query and fragment;
- normalize POSIX segments and reject ambiguous dot segments;
- join under configured root and prove resolved target remains inside root;
- sanitize Windows reserved names, illegal characters, trailing dot/space;
- detect sanitized-name collisions and refuse overwrite.

## Downloader

- Construct CDN URL using the Phase 0-verified url_hash and pool endpoint.
- Cache path uses pool plus verified md5_hash, preserving old raw versions.
- Send required Unity User-Agent and Accept-Encoding: identity.
- Use thread-local requests.Session and in-flight dedupe keyed by (pool, md5_hash).
- Cache hit validates exact size and checksum using the accepted pool policy; same-size corruption is a miss.
- Download to same-directory .part and promote only after complete size/checksum validation.
- Resume only with valid HTTP Range. For 206 verify Content-Range start equals local offset, end/total are coherent, response body length equals range length, and final length matches expected size.
- For 200 when resuming, restart from byte zero rather than append.
- If .part size >= expected size, verify it before requesting; invalid part is deleted and restarted.
- Retry transient network/5xx with bounded exponential backoff. 403/404/410 are terminal unavailable only under the precise endpoint policy; record error_code/detail.
- Resumed checksum mismatch gets one clean retry from byte zero.
- Pause preserves .part. Cancel deletes only this job's temporary files. ENOSPC is terminal.
- Inventory writes remain in parent/AppServices, never decoder child workers.

## Disk preflight

Report item count, declared bytes, verified cached bytes, new download bytes, extract/convert estimates, and free space for every target volume.

Defaults: download 1.15, extract 4.0, convert 5.0. These are estimates, not guarantees. For shared cache/workspace volume, sum reservations before comparing with free space. Use checked arithmetic.

## RAW handoff

Default handoff root is configurable. Mirror the original CDN logical relative path beneath it and preserve exact original .unity3d basename and bytes. This avoids basename collisions across manifest folders while remaining directly openable by Misora.

Conflict policy:
- same relative path + same verified checksum: no-op;
- same relative path + different checksum: HANDOFF_CONFLICT, never overwrite silently;
- same basename in a different logical path: distinct output paths;
- non-.unity3d input: reject.

No filename flattening, auto_redirect, custom pattern or BepInEx redirect by default. Do not assume Misora has an auto-watched import folder.

## Terminal inventory and tests

403/404/410 terminal responses create stage=unavailable with error_code/detail. Automatic batch runs skip the same unavailable identity unless manual retry is requested.

Tests: three-pool checksum policy, URL hash vs MD5 separation, exact expected digest, path traversal/root/collision, Content-Range start/total/body mismatch, 206 append, 200 restart, .part verification, cache corruption, retry and unavailable status, pause/cancel, in-flight dedupe, ENOSPC, dual/shared volume preflight, handoff same-hash no-op and different-hash conflict.
