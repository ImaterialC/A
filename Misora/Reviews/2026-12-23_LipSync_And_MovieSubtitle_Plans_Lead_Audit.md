# Lead Audit: LipSyncOthers (`89074f7`) & Movie Subtitle Editor (`815eb984`) Implementation Plans

- **Date:** 2026-12-23
- **Reviewer:** Lead Web AI (`ImaterialC/Misora-Editor`)
- **Baseline Verified:** `ImaterialC/Misora-Editor` `main@5ba37cd74ba579b66f415dd0230f4d36be6ed577` (internal `1.4.15.38`, Hosted CI 40 suites)
- **Plans Audited:**
  1. `Misora/Plans/2026-12-23_LipSyncOthers_Support_Plan.md` (`89074f76`) — **Verdict: `READY` (GO Slice 1 `LIPSYNC-01` now)**
  2. `Misora/Plans/2026-12-23_Movie_Subtitle_Editor_Plan.md` (`815eb984`) — **Verdict: `READY` (Queue `SUB-01` immediately after `LIPSYNC-01` merges)**

---

## 1. Executive Verdicts & Sequencing

Both plans are backed by fresh full-corpus empirical verification (`713/713` translatable `lipsyncothers_*` bundles and `477/477` `storydata_movie_*` bundles, including byte-identical `save_typetree()` round-trip verification) and avoid shoehorning `MonoBehaviour` assets into `core/story_ast.py`. Neither plan needs a rewrite.

**Execution order (zero merge conflicts, single shared `core/monobehaviour_io.py`):**
1. **`LIPSYNC-01` (Core `bundle_io` `"6000.0.58f2"` fallback + shared `core/monobehaviour_io.py` + `core/lipsync_others.py`)** -> merge to `main`.
2. **Parallel-safe or sequential after `LIPSYNC-01` merges:**
   - **`LIPSYNC-02` (Desktop UI integration for `LipSyncOthers`)**
   - **`SUB-01` (Core `core/subtitle_doc.py` + `core/subtitle_io.py` + `core/subtitle_codec.py` + undo/search, reusing merged `core/monobehaviour_io.py`)** -> **`SUB-02` (Dedicated Subtitle Workspace UI `ui/subtitle_editor.py`)** -> **`SUB-03` (MTL/AI/Timing utilities)**.
3. **Track B (Unified Native Glossary v4 + Story CLI v2)** across all 3 narrative bundle families once core I/O slices are on `main`.

---

## 2. Audit of Plan 1: `LipSyncOthers` (`89074f76`) — `READY`

