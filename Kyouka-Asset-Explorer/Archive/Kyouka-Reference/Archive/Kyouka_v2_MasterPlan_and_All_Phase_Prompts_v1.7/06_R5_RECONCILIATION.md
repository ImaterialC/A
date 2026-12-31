# R5 Audit Reconciliation — v1.6 to v1.7

## Source/provenance status

On the checked main tree, the exact root paths linked as R5Qwen.md, R5GPT.md and R5Gemini.md are not present. Accessible corresponding files were found under Phase 0:
- R5Qwen-named file (internal Reviewer field says ChatGPT);
- R5Gemini-named file;
- R5Claude-named file (identifies Claude, not GPT).

No separate R5GPT.md was found in the checked main tree. v1.7 uses the accessible reports and records this naming mismatch rather than attributing an author incorrectly.

## Adopted — mandatory Phase 0 before Phase 1A

1. Audit all three codebases: Kyouka-Asset-Explorer, priconne-asset-extractor and PriconneAssetExtractor/NewDataMiner.
2. Verify actual current five-field manifest parsing and both hash roles with one live download per pool. The 32-hex field is a candidate integrity checksum; the 16-hex field is the URL hash used by PAE/NewDataMiner. Neither is declared verified until downloaded bytes confirm it.
3. Resolve the KAE double-storydata vs PAE/NewDataMiner single-storydata path conflict from current live storydata2 rows.
4. Probe roboninon.win HEAD headers and inspect NewDataMiner updater code as prior art, not a production template.
5. Verify each candidate resolver rule against real MasterDB columns/joins and an active manifest hit. Substring-only matches stay POSSIBLE, never VERIFIED.
6. Measure story/subtitle subset size and obtain owner approval before enabling the P1 Build Local Story/Subtitle Text Index preset.
7. Review the Misora direct-open workflow and establish a safe handoff folder rule before implementation.

## Adopted — technical corrections

- Correct the legacy KAE cdn_bridge parser, which assumes old field positions; do not reuse its row[1]/row[3] assumptions for current manifests.
- Keep separate md5_hash and url_hash fields throughout catalog, JobSpec, cache and downloader.
- Preserve the content-addressed RAW cache and historical snapshots; a modified asset must not overwrite the previous raw bytes.
- Keep Manifest Tree and DB Smart Views separate. Never use DB results to re-parent Catalog Tree nodes.
- Add explicit provenance values: DATABASE, GLOSSARY, CDN_MANIFEST, UNITY_METADATA, USER_OVERRIDE and UNKNOWN.
- Use a full discovered manifest registry from the live base index. Keep unrecognized manifests under Other / Unclassified.
- Keep local extracted-text search P1; make the Build Text Index preset opt-in and gated by the measured size.
- Use the full RAW logical relative path in handoff and preserve the basename. Do not assume Misora auto-imports a hardcoded folder.
- Keep DB updater WAL-aware. Do not adopt immutable=1 unconditionally.
- Continue requiring process isolation for Unity decoding and strict atomic publication.

## Corrected reviewer claims

### NewDataMiner downloader is not resumable in the inspected main version

R5Qwen says NewDataMiner already has resumable chunked downloads. Direct inspection of NewDataMiner/downloader.py on the checked main commit shows otherwise: existing files are skipped if size matches; downloads are written directly to the final path; no .part, HTTP Range resume or checksum validation is present. v1.7 does not credit it with resume or integrity verification.

### NewDataMiner resolver statuses are not proof by themselves

resource_cross_ref.py uses substring search for several unit, skill and dialogue matches. Some matches are labeled Confirmed without exact identity validation. Use it as candidate discovery only; exact SQL/columns/path and active-manifest match are required for VERIFIED.

### NewDataMiner updater is prior art, not a safe port

The HEAD/Content-Disposition and staging/quick_check portions are useful. However, the inspected apply path unlinks the old DB before rename, uses a single .bak and does not coordinate existing read connections. Do not port it unchanged. Keep v1.6's WAL-aware lease and staged atomic-replacement design.

### Python version range

Gemini proposes broader Python support, but v1.6 already chose Python 3.12 as the exact target. Keep >=3.12,<3.13 for reproducibility and lower compatibility/test scope. Do not broaden it without real CI/runtime evidence.

### Delta storage shape

Claude questions the snapshot table versus an interval table. Keep full immutable snapshots with acknowledged baselines. First Seen and Last Content Change remain derived across snapshots. Do not add a second interval table that duplicates state and creates consistency risk.

### MasterDB patch responsibility

Keep MasterDB patch/reinjection outside Kyouka v2. Misora documentation verifies direct .unity3d editing/repacking, not MasterDB patch ownership. The plan deliberately does not assign MasterDB patching to Misora or another tool without owner evidence.

## Owner decisions fixed for v1.7

- Default handoff: configurable directory, mirror CDN logical relative path, preserve exact .unity3d basename; open manually in Misora through its documented direct-open workflow.
- P1 Text Index: only after Phase 0 size report and explicit owner approval.
- MasterDB patch/reinjection: out of Kyouka scope; external owner remains unspecified.
- CYSP-to-Spine: Phase 7 remains optional and experimental; no core-pipeline rewrite.
