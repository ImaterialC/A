# Annex — Phase 3A: Downloader, Disk Preflight and RAW Handoff

## Downloader

- URL uses pool and url_hash (col2): /dl/pool/{pool}/{url_hash[:2]}/{url_hash}.
- Cache key/path uses md5_hash (col1): data/cache/<pool>/<md5_hash>.
- Send Accept-Encoding: identity and Unity User-Agent.
- Use thread-local requests.Session and in-flight dedupe keyed by (pool,md5_hash).
- Cache hit verifies exact size and MD5; same-size corruption is a miss.
- Download to .part; resume with Range only when offset < expected size. Handle 206 append and 200 restart. If part size >= expected size, verify before requesting; if invalid, delete and restart.
- Retry transient network/5xx with bounded exponential backoff. 403/404/410 are terminal unavailable, not decoder failures.
- Resumed MD5 mismatch gets one clean retry from byte zero. ENOSPC is terminal.
- Pause preserves .part; Cancel deletes .part and temporary files.
- Commit verified cache using same-directory replace_with_retry. Inventory writes stay in AppServices/parent, never a decoder process.

## Disk preflight

Given entries and stop_at, report count, total bytes, verified cached bytes, new download bytes and free space on cache/workspace drives. Resolve against nearest existing ancestor. Estimates: download 1.15, extract 4.0, convert 5.0. Use checked arithmetic and label estimates as estimates.

## RAW handoff

Copy only original .unity3d files. Stage a unique hidden temp in handoff_dir, verify size+MD5, then atomic replace to handoff_dir/original CDN basename. Reject non-unity inputs. No rename or redirect logic.

## Inventory/status

Record terminal 403/404/410 as unavailable with expected cache path, null output_path and reason. Manual retry removes matching unavailable sentinel first. Changed MD5 is a new identity.
