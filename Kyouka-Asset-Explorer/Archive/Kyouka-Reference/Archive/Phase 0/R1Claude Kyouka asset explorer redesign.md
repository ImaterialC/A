# Kyouka asset explorer redesign

_Claude · 1 message · exported Nov 30, 2026_

### Claude

Sudah saya periksa dari sisi GitHub publik. Draft skema ada di bawah, dan belum ada yang dibuat atau diubah.

**Temuan dari repo**

- **Kyouka sekarang** adalah suite lokalisasi berbasis `master.db`: search, export CSV/JSON, re-inject, glossary, story codec lossless, dan BepInEx guard, dengan antarmuka TUI/CLI.
- **CDN bridge Kyouka** menurut README hanya mengunduh bundle story dan subtitle. Ini beda dengan PAE yang punya downloader generik berbasis manifest (filter diubah lewat kode). Anda menyebut Kyouka bisa mengunduh seperti PAE, jadi mungkin fitur itu ada di `OLD/` atau `OLD2/`.
- **Redundansi:** `OLD/` dan `OLD2/` ada di dalam repo. Ada juga `master.db-shm` dan `master.db-wal` yang ikut ter-commit di root. File `-wal` bisa berisi potongan halaman DB, padahal README menyatakan repo tidak mendistribusikan `master.db`. Ini perlu dicek.
- **PAE** adalah fork dari `lskyset/priconne-asset-extractor`. Ia mengunduh dan mengonversi unity3d, awb/acb, usm, dan storydata, serta butuh UsmToolkit yang khusus Windows.

**Belum bisa saya verifikasi**

- Isi `OLD/`, `OLD2/`, dan `modules/*.py`. GitHub memblokir akses otomatis ke halaman folder.
- Folder lokal `D:\`, karena saya tidak punya akses.
- Situs `roboninon.win/db/download`. Responsnya terlalu besar untuk dibuka, kemungkinan langsung mengirim file.

Semua itu saya tandai sebagai tugas audit untuk agent yang punya akses disk.

**Konsultasi: window dengan tree folder?** Ya, saya sarankan. Fitur utama Anda (memilih dari daftar folder CDN, melihat item baru setelah update, mencari tanpa tahu istilah developer) jauh lebih cocok dengan tree, centang, badge, dan preview daripada menu teks. Saya sarankan Tkinter/ttk karena sesuai prinsip Kyouka yang tanpa dependensi eksternal. CLI tetap dipertahankan dengan core yang sama. Path CDN itu datar (misalnya `a/storydata_storydata_1058001.unity3d`), jadi foldernya harus dibuat virtual dari pola penamaan, lalu diberi label dari db dan glossary.

**Rebuild atau refactor?** Saya sarankan rebuild kerangka dan core, lalu port modul yang sudah teruji (story codec dengan round-trip byte-exact, db_explorer, glossary). Versi lama diarsipkan lewat git tag dan zip di luar repo, bukan dihapus.

markdown

```markdown
# Kyouka Asset Explorer v2 — Redesign Proposal (Draft 1)

- **Date:** 2026-11-30
- **Status:** DRAFT. Design only. No code has been written or changed.
- **Audience:** (1) an implementation agent with local disk access; (2) other AIs whose proposals will be compared against this one.
- **Repos:** Kyouka `D:\Kyouka-Asset-Explorer`, PAE `D:\priconne-asset-extractor`
- **Target:** Princess Connect! Re:Dive (JP) CDN and `master.db`
- **Language rule:** every UI string, log message, code comment, docstring and doc file MUST be English. Japanese is allowed only in data (glossary, test fixtures, search keywords).

## 1. Purpose

A datamining aid for a fan-translation workflow. Priorities:

1. **P1 — Text-based assets** (story scripts, subtitles, DB text, other TextAssets) and **textures**.
2. **P2 — Everything else**, including audio and movies, as opt-in.
3. **Headline feature:** pick what to download from a browsable list of CDN folders, with no code editing and no prior knowledge of developer naming.
4. **Most wanted feature:** *delta update*. After a game update, show exactly what is new or changed and download only that.