### Verified Strengths
- **Full 713-bundle empirical grounding:** Confirmed `713/713` exact-1 `Elements.LipSyncOthersData` with embedded TypeTree, `272` bundles with non-empty `float32 Params` (proving verbatim TypeTree in-place patching is mandatory), `327/327` zero-diff raw `MonoBehaviour` no-op round-trips, `6` zero-JP `gacha` bundles (including `1323` with `recordList == []`), exact newline edge cases (`3` raw LF, `2` raw CRLF, `1` mixed `love_1812` #8), and `0` duplicate `voice_id`.
- **Clean domain separation:** `LipSyncOthersDocument` duck-types read/edit projection with explicit capability flags (`supports_structural_edits=False`, `supports_speaker_edit=False`, `supports_raw_commands_edit=False`) while keeping `core/story_ast.py` untouched.
- **Dual-mode row filter (`require_japanese=True` for CLI vs `False` for Desktop Editor):** Prevents locking out translators when reopening already-translated English `love`/`shiori`/`gacha` bundles.
- **Monkey-patch safety:** `NoTextAssetBundleError(BundleIOError)` preserves all 5 legacy test suites patching `misora.load_bundle_story`.
- **In-memory rollback on save verification failure:** Restores `mb_obj` raw bytes if `.tmp` verification fails so live `MisoraApp` environments are never half-mutated.

### Execution Notes for `LIPSYNC-01` (Apply During Coding — No Plan Rewrite Needed)
1. **Public-repo path hygiene:** Do NOT hardcode `D:\CDN\a\lipsyncothers\assetbundle` inside `tests/test_lipsync_others_io.py`; gate optional local CDN smoke tests via an environment variable (e.g., `MISORA_CDN_ROOT`).
2. **Make `core/monobehaviour_io.py` directly ready for `SUB-01` (`Elements.SubtitleData`):** Support an optional `verify_tree_fn` callback (defaulting to exact dict equality) and verify `m_Script` `(namespace, class_name)` parity on reopen so `core/subtitle_io.py` can reuse `save_monobehaviour_typetree()` verbatim (including exact 4-byte `float32` bit checks).
3. **CI suite-count pins & local worktree safety:** Keep `__version__ = "1.4.15.38"` untouched; if registering a new headless suite in `.github/workflows/ci-headless.yml` (`40 -> 41`), update all CI suite-count pins in sync (handled by Chores Agent). Note local `D:\Misora-Editor` has superseded uncommitted `core/story_packet.py` on `fix/story-packet-voice-resolution` — preserve it untouched (use a clean worktree or branch off `origin/main@5ba37cd7` cleanly without discarding user work).

### Recommended Defaults for Plan 1 Open Questions
1. **PR split:** Two sequential PRs (`LIPSYNC-01` core I/O -> `LIPSYNC-02` desktop UI).
2. **Read-only Speaker UI:** Show `[lipsync_love_1001]` in disabled `entry_speaker` while keeping `box.speaker == ""` in model/CSIF/XUAT.
3. **Folder Search / Replace-All:** Silently skip dummy categories & zero-JP `gacha` bundles with a summary count in Log.

---

## 3. Audit of Plan 2: `Movie Subtitle Editor` (`815eb984`) — `READY` (After `LIPSYNC-01`)

### Verified Strengths
- **Resolved both open ledger `UNVERIFIED` gaps empirically (`477/477` bundles):** 100% `Elements.SubtitleData`, strictly 3 objects per bundle, 1 embedded TypeTree signature, `TargetPlatform = 19`, `max = 69` rows, `2` official negative durations / `1` out-of-order / `8` overlaps (loaded losslessly with non-blocking `⚠` badges), `26` leading/trailing space rows (never auto-`.strip()`), `7/7` byte-identical `save_typetree()` round-trips.
- **Purpose-built Workspace UI without breaking `MOD-01..MOD-13`:** Swapping `right_frame`'s center slot (`self.v_paned` <-> `ui/subtitle_editor.py:SubtitleWorkspaceController`) preserves `MisoraApp`'s 9-mixin MRO and keeps `ChromeMixin` (16 callables / 16 vars), `PanelsMixin` (13 callables), and `MtlDrawerMixin` (26 callables / 1 var) untouched.
- **Aegisub hybrid UX + IEEE-754 `float32` bit-equality:** Eliminates inline Treeview cell IME bugs and prevents silent timestamp drift on text-only edits.

### Alignment & Hygiene Notes for `SUB-01` / `SUB-02` (Apply When Starting After `LIPSYNC-01`)
1. **Single shared `core/monobehaviour_io.py` & `core/bundle_io.py`:** Rebase `SUB-01` onto `main` after `LIPSYNC-01` merges and reuse its `DEFAULT_FALLBACK_UNITY_VERSION = "6000.0.58f2"`, `NoTextAssetBundleError`, and `core/monobehaviour_io.py` instead of creating parallel helpers.
2. **Legacy `misora.load_bundle_story` monkey-patch compatibility (Verified in 5 Test Suites):** Live source search on `main@5ba37cd7` confirmed `test_s1_open_file_safety.py`, `test_p3_s09_replace_all_backups.py`, `test_stab_w1_01_multifile_replace_safety.py`, `test_stab_w1_02_singlefile_replace_undo.py`, and `test_stab_w1_08_state_undo_lifecycle_safety.py` patch `misora.load_bundle_story`. Keep `open_file()` calling `load_bundle_story(file_path)` first and falling back to `MonoBehaviour` dispatch (`LipSyncOthers` / `SubtitleData`) **only** on `NoTextAssetBundleError` rather than replacing `load_bundle_story` with `load_bundle_auto`.
3. **Zero hardcoded local paths:** Gate local CDN corpus smoke tests on `MISORA_CDN_ROOT` env var and never hardcode `D:\CDN` or `D:\Reference\Misora-Reference\` in committed files.
4. **Recommended Defaults for Q1–Q5:** Approve all 5 recommended defaults (`Enter` commit+next / `Shift+Enter` newline+`⚠` badge; global `"6000.0.58f2"` via `LIPSYNC-01`; `Timing Lock = ON` default; skip XUAT auto-sync; `.srt` + `.subtitle.json` Export/Import in `SUB-02`).

---

## 4. Mandatory Live-Client Gate (Both Tracks)

In-memory `UnityPy 1.25.0` `save_typetree()` + `packer="original"` verification is byte-exact for `MonoBehaviour` payloads and non-target SHA-256 hashes, but **live *Princess Connect! Re:Dive* client QA under `PrincessRedirector 2.0.0`** remains `UNVERIFIED` until 1 repacked `love`, 1 repacked `gacha`, and 1 repacked `storydata_movie_*` bundle are verified in-game (rendering, literal `\n` vs raw LF, audio/lip-sync/face cues, and subtitle wrap width).
