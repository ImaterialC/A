# KYOUKA ASSET EXPLORER — COMPLEXITY AUDIT & SIMPLIFICATION DIRECTIVE

**Document ID:** KAE-SIMPLIFY-003 (Round 3 Review)
**Date:** 2026-11-30
**Reviewer:** ChatGPT (independent technical reviewer role)
**Status:** FOR OWNER SIGN-OFF, THEN AGENT IMPLEMENTATION
**Relationship to other documents:** This is an overlay on KAE-UNIFY-002 (R2ChatGPT).
Where they conflict, THIS document wins on scope, stack, and complexity decisions.
UI design (3-panel + context drawer) from KAE-UNIFY-002 is endorsed and retained.

---

## 1. Owner mandates (supersede all earlier proposals)

1. Kyouka is a DATAMINE tool only. Translation is owned by Misora-Editor,
   which works end-to-end directly on bundles (no .txt intermediary required).
2. The right-hand panel is a CONTEXT DRAWER (metadata + relationships +
   glossary legend), not an image viewer.
3. Headline features: bulk datamine, delta update, and CONTEXT SEARCH
   (master.db metadata search that resolves to CDN files).
4. All UI strings, comments, logs, and docs in English.

## 2. Independently verified facts (reviewer read the source directly)

| Fact | Source |
|---|---|
| PAE pins UnityPy==1.25.0 and requests-futures==1.0.0 | PAE/requirements.txt |
| FALLBACK_UNITY_VERSION = "6000.0.58f2" (Unity 6) | PAE/src/config.py |
| Manifest rows: path, _old_hash, new_hash, _, size; PAE uses new_hash | PAE/src/manifests/manifest.py |
| Kyouka cdn_bridge reads row[1] as MD5 and row[3] as size -> WRONG hash/size on 2026 manifests (P0 bug) | Kyouka/modules/cdn_bridge.py |
| Kyouka has no live manifest fetcher; downloads read fully into RAM (no streaming/resume) | Kyouka/modules/cdn_bridge.py |
| PAE version discovery: probing + fallback redive.estertion.win/last_version_jp.json | PAE/src/version_finder.py |
| Kyouka allows UnityPy>=1.10.0; UA hardcoded 2021.3.20f1 | Kyouka/requirements.txt, cdn_bridge.py |

UNVERIFIED (Phase 0 agent tasks): roboninon.win HTTP behavior (HEAD/ranged GET probe);
exact master.db schema columns for each resolver; contents of OLD/ and OLD2/.

## 3. Verdicts on prior proposals

| Document | Verdict |
|---|---|
| R1ChatGPT / R1Qwen (same content) | ACCEPT core ideas; CUT translation injection, ABC/plugin ceremony, fabricated example data |
| R1Claude | ACCEPT baseline/dry-run/provenance/tree-rules; REJECT Tkinter; CUT P2 research features, watch-rule auto-queue, query DSL |
| R1Gemini | ACCEPT Unity 6 + manifest fixes (verified); CUT translation format suite (Sec.6), Dual Output mode, async httpx |
| R2Gemini | ACCEPT audit findings; REJECT C#/.NET stack switch and hybrid fallback; CUT carry-over |
| R2ChatGPT (KAE-UNIFY-002) | ACCEPT as UI/scope baseline; DEFER deep bundle delta; simplify search DSL remnants |

## 4. Complexity directives

### CUT (do not implement in v2)
- C4.1  All translation features: CAT JSON/CSV dialogue packs, Crowdin/Weblate
        i18n export, SRT, *_translation columns, translation carry-over,
        master_patched.db re-injector, dialogue merge-back, Repack/Patch tab.
        Rationale: Misora-Editor owns translation end-to-end. The Kyouka->Misora
        handoff unit is the RAW .unity3d bundle. Converted text in Kyouka is a
        reading/search artifact for datamine, not a translation round-trip format.
- C4.2  C#/.NET/Avalonia/AssetsTools.NET stack and C#+Python hybrid fallback.
        Rationale: discards proven Python modules and PAE's proven Unity 6
        compatibility; AssetsTools.NET Unity 6 texture decode (ETC2/ASTC/Crunch)
        is unverified; the real bottleneck is network/disk I/O, not GUI rendering.
- C4.3  Watch-rule auto-queue. Saved filter presets only.
- C4.4  OCR pass, perceptual-hash texture diff, line-level story text diff,
        event timeline with real-world dates.
- C4.5  Search of undownloaded CDN bundle contents (would require downloading
        the entire CDN). DB context search is the proxy.