## 2. Audit

### 2.1 Verified from public GitHub (2026-11-30)

| Fact | Source |
|---|---|
| Kyouka = single entry script (interactive TUI + CLI), `.bat` launcher, `modules/` (`db_explorer`, `glossary`, `cdn_bridge`, `story_codec`, `bepinex_guard`), `docs/`, work dirs `input/ text/ output/ exports/ manifests/` | Kyouka README |
| `OLD/` and `OLD2/` live inside the repo; root contains `master.db-shm` and `master.db-wal` | Kyouka repo root |
| Core is stdlib-only; `.unity3d` story handling needs optional `requirements.txt` | Kyouka README |
| CDN bridge is described as downloading story and subtitle bundles with MD5 verification | Kyouka README |
| Three CDN pools: `AssetBundles` (`a/*.unity3d`), `Sound` (`v/ b/ s/`, `.acb/.awb`), `Movie` (`m/*.usm`). URL pattern `https://prd-priconne-redive.akamaized.net/dl/pool/<Pool>/<md5[0:2]>/<md5>` | Kyouka ARCHITECTURE.md |
| `master.db` is opened `mode=ro`, yet `-shm/-wal` files exist in the repo | ARCHITECTURE.md vs repo root |
| Story format is a binary record stream, repacked byte-exact (lossless v2.1 `.txt`) | ARCHITECTURE.md |
| PAE is a fork of `lskyset/priconne-asset-extractor`. Flow: download manifests, then filter by `manifest_filter` / `assetbundle_filter` / `file_filter` by **editing the script** | PAE README + entry script |
| PAE converts unity3d to png/txt, awb/acb to wav, usm to mp4, storydata.bytes to json, and reconstructs `.skel` from `.cysp` (experimental) | PAE README |
| PAE needs UsmToolkit (Windows-only exe). Its own TODO lists "more user friendly" and "remove dependencies" | PAE README |

### 2.2 NOT verified (agent must check locally before designing further)

