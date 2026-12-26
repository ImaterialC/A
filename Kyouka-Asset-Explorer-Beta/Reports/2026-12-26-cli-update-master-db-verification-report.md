# CLI update-master-db verification report

Date: 2026-12-26
Source repository: `ImaterialC/Kyouka-Asset-Explorer-Beta`
Source branch: `feat/cli-update-master-db`
Source base / HEAD: `f65994b7361eec1d3fd1d3ecdfbbd6ca1271bd60` (`1.0.143`)

## Verdict: FAIL — live smoke gate not verified

The required first gate, a real live `--check-only --json` smoke check, did not confirm a live TruthVersion. The command exited `0`, emitted one UTF-8 JSON object with the 17 requested schema keys, and reported `status=update_available`, `updated=false`, and `provider=official_cdb`. However, stderr recorded a CDN `ReadTimeout` and explicitly fell back to cached version `10071920`. This is cached data, not the required live result. Following the stop condition, no regression suites, Ruff, zero-JP scan, compile/import gates, version/doc sync, or source commit/push were run.

### Smoke evidence

Command:

```text
py -3.12 kyouka_asset_explorer.py --update-master-db --check-only --json
```

Exit code: `0`

Exact stdout:

```json
{"schema_version": 1, "application_version": "1.0.143", "status": "update_available", "updated": false, "provider": "official_cdb", "db_path": "D:\\Kyouka-Asset-Explorer-Beta-wt-cli-update-master-db\\master_cdb_derived.db", "previous_truth_version": null, "truth_version": "10071920", "previous_sha256": null, "sha256": null, "adapter_schema_version": null, "adapter_contract_sha256": null, "table_count": null, "rsa_signature_status": null, "aes_gcm_status": null, "warnings": [], "error": null}
```

Stderr:

```text
Detecting the latest TruthVersion from the CDN...
Endpoint unavailable (ReadTimeout).
Unable to confirm live TruthVersion. Using cache: 10071920
[INFO] Update available for master_cdb_derived.db (version 10071920).
```

The process stdout parsed successfully as a single object with 17 keys. No `kyouka_config.json` or `master_cdb_derived.db` was created. The smoke did create `cdb_cache/manifests/10071920` with two cached manifest files; that generated `cdb_cache/` directory was removed after the check. The primary checkout `D:\Kyouka-Asset-Explorer-Beta` remained untouched.

### Remaining verification status

- Focused and full unittest suites: **NOT RUN** (live smoke stop condition).
- Ruff, zero-JP scan, and `git diff --check`: **NOT RUN**.
- Version/doc sync to `1.0.144`: **NOT RUN**.
- compileall and import gates: **NOT RUN**.
- Source branch commit/push: **NOT DONE**; the four expected candidate source/test paths remain uncommitted in the specified worktree.
- Source worktree preflight matched the requested branch and base SHA. `origin/main` in the source repository was `f65994b7361eec1d3fd1d3ecdfbbd6ca1271bd60`; the primary checkout was clean at that SHA.

The live smoke must be rerun when the official CDN endpoint is reachable before the remaining gates can be evaluated.