- C4.6  Incremental DB patching (provider serves whole files; no patch API).
- C4.7  Fabricated example data in docs/fixtures. Use verified prefixes only
        (storydata, hatsune, shiori, still, icon, bg, movie_subtitle).

### DEFER (P2 or later, only if measured need)
- D4.1  Deep AssetBundle object-level delta across versions (storage doubling,
        unstable path_id across builds). Bundle-level md5 delta is sufficient.
        A LOCAL bundle object inspector (for search/preview) may come later.
- D4.2  Full CLI parity. Ship GUI first; minimal headless commands
        (sync, delta report, fetch preset) in P1. Core stays UI-agnostic.
- D4.3  Custom English-only linter (a simple grep check in CI suffices).

### SIMPLIFY
- S4.1  Pipeline = per-job stop stage: download -> extract -> convert,
        plus a "keep intermediates" toggle. No "Dual Output" mode.
        Per-class capabilities (do not force universal stages):
          Story/subtitle bundle: download / extract raw payload / convert readable
          Texture bundle:        download / extract (= PNG + meta sidecar)
          Audio (.acb/.awb):     download / convert via external tool (opt-in)
          Movie (.usm):          download / convert via external tool (opt-in)
- S4.2  HTTP: requests + ThreadPoolExecutor(4) + streaming writes + Range resume
        + retry/backoff + MD5 verify. Synchronous core; Qt worker threads.
        (PAE's proven downloader is requests-futures, not async.)
- S4.3  No ABC/interface ceremony or plugin registry. Plain modules per format
        + dict dispatch {asset_class: handler}. Pass config/paths explicitly.
- S4.4  Search UI: one search box + scope switch (Catalog | Database | Extracted)
        + filter combos/checkboxes. No query DSL parser.
- S4.5  One roboninon updater module (no provider abstraction):
        HEAD probe (ETag/Last-Modified/Content-Length) -> streamed GET ->
        SQLite header + integrity_check -> atomic swap -> keep last N history.
- S4.6  Config: settings.json + glossary.json + tree_rules.json (one format).
- S4.7  Tree: lazy expansion + indexed SQLite + batch inserts. No precomputed
        stats layer or custom virtualization until measured slow.

### KEEP (high value, low cost — do not cut these)
- K4.1  Acknowledged delta baseline (acknowledged_at column; unreviewed changes
        accumulate across missed patches; snapshots retained).
- K4.2  Metadata provenance: DATABASE / GLOSSARY / CDN_MANIFEST /
        UNITY_METADATA / USER_OVERRIDE / UNKNOWN. Never fabricate labels,
        relationships, or dates.
- K4.3  Dry-run preflight: file count, total size, cached size, free disk.
- K4.4  master.db opened mode=ro&immutable=1 (kills -wal/-shm sidecars).
- K4.5  P0 fixes: 2-hash manifest parser (new_hash, size at idx 4),
        UnityPy==1.25.x pin, FALLBACK_UNITY_VERSION 6000.0.58f2,
        live manifest/TruthVersion discovery (port PAE version_finder;
        estertion last_version_jp.json as fallback).
- K4.6  External tree_rules for flat a/ paths; grouped view + raw path toggle.
- K4.7  Content-addressed download cache keyed by MD5 (CDN URLs already contain
        the MD5, so cross-version dedup is free). Raw originals never overwritten.
- K4.8  Context drawer, 3 tabs: Context / Glossary Legend / Raw Metadata.
        "When" = first_seen CDN version (verifiable). Real release/availability
        dates ONLY if master.db exposes schedule columns, tagged DATABASE.
- K4.9  BepInEx guard as an optional local badge (ported, 92 lines). No patch UI.
- K4.10 first_seen_version / last_seen_version columns per catalog entry.
- K4.11 story_codec ported as a library: decode used for reading/search;
        encode retained in library (no UI). Byte-exact round-trip test kept
        as a characterization test proving decode correctness.
- K4.12 Cleanup safety: git tag legacy-v1-archive + external zip before any
        deletion; git rm --cached the -wal/-shm files; harden .gitignore;
        no history rewrite without explicit owner approval.

## 5. Locked technical baseline

- Python 3.12 (64-bit), PySide6 (LGPL, compatible with MIT repo),
  UnityPy==1.25.x, requests, Pillow. Optional external tools (movie/audio)
  configured by path; missing tool disables only that converter with a clear
  English message. No async core, no second language, no IPC sidecar.
- State: data/state.sqlite (snapshots, entries, local inventory, labels cache,
  db version registry). master.db stored separately under data/db/ with history/.
- GUI: 3-panel (tree / asset list / collapsible context drawer) + queue dock.
  Center list gets the largest area. Text-first default catalog ordering.

## 6. Search specification (headline feature)

Layer 1 (P0) CATALOG SEARCH
  SQL over manifest paths + resolved labels + embedded IDs.
  This is the feasible "CDN search": searching the catalog, not contents.

Layer 2 (P0) DB CONTEXT SEARCH  <- primary answer to owner's need
  Global full-text search over master.db text columns (port db_explorer).
  Each hit shows table:pk:column + resolved context + provenance.
  "Show in catalog" action via DETERMINISTIC resolvers, e.g.:
    story_id  -> a/storydata_storydata_<id>.unity3d
    unit_id   -> icon/card bundles per verified naming rules
    event id  -> hatsune_* bundles per verified naming rules
    still     -> story id linkage where verified
  Resolvers are a small table of verified ID->path rules, each with provenance.
  Unresolved = UNKNOWN, still searchable. No generic relationship graph engine.

Layer 3 (P1) EXTRACTED TEXT SEARCH
  SQLite FTS5 over locally extracted/converted story text and subtitles.
  Scope honesty: covers only what the user has downloaded.

Layer 4 (CUT) REMOTE CONTENT SEARCH — infeasible without full CDN download.

UI: one search box, scope switch [Catalog | Database | Extracted],
results clickable -> selects item in tree + opens context drawer.

## 7. Delta specification (bundle-level only)

- Identity key: (pool, logical_path). Change signal: new_hash (md5), size sanity.
- States: ADDED / MODIFIED / REMOVED / UNCHANGED vs acknowledged baseline.
- Combined "What's New" = CDN manifest delta + master.db row-level delta
  (added/changed/removed rows by PK; new tables listed). DB delta is for
  datamine awareness, NOT translation carry-over.
- One click: queue delta download with chosen stop stage; movies unchecked
  by default with size warning. Dry-run before any download.
- Reports: Markdown/CSV/JSON changelog. Removed items reported, never downloaded.

## 8. Revised phase plan

Phase 0  Probe & smoke test (NO language bake-off):
         roboninon.win HEAD/ranged GET probe; live manifest fixture capture;
         UnityPy 1.25 smoke test on one live storydata + one texture bundle;
         archive legacy (tag + zip); overlap matrix of OLD/OLD2/modules.
         Exit: probe results documented; manifest parser fixture test green.
Phase 1  Catalog core: version discovery, 2-hash parser, snapshots, virtual
         tree, catalog search. Exit: browse + search full catalog, no code edits.
Phase 2  Context engine: immutable DB open, updater, glossary resolver,
         DB context search + reverse lookup, context drawer data.
         Exit: JP text search -> resolved story -> CDN bundle in <= 3 clicks.
Phase 3  Download + pipeline: streaming downloader, MD5 cache, stop stages,
         story decode, subtitle decode, texture PNG. Local reprocessing.
         Exit: raw never overwritten; re-run downloads nothing; stages independent.
Phase 4  Delta center: baseline, combined delta view, dry-run, reports,
         selective queue. Exit: simulated update -> new text/texture list in
         <= 3 clicks -> one-click download.
Phase 5  GUI completion + minimal CLI (sync/delta/fetch) + drawer polish.
Phase 6  Opt-in movie/audio, packaging, English docs, QA.

## 9. Acceptance additions (on top of KAE-UNIFY-002 Sec.14)

[ ] No translation management, CAT export, carry-over, or repack UI exists.
[ ] Stack is Python + PySide6 + UnityPy 1.25.x; no second runtime.
[ ] DB context search resolves a known JP string to its CDN bundle path.
[ ] Catalog search works over the full manifest without downloading contents.
[ ] Pipeline is a stop-stage selector, not four modes.
[ ] Delta is bundle-level; no old-version bundle storage requirement.
[ ] All "when" information is either first_seen CDN version or a verifiable
    DB schedule column with provenance; nothing fabricated.

## 10. Open decisions requiring owner sign-off

1. Confirm stack lock: Python 3.12 + PySide6 + UnityPy 1.25.x
   (reject C# spike and hybrid fallback)?
2. Confirm full removal of translation/repack FEATURES from Kyouka UI
   (codec stays as a library; raw bundle is the Misora handoff unit)?
3. Confirm CLI is minimal-P1, not full parity-P0?