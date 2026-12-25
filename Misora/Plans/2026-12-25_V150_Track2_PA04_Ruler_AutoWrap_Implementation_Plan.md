# Implementation Plan — `v1.5.0` Track 2: `PA-04` Graduation & Artificial-Box Delete, Multi-Tier Auto-Resize Ruler (`DEC-08`), and Smart Auto Word Wrap

- **Status:** Finalized Implementation Plan (Audited & Expanded against live local source/tests — ready for Project Lead approval)
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `main` `66a91bfd0a2b2aec5779e9a295bdd7f10dc430af` (2 commits ahead of `2cd61331`: includes `a4b002b0` PA-01 `select_active_editor_text` `hasattr` guard + `66a91bfd` symbol index regeneration)
- **Version & CI Policy (`DEC-01A` / `DEC-16`):** Keep internal `__version__ = "1.4.15.38"` during Track 2 (`v1.5.0` promotion happens only in the dedicated final release-cut PR after Tracks 1–4 pass). Keep Hosted CI pinned at **43 suites** (add all new headless tests inside existing registered suites to avoid governance pin churn).
- **Provenance Pointers:**
  - Lead Draft Plan audited: `ImaterialC/A` `Misora/Plans/2026-12-25_V150_Track2_PA04_Ruler_AutoWrap_Draft_Plan.md` (`b97cac54`)
  - Master Roadmap & Empirical Measurements: `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (`68ade666`)

---

## Goal Description

Deliver `v1.5.0` Track 2 across three tightly coupled desktop editing workflows while preserving every Misora AST, Undo, Lock, Mixin, WCAG, and Hosted CI invariant:

1. **`WISH-08` — Graduate `PA-04` & Delete Artificial / Inserted Box Only:** Remove the blocking `EXPERIMENTAL` confirmation modal on continuation box insertion (live *Princess Connect! Re:Dive* client test passed with zero freeze), update UI/docs/test pins, and add safe **artificial-box-only deletion** (original story boxes remain strictly protected) with byte-exact Undo/Redo and fail-closed cross-session persistence.
2. **`WISH-01` — Multi-Tier Auto-Resize Ruler & Vertical-to-Horizontal Coupling (`DEC-08` Amendment):** Upgrade the active-font pixel ruler, header metric pill, and overflow highlights to model Priconne's empirical auto-resize tiers (`T1 <=54d`, `T2 55..59d`, `T3 60..66d`, `T4 67..74d`, `T5 >=75d`) and live vertical coupling (`4L -> Tier 3 / 66d`, `5L+ -> Tier 5 / 75+d`).
3. **`WISH-07` — Smart Auto Word Wrap (`55..59` Tolerance + Auto Insert Box Integration):** Add opt-in Tier-2 (`55..59d`, `<=3L`) tolerance and opt-in automatic continuation-box spillover (`>3L`) with lossless NGUI tag balancing across split box boundaries, single atomic `DocumentRecordsDelta` undo, and conservative multi-segment protection.

---

## Audit Critique & Resolution of All 7 Lead Draft Open Points

Every open point from Section 6 of the Lead draft plan was verified directly against local `D:\Misora-Editor` source and tests:

| # | Draft Open Point | Live Codebase Verdict & Action |
|---|---|---|
| **1** | Track 1 CI guard (`select_active_editor_text`) on `main@2cd61331` | **Already resolved on `main@66a91bfd`.** Commit `a4b002b0` added `hasattr(widget, "tag_remove")` and `not hasattr(widget, "compare") or widget.compare(...)` in [ui/pa01_layout.py](file:///D:/Misora-Editor/ui/pa01_layout.py#L462-L470); `66a91bfd` regenerated `MISORA_SYMBOL_INDEX.md`. Verified read-only: `py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_pa01_layout_helpers` -> **15 tests in 0.013s — OK**. Branch Track 2 from `66a91bfd` and omit redundant guard work. |
| **2** | Cross-session artificial-box identity (Option A vs Option B) | **Lock Option A (Hardened SHA-256 + Exact Descriptor App-Local Registry next to `CONFIG_PATH`).** See User Review Required §2 below. Gives cryptographic zero false positives, zero binary mutation, zero game-folder clutter, automatic test isolation via `CONFIG_PATH`, and byte-exact `Insert -> Save -> Reopen -> Delete`. |
| **3** | Delete UI placement (`WISH-08`) | **Lock `Edit -> Delete Inserted Box` (`Ctrl+Alt+Backspace`) + conditional Row 2 `[Inserted]` pill & compact `Delete Box` button + All Script `[Inserted]` badge on existing `card.lbl_segs`.** Zero Row 3 button addition (preserves `768px` narrow reachability & `T-08b`), zero `PanelsMixin`/`ChromeMixin`/`AllScriptViewMixin` callable or `tk.*Var` lock breaks. |
| **4** | Ruler label & overflow test pins (`WISH-01`) | **Audited verbatim across 4 suites.** Both `test_v15_s02_fonts_ruler_metrics.py:175-189` and `test_v15_s09_core_fixes_54d.py:456-464` explicitly assert `">54d"`, AND `test_t04_overflow_line4_numerator.py:98-130` + `test_v15_s02:216-231` assert `#c9184a`/`#ff5c7c` fg and legacy 6-key `_measure_dialogue_metrics()` mock dicts. Full intentional pin update table included in Section 5. |
| **5** | Line-4 horizontal `>66d` rule (`WISH-01`) | **Locked unambiguously:** `effective_tier = max(horiz_tier, vert_tier)`. A 4-line box with `<=66d` is Tier 3 (`66d`); with `67..74d` is Tier 4 (`74d`); with `>=75d` is Tier 5 (`75+d`). A 5+-line box is always Tier 5 (`75+d`). |
| **6** | Multi-segment & NGUI tag carry-over (`WISH-07`) | **Locked:** Single-segment boxes auto-split with ordered NGUI open/close tag-stack carry-over across `[b]`, `[i]`, `[u]`, `[s]`, `[sub]`, `[sup]`, `[c]`, `[url=...]`, `[size=...]`, `<size=...>`, `[RRGGBB(AA)]`, `[c0-c1]`, `[-]`, `[/]`. Multi-segment boxes wrap in-place (checking Tier-2 tolerance on combined `box.clean_text`) and stay **unsplit** (fail-closed) to protect mid-box `face`/`se`/`wait` staging sync. |
| **7** | Exact test-gate inventory & Sub-PR split | **Strongly recommend 2 sequential PRs (Track 2A -> Track 2B)** and enumerate every pinned assertion verbatim in Section 5. |

### 9 Additional Engineering Catches Surfaced During Audit