1. Contents of `OLD/`, `OLD2/`, `modules/*.py`, the root script. Does Kyouka already contain a generic manifest downloader (as the owner believes), or only story/subtitle?
2. Manifest line format (path, md5, category, size?) and how the CDN content version is discovered (community tooling usually calls it "TruthVersion" — confirm).
3. Behaviour of `https://roboninon.win/db/download`. A plain fetch aborted with "response too large", which suggests it streams a large payload. Probe with HEAD or a streamed GET and inspect `ETag`, `Last-Modified`, `Content-Length`, `Content-Disposition`. Do NOT assume an API.
4. Whether `master.db-wal` in the repo contains real DB pages (it would contradict the README's "does not distribute master.db" notice).
5. PAE `src/` internals, `requirements.txt`, and its LICENSE (upstream is a fork; keep attribution when porting code).
6. The owner's belief that the DB and previously extracted outputs already contain human-readable descriptions of assets. Confirm by scanning the DB for title/name tables and by checking what `export-story-index` already yields.

## 3. Recommendations at a glance

| Topic | Recommendation |
|---|---|
| Rebuild vs refactor | Rebuild the shell and core. Port proven modules after characterization tests. Archive the old tree. |
| UI | Windowed GUI with a virtual folder tree (Tkinter/ttk, stdlib). CLI kept as a thin second front-end over the same core. |
| Catalog storage | SQLite catalog with versioned snapshots of CDN manifests. |
| Output control | Per asset class, choose the pipeline stop point: Download only, Extract (no convert), or Convert. |
| DB | Version registry + safe updater + row-level DB diff, all feeding the same delta view. |
| Delta | Snapshot diff keyed by (manifest, path) with md5 as the change signal. |
| Dependencies | Tiered: stdlib core, `[unity]` extra, `[media]` external tools (opt-in). |

## 4. Scope

**In scope:** CDN catalog sync, folder-tree browser, selective download with cache and MD5 verification, extract/convert pipeline (text and texture first), `master.db` update/search/diff/export/re-inject, glossary and label resolution, delta reports, optional audio/movie handling, repo cleanup and archive.

**Out of scope (v2.0):** game client patching or modding, redistributing game data, decrypting anything the update site does not already provide decrypted, automated translation.

## 5. Architecture

Strict layering: `core` knows nothing about UI. GUI and CLI only call services.

```text
kyouka/                      (repo root)
├── kyouka/                  (python package)
│   ├── core/                config, paths, logging, http session (retry/backoff/resume), hashing
│   ├── cdn/                 version discovery, manifest parser, pool URLs, downloader, md5 cache
│   ├── catalog/             sqlite catalog, snapshots, delta engine, virtual tree, node stats
│   ├── db/                  master.db reader (immutable/ro), updater, version registry, row diff,
│   │                        search, category exporter, safe re-injector
│   ├── assets/              unity reader, converters/{text,texture,audio,video,skeleton}, story_codec
│   ├── labels/              layered label resolver (glossary, DB lookups, user overrides)
│   ├── guard/               BepInEx RedirectedResources checker (ported)
│   ├── ui_gui/              Tkinter app (tabs, tree, preview, queue)
│   └── ui_cli/              argparse commands (headless parity)
├── data/                    (gitignored) db/, db/history/, cache/, downloads/, extracted/, converted/, exports/, reports/
├── config/                  config.toml, tree_rules.toml, labels.user.json
├── docs/                    English only: TUTORIAL, ARCHITECTURE, GLOSSARY, MIGRATION
├── tests/                   golden tests (story round-trip), catalog/delta tests, db tests
├── tools/                   optional external binaries (never committed)
└── archive/                 NOT in repo; see section 8
```

Principles: idempotent stages, every download verified against manifest MD5, nothing ever writes to the user's original `master.db`, all paths and tool locations configurable, no network access at import time.

## 6. Data model: catalog, tree, delta

### 6.1 Catalog (SQLite, `data/catalog.sqlite`)

```text
snapshots(id, cdn_version, fetched_at, note, acknowledged_at NULL)
manifests(id, snapshot_id, name, source_url, etag NULL)
entries(snapshot_id, manifest, path, md5, size, type_guess, raw_fields_json)
local_state(path, md5, stage {downloaded|extracted|converted}, output_path, updated_at)
labels_cache(path_prefix, label, source, confidence)
node_stats(snapshot_id, node_path, file_count, total_size, type_counts_json, new_count, changed_count)
```

Indexes on `(snapshot_id, path)` and `(snapshot_id, md5)`. Manifests may hold 100k+ entries: use bulk inserts, precompute `node_stats`, and never load the full tree into the GUI.

### 6.2 Virtual folder tree

CDN paths are flat (example from the repo docs: `a/storydata_storydata_1058001.unity3d`). The tree is therefore **derived**:

1. Level 1: manifest name, then CDN pool/type (`a/ v/ b/ s/ m/`).
2. Deeper levels: split the file stem on `_` into prefix segments; collapse single-child chains; stop splitting when a node has fewer than N files (default 200).
3. Rules live in `config/tree_rules.toml` (regex to folder name, merge/rename/hide), so users can improve grouping without code.
4. Each node shows a label (section 7.5), file count, total size, and badges NEW / CHANGED / PATCHED.
5. Lazy population on expand; filter box with debounce.

### 6.3 Delta engine

- **Key:** `(manifest, path)`. **Change signal:** `md5` (and `size` as a sanity check).
- **CDN states:** NEW, CHANGED, REMOVED, UNCHANGED. **Local states:** NOT_DOWNLOADED, DOWNLOADED, EXTRACTED, CONVERTED, PATCHED (found in BepInEx dir).
- **Baseline** = the last snapshot the user acknowledged. Delta = current snapshot vs baseline. Acknowledging advances the baseline. Old deltas stay re-openable because snapshots are retained.
- **Delta view:** the same virtual tree, filtered to NEW/CHANGED, with per-node counts and a type breakdown. One click: "Download delta with preset X".
- **Reports:** `reports/delta_<from>_<to>.md|csv|json`.
- **Post-download delta (phase 5+):** for CHANGED text bundles, a line-level diff of converted story text; for textures, a hash diff with an optional visual diff image.
- **Watch rules:** saved queries (e.g. `type:text prefix:storydata`) evaluated on every sync. Matches are highlighted and, if enabled, auto-queued.

## 7. Features

### 7.1 CDN browser and selection

- Sync button fetches manifests, stores a snapshot, and shows CDN version and timestamp.
- Tree with tri-state checkboxes (select a folder, a sub-tree, or single files), plus search (`type:`, `new:`, `size:`, `prefix:`, `label:`).
- Dry run: file count, total size, already-cached size, free disk space, before anything downloads.
- Presets (editable): **Translation Kit** (story/subtitle text + UI textures + DB text export), **Text only**, **Textures only**, **Everything except movies**, **Movies (opt-in)**.

### 7.2 Output policy: Download / Extract / Convert

Each asset class has a stop point in the pipeline `download -> extract -> convert`. Presets set defaults. Each class is overridable per job.

| Class | Download only | Extract (no convert) | Convert |
|---|---|---|---|
| Story/subtitle text | `.unity3d` as served | raw TextAsset payload (`.bytes`) | lossless v2.1 `.txt`, subtitle `.json`, `storydata.json` |
| Other TextAsset | `.unity3d` | raw payload | decoded text/json where a codec exists |
| Texture | `.unity3d` | native Texture2D payload + `.meta.json` (format, size) | `.png` (atlas/sprite split optional) |
| Audio (`.acb/.awb`) | as served | n/a (not a Unity bundle) | `.wav` via external tool |
| Movie (`.usm`) | as served | n/a | `.mp4` via external tool |
| Skeleton (`.cysp`) | as served | raw | `.skel` (experimental) |

Rules: raw originals are kept by default so story repack stays byte-exact; converters are plugins registered by class; a missing external tool disables only that converter and tells the user exactly what is missing.

### 7.3 DB integration and updater

1. **Version registry** — `data/db/master.meta.json`: source URL, ETag, Last-Modified, Content-Length, SHA-256, fetched_at, user label.
2. **Check for update** — lightweight HEAD (or ranged GET) against `https://roboninon.win/db/download`; compare with the registry. If the site exposes a real version string, use it. Otherwise fall back to the validators above. Never download the full file just to check.
3. **Update** — stream to a temp file, then validate: SQLite header, `PRAGMA integrity_check`, expected-table fingerprint. Atomic rename into place. The previous DB moves to `data/db/history/master_<utc>.db`.
4. **Safe open** — open via URI `mode=ro&immutable=1`, or on a temp copy, so `-wal`/`-shm` files are never created next to the DB.
5. **DB diff** — compare the new DB with the previous one per table by primary key (the existing `db_explorer` already discovers PKs). Output added/changed/removed rows and a **list of new tables**. This feeds the Delta tab.
6. **Translation carry-over** — delta translation sheets contain only new/changed strings; unchanged JP strings reuse prior translations keyed `table:pk:column`; changed ones are flagged for review.
7. **Existing features retained** — global full-text search, category export (10 folders + uncategorized fallback), CSV with `*_translation` columns, `.translation.json`, re-inject into `master_patched.db`.
8. **Cross-linking** — DB text hit to story ID to CDN bundle path (generalize the existing story index), so a string seen in-game leads directly to the file that contains it.

### 7.4 Sync and update flow

```text
[Check updates] -> DB version check + CDN version check
      |                         |
 download new DB          sync manifests -> new snapshot
      |                         |
   DB diff                CDN delta (NEW/CHANGED/REMOVED)
      \_______________  ________/
                      \/
              Delta tab: one combined "What's new" view
                      |
        [Download delta with preset] -> queue -> extract -> convert -> report
```

### 7.5 Glossary and label resolver

Goal: the user should not need to know developer naming. Resolution order (first hit wins, source and confidence shown):

1. `labels.user.json` (manual overrides)
2. Static glossary (existing `DEVELOPER_GLOSSARY` codenames and ID decoders)
3. `master.db` lookups (unit names, story titles, quest names via embedded IDs)
4. Metadata from already extracted content (e.g. story title inside converted text)
5. Fallback: raw prefix

Unresolved prefixes are collected into an "Unlabeled" report so the glossary grows with use. Labels are displayed as e.g. `Story: <title> (ID 1058001)` in tree and list.

### 7.6 GUI layout (draft)

```text
+--------------------------------------------------------------------------------+
| DB: vXX (current|update available) | CDN: <version> | [Check] [Sync] [Delta]    |
+----------------------+-----------------------------------+---------------------+
| Virtual folder tree  | Entries in selected folder        | Preview / details   |
| [x] a/               | name | label | type | size | state | text / image / meta |
|   [x] storydata      |                                   | md5, labels, local  |
|   [ ] unit           |                                   | path, open folder   |
+----------------------+-----------------------------------+---------------------+
| Queue / Log / Errors  (retry failed, pause, open output)                        |
+--------------------------------------------------------------------------------+
Tabs: Browser | Delta | DB Search | Queue | Settings
```

CLI parity examples: `kyouka sync`, `kyouka delta --since <snapshot>`, `kyouka get --preset translation-kit --new-only`, `kyouka db check|update|diff|search`, `kyouka label <path>`.

## 8. Cleanup and archive plan

**Non-negotiable safety rules:** nothing is deleted before a verified backup exists; the agent never removes user data without an explicit confirmation step; destructive git operations (history rewrite) require owner approval.

1. **Freeze:** create git tag `legacy-v1-archive`, plus a zip of the whole folder outside the repo (e.g. `D:\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip`). Verify the zip opens.
2. **Inventory:** build an overlap matrix across root script, `modules/`, `OLD/`, `OLD2/` and PAE `src/`: function, owner file, duplicate-of, tests present, keep/port/drop. Save as `docs/audit/overlap-matrix.md`.
3. **Characterization tests** for modules that will be ported, first of all the story codec's byte-exact round-trip.
4. **New skeleton** (section 5), then port modules one at a time with tests green at each step. Port PAE downloader/converter logic with attribution and license check.
5. **Remove** `OLD/`, `OLD2/` from the working tree (they remain in the tag and zip).
6. **Hygiene:** `git rm --cached master.db-shm master.db-wal`; add `data/`, `*.db`, `*.db-wal`, `*.db-shm`, `input/`, `output/` to `.gitignore`. If `master.db-wal` contains DB pages, ask the owner whether to purge it from history (`git filter-repo`).
7. **Migration doc:** old command to new command table; how to import existing `exports/`, `text/`, `output/` so no past work is lost.

## 9. QoL ideas

**P0 (include in v2.0)**
- Dry run with size estimate and free-disk guard
- Resumable parallel downloads (default concurrency 4), retry with backoff, MD5 verify, content-addressed cache keyed by md5 (never re-download across versions)
- Presets and saved selections
- Layered labels everywhere (tree, list, reports)
- Combined "What's new" view (CDN delta + DB delta) and exportable delta reports
- Provenance file per job (path, md5, CDN version, DB version, time) for reproducibility
- Log/error panel with one-click retry of failed items
- Per-class output control (section 7.2)

**P1**
- Watch rules with auto-queue after sync
- Translation carry-over and "new/changed strings only" sheets
- Reverse lookup: DB string to bundle; extracted-text full-text search (SQLite FTS5)
- Preview pane: story as readable dialogue (speaker / line), texture zoom and checkerboard background
- BepInEx guard badges ("already patched/dumped")
- Integrity audit: re-verify local files against a snapshot; list orphans
- Quick command bar (Ctrl+K) with the search syntax from 7.1
- Headless `kyouka update --report` for Task Scheduler, writing a delta report
- Offline mode from cached manifests
- Lint check that enforces the English-only rule for UI strings and comments

**P2**
- Optional JP OCR pass (opt-in) to flag textures that contain text
- Perceptual-hash diff of changed textures between versions
- Event timeline: map CDN versions to dates and notes
- Sprite/atlas splitter with names
- Export a "translation project pack" (text + textures + manifest) as a zip
- Per-asset bookmarks/notes stored in the catalog

## 10. Roadmap and acceptance criteria

| Phase | Deliverable | Acceptance |
|---|---|---|
| 0 | Audit, freeze, overlap matrix, characterization tests | Backup verified; matrix reviewed by owner; story round-trip test green on old code |
| 1 | Core, config, HTTP, catalog, manifest sync, snapshots | Two syncs produce two snapshots; delta computed correctly on a synthetic fixture |
| 2 | GUI browser + raw download with cache and MD5 | A folder can be selected and downloaded with no code edits; re-run downloads nothing |
| 3 | Extract/convert pipeline, text and texture first, story codec ported | Output policy matrix works per class; story round-trip stays byte-exact |
| 4 | DB updater, registry, immutable open, search, diff | Update is atomic with rollback to history; no `-wal/-shm` created; diff report generated |
| 5 | Delta center, reports, watch rules, labels | After a simulated update the user gets the list of new text/texture items in at most 3 clicks and downloads them in one |
| 6 | Optional audio/movie, QoL P1 items | Missing external tool degrades gracefully with a clear message |
| 7 | Docs (English), tests, release script | Fresh clone to working GUI with documented steps; no non-English UI/comments |

## 11. Risks

- Manifest or CDN layout changes. Mitigation: parser isolated behind an interface, fixtures from real manifests, clear failure messages.
- Very large manifests and slow Tk tree. Mitigation: lazy nodes, precomputed stats, virtualized list.
- External tools (UsmToolkit) are Windows-only and not bundled. Mitigation: converters are optional plugins with a diagnostics page.
- Unity version drift breaking the reader. Mitigation: pin and test the `[unity]` extra; fall back to raw extract.
- Update site behaviour unknown. Mitigation: isolate in `db/updater.py` behind a provider interface; probe before coding.
- Legal/etiquette: keep the existing Legal Notice, never commit game data or DBs, polite concurrency and rate limits, user supplies/obtains their own data.

## 12. Open decisions (default in bold)

1. Rebuild vs refactor: **rebuild shell/core, port proven modules** / full refactor in place.
2. GUI toolkit: **Tkinter/ttk (stdlib)** / PySide6 (better models, heavy dependency).
3. Archive method: **git tag + external zip** / separate repo.
4. Movies: **opt-in, off by default, size guard** / included in presets.
5. Auto-queue on watch-rule match: **off by default**.
6. Purge `-wal/-shm` from git history if they contain data: **ask owner**.

## 13. Rubric for comparing proposals

Score each 0-5: (a) correctness against the verified facts in 2.1 and honesty about 2.2; (b) delta design soundness (keys, baseline, removed items, DB diff); (c) cleanup safety (backup before delete, tests before port); (d) fit to a translation workflow (text/texture first, carry-over, reverse lookup); (e) UX fit for "choose from CDN folders" without code edits; (f) dependency discipline; (g) testability and acceptance criteria; (h) risk handling; (i) scope control and phasing; (j) compliance with the English-only rule.
```

Draft ini sengaja menandai bagian yang belum bisa saya konfirmasi (Section 2.2) sebagai tugas audit pertama untuk agent. Setelah Anda membandingkannya dengan proposal AI lain, apakah ada keputusan di Section 12 yang ingin Anda ubah sebelum masuk ke tahap build?