1. **Windows OS Shortcut Trap (`Ctrl+Alt+Delete`):** The draft mentioned optional `Ctrl+Alt+Delete`. On Windows, `Ctrl+Alt+Delete` is the kernel-intercepted Secure Attention Sequence (SAS) and never reaches Tk! Replaced with **`Ctrl+Alt+Backspace`** (`<Control-Alt-BackSpace>`), which matches Misora's `Ctrl+Alt+X/C/V/A` box-action chord and avoids both OS interception and `Text` widget `Ctrl+Shift+Delete` line-deletion habits.
2. **Return Dict Key Name Mismatch:** Draft Section 3.2 wrote `still_over_3_lines`, but live [misora.py](file:///D:/Misora-Editor/misora.py#L15707-L15835) uses **`still_over_3`** and **`total_targets`**. Keep existing keys exact; add `"inserted_boxes"`, `"skipped_tolerance"`, `"skipped_multiseg_split"`.
3. **4-Line Short-Text Split Bug:** When `auto_insert_boxes=True` runs on a 4-line box whose lines are already `<=54d`, `wrap_text()` returns `changed=False` with `new_lines=4`. Splitting MUST trigger on `res.changed or (effective_auto_insert and res.new_lines > DIALOGUE_MAX_LINES)`, not only `if res.changed`.
4. **Synthetic Breaker Ownership (`_pa04_owner_uid`):** Stamping `_pa04_owner_uid = new_rec.uid` on synthetic leading/trailing `touch#10` records in `insert_continuation_box()` (and transferring trailing ownership when inserting a second continuation box right before an existing synthetic trailing breaker) guarantees **byte-exact** `Insert -> Delete` AND nested `Insert C1 -> Insert C2 -> Delete C1 -> Delete C2` with zero global scanning.
5. **Cross-Session Reopen JP-Key Exclusion (`DEC-19`):** In [misora.py:open_file()](file:///D:/Misora-Editor/misora.py#L5204-L5208), re-tagged persisted artificial boxes MUST be applied **before** building `_original_jp_by_uid` and excluded from it, so reopened artificial boxes never acquire fake JP keys and stay excluded from Glossary v4 armed targets.
6. **Legacy 6-Key Metrics Mock Safety (`test_t04` Probe 3):** `_update_char_overflow_indicator()` must compute tier via `compute_dialogue_tier()` fallback whenever a mocked `_measure_dialogue_metrics()` dict omits `"tier"`.
7. **Ruler Decade-Label Collision Suppression:** Old `_draw_single_pixel_ruler()` drew `"60"` and `"70"` decade labels, which would collide with `"59"` and `"74"`. Suppress generic decade labels for `50, 60, 70`, anchor `"54d"`, `"59"`, `"66"`, `"74"` `"ne"` and `"75+"` `"nw"`, and enforce a dynamic `last_right_x` bbox collision guard for all font sizes `8..24`.
8. **Dynamic Ruler Active-Tier Coupling:** `WISH-01` explicitly requests that the ruler dynamically reflect active tier coupling when a box reaches 4L (`66d`) or 5L (`75+d`). Add `active_tier` / `active_line_count` highlighting to `_draw_single_pixel_ruler()` on `ruler_clean`, redrawn only when `(effective_tier, vert_tier)` changes (zero typing overhead).
9. **Multi-Segment Combined Tolerance Check:** For `len(box.segs) > 1`, evaluating Tier-2 tolerance per segment independently would falsely spare a `35d + 35d = 70d` combined line. Evaluate Tier-2 tolerance on combined `box.clean_text` first.

---

## User Review Required

> [!IMPORTANT]
> **Decision 1 — Recommended 2-PR Split (`Track 2A` -> `Track 2B`)**
> I strongly recommend executing Track 2 as **two sequential, low-blast-radius PRs**:
> - **PR 2A (`WISH-08`):** `PA-04` graduation (modal removal + copy/docs) + `Delete Inserted Box` (artificial-only protection, `_pa04_owner_uid` synthetic breaker cleanup, SHA-256 fail-closed cross-session registry, UI cues).
> - **PR 2B (`WISH-01` + `WISH-07`):** Pure-Python `core/ruler_tiers.py`, multi-tier auto-resize ruler + dynamic 4L/5L coupling + `DEC-08` amendment, and Smart Auto Word Wrap (`55..59` tolerance + Auto Insert Box with NGUI tag balancing).
>
> *Why:* Almost zero overlapping test files between 2A (`test_pa01_*`, `test_pa04_*`) and 2B (`test_v15_s02`, `test_v15_s06`, `test_v15_s09`, `test_t04`); Track 2B cleanly builds Auto Insert Box on top of Track 2A's graduated continuation-box engine; and visual QA is faster and easier to isolate. *(If you prefer a single combined Track 2 PR, both component specs below merge cleanly into one branch with zero structural conflict.)*

> [!IMPORTANT]
> **Decision 2 — Cross-Session Artificial-Box Persistence (Option A Recommended)**
> - **Recommended (Option A — SHA-256 + Exact Descriptor App-Local Registry):** Save an atomic JSON registry (`misora_artificial_boxes.json` alongside `CONFIG_PATH`, capped at 500 LRU entries) keyed by the **exact `sha256` of the saved `.unity3d` / `.v2.txt` file**, recording each artificial box's `(box_idx, record_idx, kind, speaker, text_sha256, extra_args, has_leading_synth_breaker, has_trailing_synth_breaker)`. On `open_file()`, re-tag ONLY when **both** the file's `sha256` AND 100% of descriptors match verbatim; any external edit or mismatch fails closed (all boxes treated as protected originals).
> - **Alternative (Option B — Session-Strict):** Zero disk persistence; any artificial box saved and reopened in a later session becomes permanently undeletable.
> - *Trade-off:* Option A adds ~90 lines of pure stdlib code in `core/continuation_box.py`, mutates zero `.unity3d` bytes, creates zero clutter in game folders, even survives moving/copying patched bundles (preparing smoothly for Track 3 `RedirectedResources`), and avoids frustrating translators who reopen a file the next day to prune an auto-inserted box.

> [!WARNING]
> **Decision 3 — Intentional Test-Pin Updates (`WISH-08` & `WISH-01`)**
> Graduating `PA-04` and upgrading the ruler from single-tier `54d | >54d` to multi-tier `54d / 59 / 66 / 74 / 75+` deliberately supersedes legacy assertions in:
> - **Track 2A:** `test_pa01_layout_contract.py`, `test_pa01_layout_helpers.py`, `test_pa04_headless_contract.py`, `test_pa04_live_tk.py`.
> - **Track 2B:** `test_v15_s02_fonts_ruler_metrics.py`, `test_v15_s09_core_fixes_54d.py`, `test_t04_overflow_line4_numerator.py`.
> Every single affected assertion is listed verbatim in Section 5 below. Existing regression guards (`54/54d · 1/3L` muted for Tier 1, `>54` sub-digit prefix, `line_overflow` tag ranges on `>54d` and `>=4L`, Box 0 `57d x 5L` immunity) remain 100% intact.

---

## Architecture & Data-Flow Overview

```mermaid
flowchart TD
    subgraph Track2A["Track 2A — WISH-08: PA-04 Graduation & Artificial-Box Delete"]
        InsertBtn["Row 3 Insert / Edit -> Insert Continuation Box"] --> OnInsert["misora.on_insert_continuation_box()\n(Direct insert, no modal; non-blocking hazard note)"]
        OnInsert --> CoreInsert["core.continuation_box.insert_continuation_box()\nStamps _pa04_continuation + _pa04_owner_uid on synth touch#10"]
        CoreInsert --> DeltaIns["Single Atomic DocumentRecordsDelta"]
        OnSave["misora.on_save()"] --> Registry["App-Local SHA-256 Registry\n(CONFIG_PATH.parent / misora_artificial_boxes.json)"]
        OpenFile["misora.open_file()"] --> Registry
        Registry -- "Exact SHA-256 + 100% descriptor match\n(fail-closed on mismatch)" --> Retag["Re-stamp _pa04_continuation + _pa04_owner_uid\n(Excluded from _original_jp_by_uid & Glossary v4)"]
        DeleteUI["Edit -> Delete Inserted Box (Ctrl+Alt+Backspace)\n+ Conditional Row 2 Delete Box button"] --> OnDelete["misora.on_delete_artificial_box()\n(Fails closed on Original / Locked / Box 0 / Batch)"]
        OnDelete --> CoreDel["core.continuation_box.delete_artificial_box()\nByte-exact record + synth breaker cleanup"]
        CoreDel --> DeltaDel["Single Atomic DocumentRecordsDelta"]
    end

    subgraph Track2B["Track 2B — WISH-01 Multi-Tier Ruler & WISH-07 Smart Auto Word Wrap"]
        RulerSpec["core.ruler_tiers (pure stdlib)\n54 / 59 / 66 / 74 / 75+\n4L->T3(66d), 5L+->T5(75+d)"] --> Metrics["misora._measure_dialogue_metrics()\nAdditive tier fields + legacy 6 keys preserved"]
        Metrics --> Pill["Header Pill lbl_char_overflow\nWCAG >= 4.5 Tier 1..5 colors"]
        Metrics --> CanvasRuler["Pixel Ruler _draw_single_pixel_ruler()\nTier bands + dynamic 4L/5L active highlight"]
        Metrics --> Tags["Editor Highlights\nline_overflow (>54d / >=4L) + line_overflow_tier2 (55..59d)"]
        RulerSpec --> WrapCore["core.word_wrap\nwrap_text(..., tolerance_max_width_px=w_59)\nsplit_wrapped_lines_into_boxes() + NGUI tag stack"]
        WWDialog["AutoWordWrapDialog\n+ Tier-2 Tolerance (55-59d)\n+ Auto-Insert Continuation Box (>3L)"] --> ApplyWrap["misora.apply_auto_word_wrap()\nDescending targets, single-seg split, multi-seg safe"]
        ApplyWrap --> CoreInsert
        ApplyWrap --> UndoBranch{"inserted_boxes > 0?"}
        UndoBranch -- "Yes" --> DeltaWrap["Single Atomic DocumentRecordsDelta"]
        UndoBranch -- "No" --> BatchWrap["Lightweight BoxEditDelta Batch"]
    end
```

---

## Proposed Changes

### Track 2A — `WISH-08`: `PA-04` Graduation & Delete Artificial / Inserted Box Only

#### [MODIFY] [core/continuation_box.py](file:///D:/Misora-Editor/core/continuation_box.py)

1. **Synthetic Breaker Ownership Tracking (`_PA04_OWNER_UID_ATTR = "_pa04_owner_uid"`):**
   - In `insert_continuation_box()`:
     - Stamp `setattr(leading_breaker, _PA04_OWNER_UID_ATTR, new_rec.uid)` on the synthetic leading `touch#10`.
     - If `need_trailing_breaker` is `True`, stamp `setattr(trailing_breaker, _PA04_OWNER_UID_ATTR, new_rec.uid)` on the synthetic trailing `touch#10`.
     - **Nested Insertion Ownership Transfer:** If `first_active_after` is an empty `touch#10` already carrying `_pa04_owner_uid` (i.e., the user inserted `Cont2` immediately after `Cont1` right before `Cont1`'s synthetic trailing breaker before `end#125`), transfer `setattr(first_active_after, _PA04_OWNER_UID_ATTR, new_rec.uid)`. This ensures even nested `Insert C1 -> Insert C2 -> Delete C1 -> Delete C2` restores the exact original binary byte-for-byte.
2. **Pure Artificial-Box Predicate:**
   ```python
   def is_artificial_box(doc: Any, box_idx: int) -> bool:
       """Return True iff *box_idx* is a valid StoryDocument box whose segments are all PA-04 continuation records."""
       if not isinstance(doc, StoryDocument) or not doc.boxes:
           return False
       if isinstance(box_idx, bool) or not isinstance(box_idx, int):
           return False
       if not (0 <= box_idx < len(doc.boxes)):
           return False
       segs = doc.boxes[box_idx].segs
       return bool(segs) and all(is_continuation_record(s.record) for s in segs)
   ```
3. **Pure Byte-Exact AST Deletion (`delete_artificial_box`):**
   ```python
   def delete_artificial_box(
       doc: StoryDocument,
       box_idx: int,
       *,
       is_box0: bool = False,
   ) -> int:
   ```
   - **Fail-closed guards:** Reject invalid/empty `doc`, `is_box0=True`, non-int/bool or out-of-range `box_idx`, `not is_artificial_box(doc, box_idx)`, or unowned/tombstoned segment records (`ValueError`/`IndexError`).
   - **Localized Record & Synthetic Breaker Removal (never scans or mutates unrelated `touch#10` UIDs):**
     - Collect `owned_uids = {s.record.uid for s in target_box.segs}` and locate `first_seg_pos`, `last_seg_pos` in `doc.records`.
     - Locate `prev_active_rec` (nearest active record `< first_seg_pos`, skipping `doc.removed_records`) and `next_active_rec` (nearest active record `> last_seg_pos`, skipping `doc.removed_records`).
     - Compute `surviving_would_merge(remove_uids) -> bool`: scans backward from `first_seg_pos` and forward from `last_seg_pos` (stopping at any surviving `DEFAULT_BREAKER_IDS`) to check if the nearest surviving preceding and following `DEFAULT_TEXT_CMDS` share identical `(cmd_name, speaker)` with zero surviving breaker between them.
     - **Leading `touch#10` removal:** If `prev_active_rec` is an empty `touch#10` (`cmd_id == 10 and not args`):
       - Remove it if `getattr(prev_active_rec, _PA04_OWNER_UID_ATTR, None) in owned_uids` OR (untagged reopened fallback AND `not surviving_would_merge(owned_uids | {prev_active_rec.uid})`).
       - Still double-check `not surviving_would_merge(uids_to_remove)` before adding it so two original boxes can NEVER merge under any edit sequence (e.g., if the user changed surrounding speakers).
     - **Trailing `touch#10` removal:** If `next_active_rec` is an empty `touch#10` (`cmd_id == 10 and not args`):
       - Case A (Owned synthetic trailing breaker): `getattr(next_active_rec, _PA04_OWNER_UID_ATTR, None) in owned_uids` -> remove it provided `not surviving_would_merge(uids_to_remove | {next_active_rec.uid})`.
       - Case B (Duplicate boundary breaker fallback): if `prev_active_rec` was NOT removed (still an active empty `touch#10`) AND `next_active_rec` is an immediately adjacent empty `touch#10` -> remove `next_active_rec` only if `not surviving_would_merge(...)` (prevents double `touch#10` at splice boundary).
     - Filter `doc.records = [r for r in doc.records if r.uid not in uids_to_remove]`, prune `doc.removed_records &= {r.uid for r in doc.records}`, call `doc._rebuild_boxes()`, assert `len(doc.boxes) == old_box_count - 1`.
     - Return recommended next active index: `max(0, min(box_idx - 1, len(doc.boxes) - 1))` (or `0` if empty).
4. **Cross-Session SHA-256 + Exact Descriptor Fail-Closed Registry (Pure Stdlib + `core.text_encoding`):**
   - `ARTIFICAL_BOX_REGISTRY_SCHEMA = 1`, `MAX_REGISTRY_ENTRIES = 500`.
   - `build_artificial_box_descriptors(doc: StoryDocument) -> List[Dict[str, Any]]`:
     - For each artificial box `i` (`is_artificial_box(doc, i)` and `len(box.segs) == 1`): records `box_idx`, `record_idx`, `kind`, `speaker`, `text_sha256` (SHA-256 of `rec.args[1]` for `print` or `rec.args[0]` for `tag` — normalized against `DEF-01` `" "` vs `""` via `doc.to_binary()` / `from_binary()` parity!), `extra_args`, `has_leading_synth_breaker` (bool: whether immediately preceding active record is empty `touch#10` with `_pa04_owner_uid == rec.uid`), `has_trailing_synth_breaker` (bool: whether immediately following active record is empty `touch#10` with `_pa04_owner_uid == rec.uid`).
     - *Subtle `DEF-01` serialization note:* When an artificial box is saved while still blank `""`, `StoryDocument.to_binary()` serializes `""` as `" "` (`DEF-01`), and `from_binary()` reloads `" "` (whereas `.v2.txt` serializes `""` as `\e` and reloads `""`). Therefore, compute `text_sha256` on the **post-serialization canonical text** (or normalize `""` and `" "` identically when `is_bundle=True` -> hash `" "` if `raw == ""` else `raw`, matching `to_binary()`!). That guarantees saving even a still-blank artificial box into `.unity3d` and reopening it matches 100%!
   - `save_artificial_box_registry_entry(registry_path: Path, file_sha256: str, doc: StoryDocument, *, source_path: str = "", is_bundle: bool = True) -> None`:
     - Loads existing registry safely (ignoring corrupt/unreadable JSON gracefully), updates/deletes entry for `file_sha256` (deletes if `descriptors` is empty), enforces 500-entry LRU cap, and writes atomically via `write_atomic_encoded(..., encoding="utf-8", has_bom=False, newline="\n")`.
   - `restore_artificial_box_tags(registry_path: Path, file_sha256: str, doc: StoryDocument) -> int`:
     - Fail-closed: returns `0` immediately on missing file, invalid JSON, schema mismatch, or missing `file_sha256`.
     - Validates **every** descriptor in the entry before mutating ANY record (all-or-nothing transaction):
       - `0 <= box_idx < len(doc.boxes)`, `len(box.segs) == 1`, `box.voice_cue == ""`, `record_idx` points to `box.segs[0].record`, `(kind, speaker, text_sha256, extra_args)` match 100%, and any claimed leading/trailing synthetic breaker is an active empty `touch#10` immediately adjacent to `record_idx`.
     - If ALL descriptors verify, stamps `_pa04_continuation = True` on each verified record and `_pa04_owner_uid = rec.uid` on each verified synthetic leading/trailing `touch#10`, returning the count restored. Otherwise mutates nothing and returns `0`.
   - Note: `core/continuation_box.py` imports ONLY stdlib (`hashlib`, `json`, `time`, `pathlib`, `typing`) + `core.story_ast` + `core.text_encoding` (zero `tkinter`, `UnityPy`, `misora`, `ui`).

---

#### [MODIFY] [ui/pa01_layout.py](file:///D:/Misora-Editor/ui/pa01_layout.py)

1. Update `_CONTINUATION_PREFIX = "Insert Continuation Box — "` (removes `(Experimental)`).
2. Add pure helper `delete_artificial_action_state(app: Any) -> Tuple[Optional[str], bool, bool]` returning `(disabled_reason, is_artificial, can_delete)`:
   - Checks `subtitle_session`, `current_doc`, `supports_structural_edits`, `is_box0_active`, valid `current_box_idx`, `is_artificial_box(doc, idx)`, and `is_box_locked(idx)`.
   - Disabled reasons:
     - Not artificial -> `"Only inserted continuation boxes can be deleted (original story boxes are protected)"`
     - Artificial but locked -> `"Unlock this inserted box (Ctrl+L) before deleting"`
     - Eligible -> `None`, `is_artificial=True`, `can_delete=True`.
3. Extend `sync_box_actions(app)` to ALSO sync:
   - `edit_menu` entry `_idx_edit_delete_artificial` (`"normal"` iff `can_delete`, else `"disabled"`).
   - Conditional Row 2 indicator & compact button (`lbl_inserted_badge` and `btn_delete_artificial_box` if present on `app`):
     - When `is_artificial` is `True`: pack/show both in `speaker_view_row` (compact `[Inserted]` badge + `Delete Box` button enabled iff `can_delete`, with tooltip explaining lock state if disabled).
     - When `is_artificial` is `False`: `pack_forget()` both so original boxes have **zero** extra Row 2 clutter and `768px` narrow layout is 100% untouched.

---

#### [MODIFY] [ui/mixins/chrome.py](file:///D:/Misora-Editor/ui/mixins/chrome.py)

- Preserve exact `ChromeMixin` 16 callables and 16 `tk.*Var`s (`test_mod_06`).
- Lines 304–316 (`Edit` menu inside `_build_menus()`):
  - Rename `"Insert Continuation Box (Experimental)..."` -> `"Insert Continuation Box"`.
  - Immediately below `self._idx_edit_insert_continuation`, add:
    ```python
    self.edit_menu.add_command(
        label="Delete Inserted Box",
        command=self.on_delete_artificial_box,
        accelerator="Ctrl+Alt+Backspace",
        state="disabled",
    )
    self._idx_edit_delete_artificial = self.edit_menu.index("end")
    ```

---

#### [MODIFY] [ui/mixins/panels.py](file:///D:/Misora-Editor/ui/mixins/panels.py)

- Preserve exact `PanelsMixin` 13 callables, exact 2 `tk.*Var`, and unmapped `btn_dash` (`test_mod_07`).
- Inside `_build_editor_panels()` on Row 2 (`self.speaker_view_row`, right next to `self.lbl_voice_cue`):
  - Create (initially unmapped — shown only via `sync_box_actions()` when active box is artificial):
    - `self.lbl_inserted_badge`: subtle WCAG-safe pill `[Inserted]`.
    - `self.btn_delete_artificial_box`: compact flat button `Delete Box` bound to `self.on_delete_artificial_box` with 350ms tooltip (`"Delete Inserted Box (Ctrl+Alt+Backspace) — Only inserted continuation boxes can be deleted"`).
  - Row 3 `box_actions_cluster` stays exact 5 buttons (`Select`, `Cut`, `Copy`, `Insert`, `Replace`).

---

#### [MODIFY] [ui/mixins/all_script_view.py](file:///D:/Misora-Editor/ui/mixins/all_script_view.py)

- Preserve exact `AllScriptViewMixin` 55 callables (`test_mod_10`) and zero new card pool widgets.
- In `_patch_as_card_header(self, card, box_idx)` (around line 1116):
  - Reuse existing `card.lbl_segs` (always blank on 1-seg artificial boxes!):
    - If `is_artificial_box(self.current_doc, box_idx)` -> `card.lbl_segs.config(text="[Inserted]", font=...)`.
    - Else -> existing `f"[{len(box.segs)} segs]" if len(box.segs) > 1 else ""`.

---

#### [MODIFY] [misora.py](file:///D:/Misora-Editor/misora.py)

1. **Exports & Imports:** Import `is_artificial_box`, `delete_artificial_box`, `save_artificial_box_registry_entry`, `restore_artificial_box_tags` from `core.continuation_box`. Keep `ContinuationWarningDialog` & `ask_continuation_box_confirmation` imports intact (`DEC-20`).
2. **Graduate `on_insert_continuation_box(self) -> bool`:**
   - Remove blocking `ask_continuation_box_confirmation()` modal call and mid-modal drift gate.
   - Retain all preconditions (no `subtitle_session`, valid `StoryDocument`, `supports_structural_edits`, not Box 0, valid `current_box_idx`, no active undo batch, full widget/card/Quick-Edit flush, post-flush re-verify).
   - Keep `hazards = scan_continuation_hazards(doc, source_idx)`: log hazards and append concise non-blocking toast suffix when `hazards` is non-empty (`f"Inserted continuation Dialogue Box #{ins_idx + 1} (near ADV control command)"`), otherwise `f"Inserted continuation Dialogue Box #{ins_idx + 1}"`.
3. **Add `on_delete_artificial_box(self) -> bool`:**
   - Guard fail-closed: `subtitle_session`, invalid/empty doc, `_reject_unsupported_structural_op("Delete inserted box")`, Box 0, invalid `current_box_idx`, active undo batch (`_batch_depth > 0`).
   - Flush Quick Edit / All Script cards / active widget; re-verify preconditions after flush.
   - Check `is_artificial_box(doc, target_idx)` -> if `False`, show toast `"Original story boxes are protected and cannot be deleted"` and return `False`.
   - Check `self.is_box_locked(target_idx)` -> if `True`, show toast `"Unlock this inserted box (Ctrl+L) before deleting"` and return `False`.
   - Lift modified indices to UIDs; capture `old_records`, `old_removed`, `old_locked_uids`, `old_jp_by_uid`, `old_modified_uids`, `old_selected_boxes` / `selected_uids`, `target_uid`.
   - Execute `next_idx = delete_artificial_box(doc, target_idx)` with full rollback on exception.
   - Remove `target_uid` from `_modified_box_uids` (and `_original_jp_by_uid` if ever present), capture `new_records` / `new_removed` / `new_modified_uids`, record ONE atomic `DocumentRecordsDelta(label=f"Delete Inserted Box #{target_idx + 1}")` with rollback on record error.
   - Remap `_selected_boxes` by surviving UIDs, sync `open_documents[open_k]`, call `_resync_box_indices_from_uids()`, focus `self.current_box_idx = next_idx`, mark dirty, refresh views + Dual View (`refresh_source()` + `_sync_pool_cards()` if All Script) + `_dirty_state_changed()` + `_sync_edit_menu_states()`, show toast `f"Deleted inserted Dialogue Box #{target_idx + 1}"`.
4. **Shortcut Binding (`_bind_shortcuts`):**
   - Bind `<Control-Alt-BackSpace>` to `lambda e: (self.on_delete_artificial_box(), "break")[1]` (also guard inside `_on_misora_shortcut` if needed so `Text` widgets don't swallow it).
5. **Cross-Session SHA-256 Registry Hooks:**
   - Helper `_get_artificial_box_registry_path(self) -> Path`: returns `Path(CONFIG_PATH).parent / "misora_artificial_boxes.json"` (automatically respects `misora.CONFIG_PATH` test patches!).
   - In `open_file()` (fresh disk load branch, right before building `_original_jp_by_uid` at line 5204):
     - Compute/reuse `file_sha256` (from bundle fingerprint or `compute_file_fingerprint(file_path).sha256` for `.v2.txt`) and call `restore_artificial_box_tags(reg_path, file_sha256, doc)`.
     - Exclude `is_artificial_box(doc, i)` when populating `self._original_jp_by_uid` (`DEC-19` / `MAP-025`).
   - In `on_save()` (after successful `.unity3d` bundle write or `.v2.txt` atomic write):
     - Compute/reuse saved file `sha256` (from `_refresh_entry_source_fingerprint` for bundles, or `compute_file_fingerprint(cur_p).sha256` for `.v2.txt`) and call `save_artificial_box_registry_entry(reg_path, saved_sha256, self.current_doc, source_path=str(cur_p), is_bundle=self.is_bundle_file)`.

---

#### [MODIFY] Track 2A Governance Docs
- [docs/project/MANUAL_QA.md](file:///D:/Misora-Editor/docs/project/MANUAL_QA.md): Record Project Lead live *Princess Connect! Re:Dive* sign-off (2026-12-25 — smooth playback, zero freeze) and graduate `PA-04` out of open `EXPERIMENTAL` gate.
- [docs/specs/TECHNICAL_SPEC.md](file:///D:/Misora-Editor/docs/specs/TECHNICAL_SPEC.md): Update `Continuation Box (PA-04)` contract (graduated modal-free insert, `delete_artificial_box`, `_pa04_owner_uid` breaker symmetry, SHA-256 fail-closed cross-session registry).
- [docs/project/FEATURES.md](file:///D:/Misora-Editor/docs/project/FEATURES.md), [docs/project/MILESTONES.md](file:///D:/Misora-Editor/docs/project/MILESTONES.md), [PROJECT_STATE.md](file:///D:/Misora-Editor/PROJECT_STATE.md): Sync `PA-04` graduated status (noting `PA-05c` remains parked/frozen under Issue #40 pending separate Project Lead GO).

---

### Track 2B — `WISH-01` Multi-Tier Auto-Resize Ruler (`DEC-08`) & `WISH-07` Smart Auto Word Wrap

#### [NEW] [core/ruler_tiers.py](file:///D:/Misora-Editor/core/ruler_tiers.py)

Pure-Python stdlib-only module (zero `tkinter`, zero `UnityPy`, zero `misora` — Rule 22 compliant; automatically discovered by `tools/generate_symbol_index.py` via `core/*.py`).

```python
TIER_1_MAX_DIGITS = 54
TIER_2_MAX_DIGITS = 59
TIER_3_MAX_DIGITS = 66
TIER_4_MAX_DIGITS = 74
TIER_BOUNDARY_DIGITS = (54, 59, 66, 74)
DIALOGUE_SAFE_MAX_LINES = 3

@dataclass(frozen=True)
class DialogueTierResult:
    tier: int                          # 1..5
    horiz_tier: int                    # 1..5
    vert_tier: int                     # 1, 3, or 5
    effective_limit_digits: Optional[int]  # 54, 59, 66, 74, or None (75+)
    exceeds_tier1: bool                # >54d or >=4L
    exceeds_tier2: bool                # >59d or >=4L (triggers strict 54/3 wrap when tolerance enabled)
    label_suffix: str                  # "", " · T2", " · T3", " · T4", " · T5"

def digit_sample(count: int) -> str:
    """Return canonical repeating '1234567890' sample of exact length *count*."""
    n = max(0, int(count))
    return ("1234567890" * (n // 10)) + "1234567890"[: (n % 10)]

def compute_tier_reference_widths(measure_fn: Callable[[str], int]) -> Dict[int, int]:
    """Measure pixel boundaries {54: w54, 59: w59, 66: w66, 74: w74} with monotonic floor."""
    ...

def compute_dialogue_tier(
    max_line_px: int,
    line_count: int,
    tier_widths_px: Mapping[int, int],
) -> DialogueTierResult:
    """Compute effective auto-resize tier combining horizontal pixel width and 4L/5L vertical coupling."""
    # horiz_tier: <=w54 -> 1, <=w59 -> 2, <=w66 -> 3, <=w74 -> 4, >w74 -> 5
    # vert_tier:  <=3 -> 1, ==4 -> 3 (66d capacity), >=5 -> 5 (75+d capacity)
    # tier = max(horiz_tier, vert_tier)
    ...

def get_tier_palette(is_light: bool) -> Dict[int, Dict[str, str]]:
    """Return WCAG AA (>= 4.5:1) Light/Dark foreground + subtle ruler band tints for Tiers 1..5."""
    # Light fg on #ffffff/#f8f4ff: T2=#9a5b00, T3=#b84a00, T4=#c43210, T5=#c9184a
    # Dark  fg on #1e1e2e/#252526: T2=#f5c542, T3=#ff9f43, T4=#ff785a, T5=#ff5c7c
    ...
```

---

#### [MODIFY] [core/word_wrap.py](file:///D:/Misora-Editor/core/word_wrap.py)

1. **Extend `WrapResult` (backward-compatible default):**
   - Add `skipped_tolerance: bool = False` at the end of `WrapResult` dataclass (all existing positional/keyword constructions remain valid).
2. **Add Tier-2 Tolerance to `wrap_text()`:**
   ```python
   def wrap_text(
       text: str,
       measure_fn: Callable[[str], int],
       safe_width: int,
       *,
       reflow_existing_breaks: bool = False,
       tolerance_max_width_px: Optional[int] = None,
       max_lines: int = 3,
   ) -> WrapResult:
   ```
   - After computing `logical_lines` (either `raw_lines` when `reflow_existing_breaks=False`, or joined paragraphs when `reflow_existing_breaks=True`):
   - When `tolerance_max_width_px is not None`:
     - Let `tol_w = max(max(1, int(safe_width)), int(tolerance_max_width_px))`.
     - Measure rendered width of each line in `logical_lines` using `_tokenize_line()` + `"".join(t.measured for t in tokens)`.
     - If `len(logical_lines) <= max_lines` AND every line has `width <= tol_w`:
       - Skip wrapping! Return `wrapped_text = "\n".join(logical_lines)`, `changed = (wrapped_text != text)`, `still_overflows_lines = False`, `still_overflows_width = any(w > safe_w)`, `skipped_tolerance = any(w > safe_w)` (True specifically when tolerance spared a `55..59d` line).
     - Otherwise (any line `> tol_w` OR `len(logical_lines) > max_lines`): fall through and wrap every line strictly to `safe_width` (`w_54`)!
3. **Add NGUI-Tag-Balanced Box Splitter (`split_wrapped_lines_into_boxes`):**
   ```python
   def split_wrapped_lines_into_boxes(text: str, max_lines: int = 3) -> List[str]:
   ```
   - Splits `text.split("\n")` into consecutive chunks of at most `max_lines` (`3`) lines.
   - If `len(lines) <= max_lines`: returns `[text]` untouched.
   - Tracks an ordered active NGUI tag stack across every line via `NGUI_TOKEN_RE`:
     - Opens: `[b]`, `[i]`, `[u]`, `[s]`, `[sub]`, `[sup]`, `[c]`, `[url=...]`, `[size=...]`, `<size=...>`, and color/gradient `[RRGGBB]`, `[RRGGBBAA]`, `[c0-c1]`, `[c0,c1]`.
     - Closes: `[-]` pops nearest `"color"`, `[/tag]` / `</size>` pops nearest matching tag kind, `[/]` clears the stack. Unmatched closing tags and malformed tags are ignored losslessly.
     - Atomic tokens (`[rub:...]...[/rub]`, `{playername}`, `{0}`) never alter the stack.
   - At each chunk boundary between chunk `k` and chunk `k+1`:
     - If active stack is non-empty, appends LIFO closing tags (`close_raw`) to chunk `k`'s last line and prepends FIFO opening tags (`open_raw`) to chunk `k+1`'s first line.

---

#### [MODIFY] [core/__init__.py](file:///D:/Misora-Editor/core/__init__.py)

- Re-export `DialogueTierResult`, `TIER_BOUNDARY_DIGITS`, `compute_tier_reference_widths`, `compute_dialogue_tier`, `get_tier_palette` from `.ruler_tiers` and `split_wrapped_lines_into_boxes` from `.word_wrap` (Rule 22: zero Tk/UnityPy).

---

#### [MODIFY] [misora.py](file:///D:/Misora-Editor/misora.py)

1. **Multi-Tier Calibration & Metrics (`_get_tier_reference_widths`, `_measure_dialogue_metrics`):**
   - Add `_get_tier_reference_widths(self) -> Dict[int, int]` calling `compute_tier_reference_widths(self._get_ruler_measure_font().measure)`.
   - Keep `_get_54d_reference_safe_w(self) -> int` delegating to `_get_tier_reference_widths()[54]` (100% backward compatible).
   - In `_measure_dialogue_metrics(self, text: str)`:
     - Retain ALL 6 legacy keys (`safe_w`, `digit_w`, `line_count`, `has_line_overflow`, `has_width_overflow`, `lines`), plus per-line `tier2_overflow_raw_start` (first raw char exceeding `w_59`, or `None`).
     - Add additive keys: `tier_widths_px`, `tier`, `horiz_tier`, `vert_tier`, `effective_limit_digits`, `exceeds_tier2`.
2. **Header Metric Pill (`_update_char_overflow_indicator`):**
   - Keep Box 0 path (`d/57d · L/5L`) 100% untouched.
   - For dialogue boxes: read tier info from `metrics` (with graceful `compute_dialogue_tier()` fallback if a test mocked a legacy 6-key dict!).
   - Format:
     - Tier 1 (`tier == 1`): `f"{d_equiv}/54d · {line_count}/3L"`, `fg=t["fg_muted"]` (exact existing text & muted fg!).
     - Tier 2 (`tier == 2`): `f"{d_prefix}{d_equiv}/59d · {line_count}/3L · T2"`, `fg=palette[2]["fg"]` (WCAG amber).
     - Tier 3 (`tier == 3`): `f"{d_prefix}{d_equiv}/66d · {line_count}/3L · T3"`, `fg=palette[3]["fg"]` (WCAG orange).
     - Tier 4 (`tier == 4`): `f"{d_prefix}{d_equiv}/74d · {line_count}/3L · T4"`, `fg=palette[4]["fg"]` (WCAG deep orange/coral).
     - Tier 5 (`tier == 5`): `f"{d_prefix}{d_equiv}/75+d · {line_count}/3L · T5"`, `fg=palette[5]["fg"]` (WCAG red).
     - Preserve `d_prefix = ">"` when `has_width_overflow` and `d_equiv <= DIALOGUE_MAX_DIGITS` (sub-digit overflow clarity).
   - Cache `new_tier_state = (tier, vert_tier)` on `self._last_ruler_tier_state`; if it changed while in Dialogue view (`not var_continuous_view.get()`), trigger `self._schedule_pixel_ruler_redraw()` so `ruler_clean` dynamically highlights the active coupled tier!
3. **Multi-Tier Pixel Ruler (`_draw_single_pixel_ruler`):**
   - Signature: `def _draw_single_pixel_ruler(self, canvas: tk.Canvas, x0: int, *, active_tier: int = 1, active_vert_tier: int = 1) -> None:` (default args preserve all existing direct test calls!).
   - Compute `tier_widths = self._get_tier_reference_widths()` (`x54`, `x59`, `x66`, `x74`).
   - Draw subtle theme-aware tier band backgrounds:
     - `[x54, x59)`: Tier 2 amber tint
     - `[x59, x66)`: Tier 3 orange tint
     - `[x66, x74)`: Tier 4 coral tint
     - `[x74, cw]`: Tier 5 red tint
   - Draw decade ticks (`0, 10, 20, 30, 40`, skipping `50, 60, 70` numeric labels) + exact tier boundary vertical lines and labels at `54d`, `59`, `66`, `74`, and `75+` (anchored `"ne"` for `54d`/`59`/`66`/`74`, `"nw"` for `75+`), plus `80, 90, ...` beyond `75+`.
   - Enforce a dynamic `last_right_x` bbox collision check across all rendered labels so no two text items EVER overlap at any font size (`8..24`) or DPI (100% / 125% / 150%).
   - **Active Coupled Tier Highlight (Dialogue `ruler_clean`):** When `active_vert_tier >= 3` (4L -> `66d` or 5L+ -> `75+d`) or `active_tier >= 2`, emphasize the active tier's boundary line (`width=3`) and draw a crisp 2px active-capacity accent bar along the bottom edge of the ruler up to that tier's boundary so the translator immediately sees the active horizontal budget expand to `66d` (at 4L) or `75+d` (at 5L+).
4. **Dual-Layer Overflow Highlights (`_apply_overflow_highlights` + tag config at line ~2584):**
   - Configure `line_overflow_tier2` (WCAG-safe subtle amber tint + underline) alongside existing `line_overflow` (crimson/red).
   - Keep `line_overflow` applied identically (`ln >= 4` full line; `ln <= 3` from `overflow_raw_start..end`) so every existing `tag_ranges("line_overflow")` test stays 100% green.
   - When `line_count <= 3` and a line has `overflow_raw_start is not None`: apply `line_overflow_tier2` over `[overflow_raw_start, tier2_overflow_raw_start or end]` and raise `line_overflow_tier2` above `line_overflow` (still below `ngui_tag`, `search_hit`, `sel`). Result: `55..59d` renders amber while `>=60d` and `>=4L` render red!
   - Ensure `txt_dialogue_preview`, `txt_box0_summary`, All Script cards, and `txt_quick_edit` remain 100% immune (`tag_remove("line_overflow_tier2", ...)` alongside `line_overflow`).
5. **Smart Auto Word Wrap (`apply_auto_word_wrap`):**
   ```python
   def apply_auto_word_wrap(
       self,
       scope: str = "all",
       reflow_existing_breaks: bool = False,
       *,
       allow_tier2_tolerance: bool = False,
       auto_insert_boxes: bool = False,
   ) -> Dict[str, int]:
   ```
   - Defaults (`False, False`) keep 100% backward compatibility with all existing callers.
   - Measure `tier_w = self._get_tier_reference_widths()`; `safe_w = tier_w[54]`; `tol_w = tier_w[59] if allow_tier2_tolerance else None`.
   - `effective_auto_insert = bool(auto_insert_boxes and getattr(doc, "supports_structural_edits", True))` (fail-closed on `LipSyncOthersDocument`).
   - If `effective_auto_insert`: guard against active undo batch (`_batch_depth > 0`), flush Quick Edit + All Script cards + active widget, snapshot `old_records`, `old_removed`, `old_locked_uids`, `old_jp_by_uid`, `old_modified_uids`, `active_box_uid`, and `selected_uids`.
   - Iterate `targets` in **descending order (`reversed(targets)`)** when `effective_auto_insert` else ascending:
     - Skip locked boxes (`b_uid in locked_uids` -> `skipped_locked += 1`).
     - **Multi-segment boxes (`len(box.segs) > 1`):**
       - If `tol_w is not None`: evaluate combined `box.clean_text` via `wrap_text(..., tolerance_max_width_px=tol_w, reflow_existing_breaks=reflow_existing_breaks)`. If `res.skipped_tolerance` (combined box fits `<=59d`, `<=3L`), increment `skipped_tolerance += 1` and skip!
       - Otherwise wrap each segment strictly to `safe_w` (`w_54`) as today; never split multi-segment boxes (if still `>3L`, increment `still_over_3` and `skipped_multiseg_split` when `effective_auto_insert`).
     - **Single-segment boxes (`len(box.segs) == 1`):**
       - Run `res = wrap_text(old_tx, measure_fn, safe_w, reflow_existing_breaks=reflow_existing_breaks, tolerance_max_width_px=tol_w)`.
       - If `res.skipped_tolerance` and not `res.changed`: increment `skipped_tolerance += 1` and continue.
       - Compute `chunks = split_wrapped_lines_into_boxes(res.wrapped_text, max_lines=DIALOGUE_MAX_LINES)` when `effective_auto_insert and res.new_lines > DIALOGUE_MAX_LINES`, else `[res.wrapped_text]`.
       - If `len(chunks) > 1`:
         - `doc.inject_box(b_idx, old_sp, chunks[0])` (preserves original voice cue, UID, immutable JP key).
         - Insert `chunks[1:]` in forward order via `insert_continuation_box(doc, prev_idx)` + `doc.inject_box(ins_idx, doc.boxes[ins_idx].speaker, chunk_text)` (preserves `_pa04_continuation = True` and `_pa04_owner_uid`!). Track new UIDs in `_modified_box_uids` (zero JP-key registration per `DEC-19`), increment `inserted_boxes`, `wrapped_count += 1`.
       - Else if `res.changed`:
         - `doc.inject_box(b_idx, old_sp, res.wrapped_text)` and collect `BoxEditDelta`.
   - **Atomic Undo Commit:**
     - If `inserted_boxes > 0`: commit ONE `DocumentRecordsDelta` (full rollback on exception), remap `current_box_idx` by `active_box_uid` and `_selected_boxes` by `selected_uids`, sync `open_documents[open_k]`, refresh Dual View + `_sync_edit_menu_states()`.
     - Else if collected `BoxEditDelta`s > 0: commit inside ONE `undo_journal.batch("Auto Word Wrap")` (100% identical to existing `test_v15_s06` behavior!).
   - Return `{"wrapped", "skipped_locked", "still_over_3", "total_targets", "inserted_boxes", "skipped_tolerance", "skipped_multiseg_split"}`.

---

#### [MODIFY] [ui/dialogs/common.py](file:///D:/Misora-Editor/ui/dialogs/common.py)

- Preserve `AutoWordWrapDialog` export identity (`test_mod_03`) and zero module-scope `import misora`.
- Add `Smart Options` `LabelFrame` below `Line Break Handling` with two opt-in checkboxes (session-remembered on `self.app`, defaulting to `False` on fresh launch):
  1. `self.var_tier2_tolerance` (`BooleanVar(master=self, value=bool(getattr(parent, "_ww_allow_tier2_tolerance", False)))`):
     - Label: `"Allow Tier-2 tolerance (55–59d, ≤3 lines)"`
     - Hint: `"Leave lines up to 59d (≤3L) unwrapped; wrap ≥60d or ≥4L strictly to 54d."`
  2. `self.var_auto_insert_boxes` (`BooleanVar(master=self, value=...)`):
     - Label: `"Auto-insert continuation box when >3 lines"`
     - Hint: `"Spill >3 lines into new continuation box(es) (single-seg boxes; 1-step Undo)."`
     - Automatically forced `False` and disabled with muted hint `"(Unavailable for LipSyncOthers bundles)"` when `not getattr(doc, "supports_structural_edits", True)`.
- Replace fixed `"460x290"` height with DPI-safe computed height (`self.update_idletasks(); h = max(395, self.winfo_reqheight() + 8); self.geometry(f"490x{h}")`) so zero controls clip at 125%/150% DPI.
- In `_on_apply()`: save session preference on `self.app` and pass `allow_tier2_tolerance=...`, `auto_insert_boxes=...` to `self.app.apply_auto_word_wrap(...)`.

---

#### [MODIFY] [ui/mixins/panels.py](file:///D:/Misora-Editor/ui/mixins/panels.py) & Track 2B Governance Docs

- `ui/mixins/panels.py:514`: Keep `"Advisory dialogue box ruler marker:"` prefix (`test_pa01_layout_contract.py:237` lock) and append concise empirical tier guide:
  `"Tiers: T1 ≤54d | T2 55–59d | T3 60–66d (or 4L) | T4 67–74d | T5 ≥75d (or 5L+)."`
- [docs/project/DECISIONS.md](file:///D:/Misora-Editor/docs/project/DECISIONS.md): Amend `DEC-08` to record the 2026-12-25 empirical multi-tier auto-resize measurements (`54 / 59 / 66 / 74 / 75+`, `4L -> Tier 3 / 66d`, `5L+ -> Tier 5 / 75+d`) and active-font calibration.
- [docs/specs/TECHNICAL_SPEC.md](file:///D:/Misora-Editor/docs/specs/TECHNICAL_SPEC.md): Document `core/ruler_tiers.py`, multi-tier ruler/pill/highlight contracts, and Smart Auto Word Wrap (`55..59` tolerance + Auto Insert Box + NGUI tag balancing).

---

## Exact Test-Gate & Contract Pin Inventory

### Intentional Pin Updates to Existing Tests

| Track | Test File & Lines | Current Assertion | Updated Assertion |
|---|---|---|---|
| **2A** | `tests/test_pa01_layout_contract.py:64` | `label="Insert Continuation Box (Experimental)..."` | `label="Insert Continuation Box"` + assert `label="Delete Inserted Box"` & `command=self.on_delete_artificial_box` |
| **2A** | `tests/test_pa01_layout_contract.py:234` | `Insert Continuation Box (Experimental) — ` | `Insert Continuation Box — ` |
| **2A** | `tests/test_pa01_layout_helpers.py:156` | `"Insert Continuation Box (Experimental) — Add a blank..."` | `"Insert Continuation Box — Add a blank..."` |
| **2A** | `tests/test_pa04_headless_contract.py:406-430` | Mocks `ask_continuation_box_confirmation` cancel & mid-modal drift | Verify direct hazard-free and hazard-adjacent insertion without invoking modal (non-blocking hazard toast/log) while keeping active-undo-batch fail-closed & pre-insert flush checks |
| **2A** | `tests/test_pa04_headless_contract.py:500` | `self.assertIn("PA-04 (\`EXPERIMENTAL\`) — Live Game Client", qa)` | Assert graduated live-client sign-off marker in `MANUAL_QA.md` (and `test_07` keeps `ContinuationWarningDialog` WCAG >= 4.5 & 43-suite locks intact!) |
| **2A** | `tests/test_pa04_live_tk.py:124,224-269,299,369` | Drives `ContinuationWarningDialog` via `on_insert_continuation_box()` | Keep standalone `ContinuationWarningDialog` WCAG/Escape/weakref test intact; update `on_insert_continuation_box()` live tests to verify direct modal-free insert (including hazard-adjacent non-blocking toast) |
| **2B** | `tests/test_v15_s02_fonts_ruler_metrics.py:175-189` | Asserts `">54d"` canvas text + `54d` vs `>54d` non-overlap | Assert `"54d"`, `"59"`, `"66"`, `"74"`, `"75+"` labels + pairwise non-overlap across all rendered ruler text items |
| **2B** | `tests/test_v15_s02_fonts_ruler_metrics.py:225-231` | Asserts `"W" * 60` and 4-line text have fg in `("#c9184a", "#ff5c7c")` | Assert Tier 2..5 WCAG fg palette (`palette[tier]["fg"]`), `/66d · 4/3L · T3` for 4-line text, and red Tier 5 fg for `>=75d` / 5L |
| **2B** | `tests/test_v15_s09_core_fixes_54d.py:456-464` | `self.assertIn(">54d", ruler_texts)` | Assert `"54d"`, `"59"`, `"66"`, `"74"`, `"75+"` in `ruler_texts` and `"50d"` not in `ruler_texts` |
| **2B** | `tests/test_t04_overflow_line4_numerator.py:84-130` | Expects `">54/54d · 1/3L"` / `"55/54d · 1/3L"` in `#c9184a`/`#ff5c7c` and 4L in `#c9184a`/`#ff5c7c` | Keep all `line_overflow` tag-range assertions intact; update pill assertions to `">54/59d · 1/3L · T2"` / `"55/59d · 1/3L · T2"` (Tier 2 amber fg), `4/3L` -> `/66d · 4/3L · T3` (Tier 3 orange fg), `5/3L` -> `/75+d · 5/3L · T5` (Tier 5 red fg), AND keep legacy 6-key mock dict test proving graceful fallback |

### New Test Coverage Added Inside Existing Suites (Zero 44th CI Suite)

- **Track 2A Headless (in `tests/test_pa04_headless_contract.py` & `tests/test_pa01_layout_helpers.py` — both in Hosted CI 43 suites):**
  - `is_artificial_box` positive/negative/edge checks (Box 0, empty, original unvoiced `print`/`tag`, edited speaker/kind on artificial box).
  - `delete_artificial_box` rejects original boxes (fail-closed `ValueError`), rejects Box 0, rejects out-of-range.
  - **Byte-exact `Insert -> Delete` round-trip** across all 6 topologies: standard spoken, narration `tag#35`, voiced multi-segment neighbor, same-speaker neighbor, pre-choice `#91`, and last box before `end#125` (both with and without existing `touch#10`).
  - **Nested insertion/deletion orderings:** `Insert C1 -> Insert C2 -> Delete C1 -> Delete C2` AND `Delete C2 -> Delete C1` (including before `end#125`) — byte-exact to original binary, zero adjacent box merging, zero unrelated `touch#10` UID mutation.
  - `DocumentRecordsDelta` Undo/Redo preserves `_pa04_continuation` and `_pa04_owner_uid` across `Insert -> Delete -> Undo -> Redo`.
  - Cross-session SHA-256 registry: save -> reopen -> re-tag -> delete (byte-exact, including blank `DEF-01` `" "` box in `.unity3d`), tampered/externally-modified file fails closed (`0` re-tagged), LRU cap & corrupt JSON resilience.
  - `delete_artificial_action_state` & `sync_box_actions` idempotency, lock gating, and Row 2 show/hide state.
- **Track 2A Live Tk (in `tests/test_pa04_live_tk.py`):**
  - Direct modal-free insert (safe + hazard-adjacent non-blocking toast), `[Inserted]` badge in Dialogue Row 2 & All Script card `lbl_segs`, Row 2 `Delete Box` button + `Edit -> Delete Inserted Box` + `<Control-Alt-BackSpace>`, locked artificial box refusal, original box refusal, full save -> close -> reopen -> delete -> Undo/Redo -> weakref teardown, plus `DEC-19` zero JP key after reopen.
- **Track 2B Headless (in `tests/test_pa01_layout_helpers.py` — in Hosted CI 43 suites):**
  - `compute_dialogue_tier` exhaustive matrix: `54d/1L -> T1`, `55d/1L -> T2`, `59d/3L -> T2`, `60d/1L -> T3`, `10d/4L -> T3 (66d)`, `66d/4L -> T3`, `67d/4L -> T4 (74d)`, `74d/4L -> T4`, `75d/1L -> T5`, `10d/5L -> T5 (75+d)`.
  - WCAG `>= 4.5:1` contrast verification for `get_tier_palette(True)` and `get_tier_palette(False)` against Light & Dark `THEME_PRESETS`.
  - `wrap_text(..., tolerance_max_width_px=w_59)`: `55..59d` (`<=3L`) untouched (`skipped_tolerance=True`); `60d` wraps strictly to `54d`; 4-line short box wraps/triggers; `reflow_existing_breaks=True` vs `False` unified behavior.
  - `split_wrapped_lines_into_boxes`: 4..10 line splits, NGUI tag balancing (`[b]`, `[FF0000]`, `[FF0000-00FF00]`, `<size=20>`, nested `[b][FF0000]...[-][/b]`, `[/]` reset, `[rub:...]...[/rub]`, `{playername}`, unmatched/malformed tags), lossless visible-character parity.
  - Rule 22 check: `import core` loads neither `tkinter` nor `UnityPy`.
- **Track 2B Live Tk (in `tests/test_v15_s06_tools_word_wrap.py`, `tests/test_v15_s02_fonts_ruler_metrics.py`, `tests/test_v15_s09_core_fixes_54d.py`, `tests/test_t04_overflow_line4_numerator.py`):**
  - Multi-tier ruler labels non-overlapping at sizes `10`, `11`, `14`, `18`; dynamic active-tier redraw on 4L/5L; `line_overflow_tier2` vs `line_overflow` tag layering; Box 0 / Preview / All Script / Quick Edit immunity.
  - `AutoWordWrapDialog` new checkboxes default `False`, disabled Auto-Insert on `LipSyncOthersDocument`, DPI-safe geometry.
  - `apply_auto_word_wrap(..., allow_tier2_tolerance=True, auto_insert_boxes=True)`: spares `55..59d`, splits `>3L` (both wrapped long lines AND pre-existing 4-line `<=54d` boxes!) into artificial continuation boxes (`is_artificial_box == True`, zero JP keys, NGUI tags balanced), skips locked boxes, keeps multi-segment boxes unsplit (`skipped_multiseg_split`), reverts ENTIRE wrap + insertions in **ONE `Ctrl+Z`**, redoes cleanly in **ONE `Ctrl+Y`**, and preserves selection/locks/Dual View.

---

## Verification Plan

### Automated Verification Commands (Per PR — Track 2A then Track 2B)

1. **BOM-safe compile + zero-`.pyc` hygiene + Rule 22 check:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -c "import sys, core; assert 'tkinter' not in sys.modules and 'UnityPy' not in sys.modules; print('RULE 22 OK')"
   ```
2. **Symbol index regeneration & strict parity check (`N-4`):**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
   py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
   ```
3. **Full 43-Suite Hosted Headless CI Regression Run (matching `.github/workflows/ci-headless.yml` Step D verbatim):**
   Run all 43 registered `tests.test_*` suites under `py -3.12 -B -W error::SyntaxWarning -m unittest`.
4. **Targeted Live Windows Tk Suites:**
   - Track 2A:
     ```powershell
     py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_pa04_live_tk tests.test_stab_w2_03_t08b1_narrow_reachability tests.test_v15_track1_core_bugfixes
     ```
   - Track 2B:
     ```powershell
     py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_v15_s02_fonts_ruler_metrics tests.test_v15_s09_core_fixes_54d tests.test_t04_overflow_line4_numerator tests.test_v15_s06_tools_word_wrap tests.test_p3_s17_pixel_rulers tests.test_stab_w2_03_t08b1_narrow_reachability tests.test_v15_track1_core_bugfixes
     ```

### Manual Verification (Project Lead / Live Windows 11 Visual QA)

- **Track 2A Manual QA:**
  1. Click Row 3 `+ Insert` and `Edit -> Insert Continuation Box` -> confirm immediate insertion with **no warning modal** (and concise non-blocking toast suffix when adjacent to `choice`/`end`).
  2. Verify `[Inserted]` badge + `Delete Box` button appear on Row 2 ONLY for inserted boxes (and `[Inserted]` appears on All Script cards); verify original boxes show neither and `Edit -> Delete Inserted Box` stays disabled.
  3. Lock an inserted box (`Ctrl+L`) -> verify `Delete Inserted Box` disables with unlock hint; unlock -> delete via `Ctrl+Alt+Backspace` -> verify 1-step `Ctrl+Z` restores it cleanly.
  4. Save patched `.unity3d`, close Misora, reopen `.unity3d` -> verify inserted box is still recognized as `[Inserted]` and deletable, while original boxes stay protected.
- **Track 2B Manual QA (Light & Dark Themes, 100% & 125% OS DPI, 768px & 1280px widths):**
  1. Type `1234567890` repeating in Dialogue View -> verify `54d / 59 / 66 / 74 / 75+` ruler markers align 1:1 with character positions, zero label overlap, amber highlight on `55..59d`, red highlight on `>=60d`.
  2. Press Enter to reach 4 lines -> verify pill shifts to `.../66d · 4/3L · T3` (orange) and ruler highlights `66` active capacity; press Enter to 5 lines -> pill shifts to `.../75+d · 5/3L · T5` (red) and ruler highlights `75+`.
  3. Open `Tools -> Auto Word Wrap...` -> confirm zero clipped checkboxes at 125% DPI; test `Allow Tier-2 tolerance (55–59d)` sparing a 57d line while wrapping a 61d line to 54d; test `Auto-insert continuation box (>3L)` on a long `[FF0000]...[-]` colored speech -> confirm NGUI color closes on Box 1 and reopens on Box 2, Box 2 shows `[Inserted]`, and one `Ctrl+Z` reverts both wrap and insertion cleanly.
