# Misora-Editor: Movie Subtitle Bundle Support & Dedicated Subtitle Editor Workspace Plan

- **Date:** 2026-12-23
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` `main@5ba37cd74ba579b66f415dd0230f4d36be6ed577` (internal `1.4.15.38`)
- **Primary Asset Target:** `storydata_movie_<9-digit>.unity3d` (`Elements.SubtitleData` `MonoBehaviour`)
- **Canonical Research Provenance:** `docs/research/CDN_LIPSYNC_AND_MOVIE_SUBTITLE_LEDGER.md` + fresh read-only empirical verification on all `477` local CDN movie bundles (`D:\CDN\a\storydata\assetbundle\storydata_movie_*.unity3d`, Python 3.12 `-B -W error::SyntaxWarning`, `UnityPy 1.25.0`)
- **Alignment with Project Sequencing:** Follows `ImaterialC/A` `Misora/Comms/2026-12-23_Glossary_v4_Audit_Feedback_And_Priority_Order.md` (`22e354f`) — Priority 1 core `MonoBehaviour` TypeTree I/O first, cleanly reusable by both Track A (Desktop Subtitle Editor UI) and Track B (future Glossary v4 / Story CLI v2 automation, plus sibling `Elements.LipSyncOthersData`).

---

## 1. Goal Description & Empirical Baseline

Standard 7-digit ADV story bundles (`storydata_<7-digit>.unity3d`) store proprietary binary command streams inside a `TextAsset` and are modeled by `core/story_ast.py` (`StoryDocument`) and edited through ADV dialogue boxes (`Actor:`, Box 0 metadata, `54d · 3L` ruler, NGUI formatting, multi-segment `wait` records, and `Raw Commands`).

Movie subtitle bundles (`storydata_movie_<9-digit>.unity3d`) are fundamentally different: they contain **zero `TextAsset` objects** and store timed subtitle cues inside a Unity `MonoBehaviour` (`Elements.SubtitleData`). Today, opening a movie subtitle bundle in Misora fails with `"No TextAsset found inside bundle"`.

This plan designs:
1. **A zero-Tk, CLI-reusable `MonoBehaviour` & Subtitle Core Layer** (`core/monobehaviour_io.py`, `core/subtitle_doc.py`, `core/subtitle_io.py`, `core/subtitle_codec.py`) providing fail-closed TypeTree parsing, lossless IEEE-754 `float32` timing preservation, verified atomic `save_typetree()` repacking, `.srt` / Kyouka Schema v1 `.subtitle.json` / AI-script codecs, and a direct slot bridge for future Glossary v4 automation.
2. **A purpose-built Movie Subtitle Editor Workspace UI** (`ui/subtitle_editor.py`) inside Misora's single `tk.Tk()` host that cleanly switches workspace modes in `right_frame` when opening or tabbing between ADV Story, Movie Subtitle, and Plain Text documents — without disrupting `MisoraApp`'s 9-mixin MRO or any `MOD-01..MOD-13` structural regression gates.

### 1.1 Fresh Empirical Verification Results (Resolving Ledger Gaps #1 & #2)

A read-only audit of all **477** movie bundles in `D:\CDN\a\storydata\assetbundle\` (`UnityPy 1.25.0`, `FALLBACK_UNITY_VERSION = "6000.0.58f2"`) empirically resolved the open metadata/TypeTree gaps from `CDN_LIPSYNC_AND_MOVIE_SUBTITLE_LEDGER.md`:

| Empirical Check | Observed Result across All 477 CDN Movie Bundles | Design Consequence |
|---|---|---|
| **Load & bundle format** | `477 / 477` loaded cleanly (`0` errors); UnityFS v`8`, engine header `"0.0.0"`, `TargetPlatform = 19` (`StandaloneWindows64`). Sampled `50/50` 7-digit ADV bundles also load cleanly under `"6000.0.58f2"`. | Upgrade `core/bundle_io.py:get_unitypy()` fallback to `"6000.0.58f2"` after full ADV test verification. |
| **Object inventory** | Strictly **3 objects** per bundle: `1 AssetBundle`, `1 MonoScript`, `1 MonoBehaviour` (`477` each, `0` `TextAsset`). | Fail closed if a movie bundle has `!= 1` matching `Elements.SubtitleData` `MonoBehaviour`. |
| **`m_Script` completeness (Gap #1)** | `477 / 477` resolve to `("Elements", "SubtitleData", "Assembly-CSharp")`. Zero other text-bearing classes exist. | Enforce strict `namespace == "Elements"` and `class_name == "SubtitleData"` gate before read/write. |
| **TypeTree signature** | **1 single embedded signature** across all `477 / 477` bundles (no stripped TypeTrees, no external TypeTree generator required). | Require embedded non-generic TypeTree on write; reject stripped 4-field headers fail-closed. |
| **Top-level & row schema** | Top-level: `{m_GameObject, m_Enabled (always 1), m_Script, m_Name, recordList}`. Row: `{startTime: float32, endTime: float32, text: string}`. Extra keys: `{}` (`0`). | Preserve all header fields and any future extra fields verbatim on repack. |
| **`m_Name` & container** | `m_Name` is always `movie_<9-digit>` (strips `storydata_` prefix); container prefix is uniformly `assets/_elementsresources/resources/storydata/subtitle`. | Identify target object by `(assets_file.name, path_id)` and verify `m_Name` + `m_Script` on reopen. |
| **Row counts (Gap #2)** | `9,445` total rows (`8,808` JP, `637` non-JP, `0` empty). Per-bundle: `min = 1`, `median = 17`, `p95 = 45`, `max = 69` (`storydata_movie_513700401.unity3d`). | `ttk.Treeview` handles 1–69 rows instantaneously with native selection, scroll, and keyboard navigation. |
| **Official timing anomalies** | `0` negative timestamps, `0` zero-durations, **`2` negative durations** (`min = -3.100s`), **`1` out-of-order cue**, **`8` overlaps** (`> 0.1 ms`, e.g., `storydata_movie_200701101.unity3d` cue 7 `15.4s–45.8s` overlapping cue 8 `17.3s–21.4s`). Max `endTime = 287.800s`. | **NEVER reject** bundles with timing anomalies on load! Load losslessly and display non-blocking `⚠` timing warning badges. |
| **Text / markup edge cases** | `0` NGUI tags, `0` `{0}`/`{playername}` placeholders, `0` `\n`/`\r`/`\\n` newlines, `0` ruby tags (`1` guillemet `──《アストラル》！`), max length `31` chars (`p95 = 23`). **`26` rows have leading ASCII space or trailing fullwidth space `\u3000`**. | **NEVER auto-`.strip()`** cue text on load or save; flag newlines with an advisory warning until live-client QA confirms `\n` support. |
| **Repeats & non-JP rows** | `208` repeated rows (`38` consecutive) across `129` bundles; `637` non-JP rows across `266` bundles (mostly `……`, `！？`, `♪`, plus English phrases `"Let's Go!"`, `"……Fallen Angel Intelligence"`). | Key rows by positional index + monotonic `uid` (never by text); expose `Non-JP` / `Repeats` filter chips and an explicit sibling-copy helper. |
| **In-memory `save_typetree()` round-trip** | Tested on `7` diverse CDN bundles (`min=1`, `max=69`, `900672401`, etc.): **7/7 exact byte-for-byte `MonoBehaviour` raw match on no-op round-trip** (`noop_raw=True`), **7/7 exact mutated UTF-8 text + float32 timing match + 100% SHA-256 non-target object preservation**, **7/7 structural row append reopen pass**. | Confirms UnityPy 1.25.0 binary/TypeTree write safety; **live *Princess Connect! Re:Dive* client QA under `PrincessRedirector 2.0.0` remains required before production sign-off**. |

---

## 2. User Review Required & Open Questions

> [!IMPORTANT]
> **Live-Client Rendering Contract (`PrincessRedirector 2.0.0`) Remains `UNVERIFIED`:**
> In-memory UnityPy `save_typetree()` round-trip parity is verified byte-for-byte, but live *Princess Connect! Re:Dive* playback of a repacked `storydata_movie_<9-digit>.unity3d` (line wrapping/overflow width, `\n` handling, font glyph coverage, and modified `startTime`/`endTime` behavior) cannot be proven offline. **Recommendation:** Gate Slice 2 with a first-session non-blocking `Experimental (pending live-client QA)` notice on bundle save (mirroring `PA-04`), to be cleared once one repacked movie bundle is verified in-game.

> [!WARNING]
> **Open Design Decisions for Project Owner Approval (Q1–Q5):**
>
> 1. **Q1 — Multiline (`\n`) Policy in Cue Text:** All `9,445` official CDN rows are single-line (`0` newlines).
>    - *Recommended:* Make `Enter` in the Cue Editor **commit & advance to the next cue** (fast subtitling workflow), while allowing `Shift+Enter` to insert `\n` accompanied by a non-blocking Amber `⚠ Multiline unverified in-game` badge until live-client QA confirms whether the movie subtitle widget renders `\n` or auto-wraps.
>    - *Alternative:* Hard-block `\n` in the editor until live-client QA passes.
> 2. **Q2 — `FALLBACK_UNITY_VERSION` Upgrade Scope:**
>    - *Recommended:* Upgrade `core/bundle_io.py:get_unitypy()` globally from `"2021.3.20f1"` to `"6000.0.58f2"` (verified across `477/477` movie bundles + `50/50` sampled ADV bundles), guarded by running the full existing ADV/bundle/story-batch regression suite in Slice 1.
>    - *Alternative:* Keep `"2021.3.20f1"` in `bundle_io.py` and temporarily switch under lock only for `MonoBehaviour` bundles (disliked: global mutable config switching risks subtle races if ADV and Movie bundles load concurrently in search/background threads).
> 3. **Q3 — Timing Edit Lock Default:**
>    - *Recommended:* Default **`Timing Lock = ON`** (start/end/insert/delete read-only; text editing always unlocked) with a prominent one-click `🔓 Unlock Timings` toggle in the Subtitle Toolbar. Prevents accidental timestamp drift during pure translation work while allowing full retiming/add/delete when needed.
> 4. **Q4 — XUAT Auto-Sync (`var_sync_xuat`) on Movie Subtitle Save:**
>    - *Recommended:* **Explicitly skip `XUnitySyncManager` XUAT sync** for `movie_subtitle` bundles (showing a quiet status suffix if `var_sync_xuat` is enabled). Movie subtitles are deployed as patched `.unity3d` AssetBundles, and pushing short punctuation/vocalizations (`"……"`, `"！？"`, `"♪"`) into global XUnity text files would pollute non-movie UI/dialogue translations.
> 5. **Q5 — Export/Import Scope in Slice 2:**
>    - *Recommended:* Ship **`.srt` (SubRip)** and **`.subtitle.json` (Kyouka Schema v1)** Export + Import right in Slice 2 (so translators can preview English subtitles directly over decoded `.usm`/`.mp4` video in VLC/MPV/Aegisub immediately), and defer Batch MTL + Timing-Shift tools to Slice 3.

---

## 3. Architectural Design, Critiques & Alternative Approaches

### 3.1 Mode Switching: Swapping Inside `right_frame` vs. Alternatives

| Approach | Assessment | Verdict |
|---|---|---|
| **A. Reuse ADV `txt_dialogue` / `All Script` cards for subtitles** | **Strongly criticized / rejected.** ADV widgets carry `Actor:`, Box 0 metadata, `54d · 3L` ruler, NGUI ribbon, `Preview`, `Voice Cue`, `Raw Commands`, and `Quick Edit` segments — none of which apply to `Elements.SubtitleData`. Hiding/disabling 70% of controls creates a cluttered, fragile UX and hides surrounding cue timings. | **Reject** |
| **B. Open a separate `Toplevel` window for Movie Subtitles** | Splits `Opened Files`, `Search Results`, `Undo/Redo`, `Find/Replace`, `MTL Drawer`, and `Save/Exit` dirty prompts across two windows; breaks the single-workspace mental model when browsing a folder containing both `storydata_1001005.unity3d` and `storydata_movie_900672401.unity3d`. | **Reject** |
| **C. Dedicated Workspace Slot inside `right_frame` (`v_paned` ↔ `subtitle_workspace`)** | Swaps ONLY the center editor slot between `self.v_paned` (existing ADV/Text workspace, 100% unchanged) and `self.subtitle_workspace` (standalone `SubtitleWorkspaceController` in `ui/subtitle_editor.py`). Keeps Left Dock (`Search Results | Opened Files`), Top `search_frame`, Right Side Drawer (`MTL | AI Prompt | NGUI Glossary`), Snap Rails, Menus, and Status Bar unified! | **Recommended** |

```mermaid
flowchart TD
    Root["MisoraApp (single tk.Tk root, 9-mixin MRO unchanged)"]
    Root --> SearchBar["search_frame (shared Find / Replace bar)"]
    Root --> HPaned["h_paned (HORIZONTAL)"]
    Root --> StatusBar["status_bar (shared)"]

    HPaned --> LeftDock["left_frame (shared: Search Results | Opened Files w/ [SUB] badge)"]
    HPaned --> RightFrame["right_frame"]

    RightFrame --> LeftRail["left_rail (shared)"]
    RightFrame --> CenterSlot{"Active Document Mode Switch"}
    RightFrame --> SideDrawer["side_drawer (shared: MTL | AI Prompt | NGUI Glossary)"]
    RightFrame --> RightRail["right_rail (shared)"]

    CenterSlot -->|"adv_story / plain_text / empty"| VPaned["self.v_paned (existing ADV Dialogue / All Script + Bottom Dock — UNCHANGED)"]
    CenterSlot -->|"movie_subtitle"| SubWS["SubtitleWorkspaceController (ui/subtitle_editor.py)"]

    SubWS --> SubToolbar["Subtitle Toolbar (Identity · Filter Chips · Source Col · Timing Lock · Export/Import)"]
    SubWS --> SubPaned["subtitle_v_paned (VERTICAL)"]
    SubPaned --> CueTable["Cue Table (themed ttk.Treeview: # | Flags | Start | End | Dur | CPS | Original JP | Subtitle Text)"]
    SubPaned --> CueInspector["Focused Cue Inspector (Source w/ MeCab Ruby · Editable Cue Text · Inline Timing Bar · Repeat Sibling Bar)"]
```

### 3.2 Why `ttk.Treeview` + Bottom Focused Inspector (Aegisub Pattern) vs. Inline Cell Editing

- **Critique of pure inline table-cell editing in Tk:** `ttk.Treeview` has no native editable cell widget; floating `tk.Entry` overlays over Treeview cells suffer from scroll-desync, DPI clipping at 125%, IME composition glitches for Japanese/CJK input, and poor Undo/Copy/Paste ergonomics.
- **Critique of custom Canvas/pooled-widget grid (like `All Script`):** Worth the complexity for 1,000+ multiline ADV dialogue boxes, but overkill for movie subtitles whose corpus maximum is **69 rows** (`median 17`).
- **Recommended hybrid (Aegisub / Subtitle Edit pattern):**
  - **Top (~65%):** Themed `ttk.Treeview` displaying the full timed cue timeline at a glance (`#`, `Flags`, `Start`, `End`, `Dur`, `CPS`, toggleable `Original (JP)`, `Subtitle Text`), with instant live row updates as the user edits below.
  - **Bottom (~35%):** Dedicated **Focused Cue Inspector** containing:
    1. Read-only **Original (JP)** view — supporting copy and render-only **MeCab Furigana** (`ui/ruby_view.py:RubyCanvasView` via `core/mecab/` when enabled, zero extra coupling!).
    2. Editable **Subtitle Text** (`tk.Text`, 2–3 lines high, stamped in `self._widget_owners["subtitle"]`, IME-safe, full `Ctrl+Z/Y/C/V/X/A`, `Enter` = commit & jump to next cue, `Shift+Enter` = newline with warning).
    3. Compact **Timing & Diagnostics Row** (`Start`, `End`, `[-0.1s][+0.1s]` nudges, computed `Duration`, `Prev/Next Gap` or `⚠ Overlap` warning, `Chars` & `CPS` pill) — disabled by default under `Timing Lock`.
    4. Conditional **Repeat Sibling Bar** (visible only when identical source lines exist in the bundle): `⇄ Identical source appears 3× (#4, #9, #12) — [Select Siblings] [Copy Translation to Unlocked Siblings]`.

### 3.3 Why Factor a Shared `core/monobehaviour_io.py` Now?

Per `ImaterialC/A` `22e354f`, `Elements.LipSyncOthersData` (`lipsyncothers_*`) will be the very next `MonoBehaviour` bundle family. Extracting ~180 lines of generic, zero-Tk `MonoBehaviour` safety primitives into `core/monobehaviour_io.py` right now means:
- `core/subtitle_io.py` stays concise (~200 lines) and strictly focused on `Elements.SubtitleData`.
- Future `core/lipsync_io.py` reuses the exact same embedded-TypeTree guard, `m_Script` metadata resolver, single-FD `FileFingerprint` loader, and atomic `save_typetree()` + reopen + non-target SHA-256 verification pipeline — **zero duplicated binary-repack code**.

### 3.4 Criticisms & Guardrails on Common Subtle Traps

1. **Trap 1 — IEEE-754 `float32` Drift on Text-Only Saves:**
   - Unity stores `startTime`/`endTime` as 32-bit `float` (`12.05` reads in Python as `12.050000190734863`). Formatting to `"12.05"` and parsing it back on every cue click would silently rewrite untouched timings and mark unmodified rows dirty!
   - **Guardrail:** Store exact canonical `float32` (`_canon_f32(v)`) on every `SubtitleRow`. Never re-parse timing widgets unless the user explicitly modifies the timing entry (tracked via dirty entry flag + `Timing Lock`). Compare timings using exact 4-byte `struct.pack("<f", v)` equality!
2. **Trap 2 — Mixed Folders (`storydata_<7-digit>` + `storydata_movie_<9-digit>`):**
   - On disk (`D:\CDN\a\storydata\assetbundle\`), ADV bundles and movie subtitle bundles live in the **same directory**.
   - **Guardrail:** Both `open_file()` and `ProjectSearchEngine.search_file()` must dispatch cleanly by inspecting the loaded `UnityPy` objects (`TextAsset` vs `Elements.SubtitleData` `MonoBehaviour`) in a single disk read — never guessing strictly by filename regex (so renamed/copied movie bundles still open safely!).
3. **Trap 3 — Stale Widget Flush & MOD Structural Gates:**
   - `MisoraApp._widget_owners` prevents cross-document flush corruption during fast tab switches. Adding `"subtitle"` to `_widget_owners` ensures the Cue Editor obeys the exact same safety contract as `"dialogue"` and `"box0"`.
   - `tests/test_mod_06_ui_mixins_chrome_extract.py` asserts exact `16` callables and `16` `tk.*Var`s on `ChromeMixin`; `test_mod_07` asserts exact `13` callables on `PanelsMixin`; `test_mod_12` asserts exact `26` callables / `1` `StringVar` on `MtlDrawerMixin`.
   - **Guardrail:** Keep ALL new subtitle UI logic inside standalone `ui/subtitle_editor.py` (`SubtitleWorkspaceController`, zero module-scope `import misora`), adding **zero** new methods/vars to `ChromeMixin`, `PanelsMixin`, or `MtlDrawerMixin`!

---

## 4. Proposed Changes (By Component & Phased Delivery Slices)

### Layering Overview

```mermaid
flowchart LR
    subgraph Core["Core Layer (Zero-Tk · CLI-Reusable)"]
        BIO["core/bundle_io.py<br/>(6000.0.58f2 fallback + shared atomic/fingerprint primitives)"]
        MBIO["core/monobehaviour_io.py [NEW]<br/>(embedded TypeTree check, m_Script resolver, generic save_typetree verify)"]
        SDOC["core/subtitle_doc.py [NEW]<br/>(SubtitleRow, SubtitleDocument, SubtitleLoadSnapshot, diagnostics, CLI slots)"]
        SIO["core/subtitle_io.py [NEW]<br/>(inspect_bundle_kind, open_bundle_subtitle, save_bundle_subtitle)"]
        SCODEC["core/subtitle_codec.py [NEW]<br/>(.srt, Kyouka .subtitle.json, numbered AI script)"]
        UNDO["core/undo_journal.py<br/>(+SubtitleEditDelta, +SubtitleRowsDelta)"]
        SEARCH["core/search_engine.py<br/>(+subtitle bundle search)"]
    end

    subgraph DesktopUI["Desktop UI Layer (Tk · Zero module-scope misora import)"]
        SUBUI["ui/subtitle_editor.py [NEW]<br/>(SubtitleWorkspaceController, Cue Table, Focused Inspector, Filters, Codecs UI)"]
        HOST["misora.py<br/>(mode switch in right_frame, open/save/undo/close/menu dispatch)"]
        SRMIX["ui/mixins/search_replace.py<br/>(jump/highlight/replace on subtitle docs)"]
    end

    subgraph FutureCLI["Future Track B (Glossary v4 / Story CLI v2)"]
        CLI["story_workflow / glossary_v4<br/>(reuses core/subtitle_io + subtitle_doc directly)"]
    end

    SIO --> MBIO --> BIO
    SIO --> SDOC
    SCODEC --> SDOC
    SEARCH --> SIO
    SUBUI --> SDOC
    SUBUI --> SCODEC
    HOST --> SIO
    HOST --> SUBUI
    HOST --> UNDO
    CLI -.-> SIO
    CLI -.-> SDOC
```

---

### Slice 1 (`SUB-01`): Core `MonoBehaviour` Primitives, Subtitle Model, Safe TypeTree I/O, Codecs & Search

> **Scope:** Pure Python + lazy UnityPy only (zero Tk, zero GUI edits). 100% headless-testable and immediately consumable by future Glossary v4 CLI automation.

---

#### [MODIFY] `core/bundle_io.py`
- Update `get_unitypy()` fallback from `"2021.3.20f1"` to `"6000.0.58f2"` (matching Priconne JP Unity 6 UnityFS v8 / `"0.0.0"` bundles; verified against `477/477` movie bundles and `50/50` sampled ADV bundles).
- Factor a reusable internal helper `_read_bundle_bytes_with_fingerprint(path: Path) -> Tuple[bytes, FileFingerprint]` (single-FD 2-attempt zero-TOCTOU read) and `_replace_file_atomic(tmp_path, out_path, source_fingerprint, backup_dir)` so both `save_bundle_story` and `core/monobehaviour_io.py` share one audited atomic-replace + re-entry lock (`_save_lock` / `_is_saving`) implementation without duplicating Windows sharing-violation retry logic.
- Preserve `load_bundle_story_with_fingerprint`, `load_bundle_story`, `save_bundle_story`, and all existing signatures/exceptions 100% verbatim.

---

#### [NEW] `core/monobehaviour_io.py`
Reusable fail-closed Unity `MonoBehaviour` TypeTree inspection & verified repacking helpers (zero Tk, zero `misora` imports, directly modeled on Kyouka's `unity_text.py` safety guards and hardened for write parity):
- `read_monobehaviour_header_safe(obj) -> Any`: uses `parse_monobehaviour_head()` when available, falling back to `obj.read(check_read=False)` without invoking generated trees.
- `read_monoscript_metadata(header_data) -> Tuple[str, str, str]`: returns `(class_name, namespace, assembly_name)` cleanly.
- `has_embedded_game_typetree(obj) -> bool`: verifies `obj.serialized_type.node` (or `.nodes`) exists and contains non-base fields beyond Unity's 4 generic `MonoBehaviour` header fields (`m_GameObject`, `m_Enabled`, `m_Script`, `m_Name`). Fails closed on stripped trees.
- `inspect_bundle_bytes(raw_bytes: bytes) -> Tuple[str, Any]`: loads bytes once via `get_unitypy().load(raw_bytes)` and classifies bundle as `"adv_story"` (has `TextAsset`), `"movie_subtitle"` (has `Elements.SubtitleData` `MonoBehaviour`), `"lipsync_others"` (future hook: `Elements.LipSyncOthersData`), or `"unknown"`.
- `save_monobehaviour_typetree_atomic(...)`: generic verified atomic `MonoBehaviour` repack pipeline:

```mermaid
sequenceDiagram
    participant Caller as Caller (GUI / CLI)
    participant MBIO as core/monobehaviour_io.py
    participant Disk as Disk (.unity3d / .tmp)
    participant UPy as UnityPy (6000.0.58f2)

    Caller->>MBIO: save_monobehaviour_typetree_atomic(env, mb_obj, updated_tree, verify_tree_fn, out_path, expected_sha256)
    MBIO->>MBIO: Acquire _save_lock + DEC-18 expected_sha256 preflight
    MBIO->>MBIO: Snapshot source_obj_count + target (sf_name, path_id, m_Name, m_Script) + SHA-256 of ALL non-target objects
    MBIO->>UPy: mb_obj.save_typetree(updated_tree)
    MBIO->>UPy: env.file.save(packer="original")
    MBIO->>Disk: Write same-dir <name>.<pid>_<id>.tmp
    MBIO->>UPy: Reopen .tmp in fresh UnityPy.load(tmp_bytes)
    MBIO->>MBIO: Verify target exists at (sf_name, path_id) & m_Script == expected
    MBIO->>MBIO: Call verify_tree_fn(reopened_tree) [exact text + float32 bit-pattern + header parity]
    MBIO->>MBIO: Verify object count == source_obj_count & ALL non-target SHA-256 hashes identical
    MBIO->>UPy: dispose_unity_env(env_check) in finally
    MBIO->>Disk: Optional backup + intra-save (mtime_ns, size) TOCTOU check + 5-retry os.replace(.tmp -> out_path)
    MBIO-->>Caller: Return written byte size
```

---

#### [NEW] `core/subtitle_doc.py`
Pure-Python, stdlib-only model for `Elements.SubtitleData` documents (zero Tk, zero UnityPy):

```python
MAX_SUBTITLE_RECORDS = 10_000
MAX_SUBTITLE_TEXT_LENGTH = 20_000

@dataclass
class SubtitleRow:
    uid: int                              # Process-local monotonic ID (never serialized)
    start_time: float                     # Canonical IEEE-754 float32
    end_time: float                       # Canonical IEEE-754 float32
    text: str                             # Exact UTF-8 text (never auto-stripped)
    extra_fields: Dict[str, Any] = field(default_factory=dict)

    @property
    def duration(self) -> float: ...
    @property
    def is_non_jp(self) -> bool: ...      # True if non-empty and no Hiragana/Katakana/CJK
    @property
    def char_count(self) -> int: ...
    @property
    def cps(self) -> Optional[float]: ... # chars/sec when duration > 0

@dataclass(frozen=True)
class SubtitleRowSnapshot:
    uid: int
    orig_index: int
    start_time: float
    end_time: float
    text: str

@dataclass(frozen=True)
class SubtitleLoadSnapshot:
    """Ephemeral in-memory load baseline (never serialized; mirrors core/raw_text_snapshot.py)."""
    asset_name: str
    rows: Tuple[SubtitleRowSnapshot, ...]
    by_uid: Mapping[int, SubtitleRowSnapshot]

class SubtitleDocument:
    asset_name: str                       # e.g. "movie_900672401"
    rows: List[SubtitleRow]
    raw_header: Dict[str, Any]            # Preserved m_GameObject, m_Enabled, m_Script, m_Name, extra top-level keys
    _source_fingerprint: Optional[FileFingerprint]

    # Mutations (model-first, pure Python):
    def set_row_text(self, index: int, new_text: str) -> None: ...
    def set_row_timing(self, index: int, start_time: float, end_time: float) -> None: ...
    def insert_row(self, index: int, start_time: float, end_time: float, text: str = "") -> SubtitleRow: ...
    def delete_row(self, index: int) -> SubtitleRow: ...
    def sort_by_start_time(self) -> None: ...
    def shift_timings(self, delta_seconds: float, indices: Optional[Iterable[int]] = None) -> None: ...

    # Pure diagnostics & identity helpers:
    def analyze_row_diagnostics(self) -> List[RowDiagnostics]: ...
    # Flags: NEGATIVE_DURATION, ZERO_DURATION, OVERLAP_PREV, OUT_OF_ORDER,
    #        HIGH_CPS (>25), LONG_TEXT (>48ch advisory), MULTILINE (\n present),
    #        REPEAT_CONSECUTIVE, REPEAT_NONCONSECUTIVE, NON_JP
    def repeat_sibling_indices(self, index: int, snapshot: Optional[SubtitleLoadSnapshot] = None) -> List[int]: ...
    def canonical_checkpoint_digest(self) -> str: ... # SHA-256 over exact float32 hex + UTF-8 text (dirty-state authority)

    # Serialization to TypeTree dict:
    def to_typetree_dict(self) -> Dict[str, Any]: ...
    @classmethod
    def from_typetree_dict(cls, tree: Mapping[str, Any]) -> "SubtitleDocument": ...

    # Glossary v4 / Story CLI v2 reusable slot bridge (fail-closed):
    def to_translation_slots(self) -> List[Dict[str, Any]]: ...
    def apply_translation_slots(
        self,
        translations: Mapping[int, str],
        *,
        locked_indices: AbstractSet[int] = frozenset(),
        require_complete: bool = False,
    ) -> List[int]: ...
```

---

#### [NEW] `core/subtitle_io.py`
Dedicated, CLI-reusable UnityPy bundle I/O adapter for `Elements.SubtitleData` (zero Tk):
- `@dataclass class LoadedSubtitleBundle`: `(doc: SubtitleDocument, env: Any, mb_obj: Any, asset_name: str, asset_path_id: int, serialized_file_name: str, fingerprint: FileFingerprint)` — mirrors `core/story_batch/extract.py:LoadedStoryBundle`.
- `load_bundle_subtitle_with_fingerprint(path) -> Tuple[SubtitleDocument, Any, Any, str, FileFingerprint]`
- `load_bundle_subtitle(path) -> Tuple[SubtitleDocument, Any, Any, str]`
- `open_bundle_subtitle(path) -> LoadedSubtitleBundle` & `@contextmanager def opened_subtitle(path)` (guarantees `dispose_unity_env(loaded.env)` in `finally` — identical ergonomics to `core/story_packet.py:opened()`).
- `load_bundle_auto(path) -> LoadedBundleDispatch` (reads disk **once** with single-FD fingerprint, detects `TextAsset` vs `Elements.SubtitleData`, returns typed dispatch so `open_file()` never reads a bundle twice!).
- `save_bundle_subtitle(env, mb_obj, doc: SubtitleDocument, out_path, backup_dir=None, expected_source_sha256=None) -> int`:
  - Validates bounds (`len(doc.rows) <= MAX_SUBTITLE_RECORDS`, `len(row.text) <= MAX_SUBTITLE_TEXT_LENGTH`, finite non-NaN floats) before writing.
  - Delegates to `save_monobehaviour_typetree_atomic(...)` with strict `verify_subtitle_tree` checking exact row count, exact UTF-8 `text`, exact 4-byte IEEE-754 `float32` bit-patterns for `startTime` and `endTime`, and exact `m_Name` / `m_Script` / `m_GameObject` / `m_Enabled` preservation.

---

#### [NEW] `core/subtitle_codec.py`
Pure-Python subtitle interchange codecs (zero Tk, zero UnityPy):
- **SubRip (`.srt`):**
  - `export_srt(doc: SubtitleDocument) -> Tuple[str, List[str]]` (returns UTF-8 SRT string + non-blocking warnings if any source cue had `endTime < startTime` and had to be clamped in the `.srt` view only).
  - `parse_srt(text: str) -> List[Tuple[float, float, str]]` (tolerant of UTF-8 BOM, CRLF/LF, `,` or `.` millisecond separator; strict on malformed timecodes).
- **Kyouka Schema v1 JSON (`.subtitle.json`):**
  - `export_subtitle_json(doc: SubtitleDocument, source_bundle: str = "") -> Dict[str, Any]` (emits exact Kyouka Schema v1 structure: `schema_version=1`, `source_type="Elements.SubtitleData"`, `name`, `source_bundle`, `status="complete"`, `record_count`, `records=[{index, startTime, endTime, text}]`).
  - `parse_subtitle_json(payload: Union[str, Mapping[str, Any]]) -> List[Tuple[float, float, str]]` (validates schema & bounds fail-closed).
- **Numbered Subtitle Script (for AI Prompt Copy/Paste):**
  - `serialize_subtitle_prompt_script(doc: SubtitleDocument, indices: Optional[Sequence[int]] = None) -> str`:
    ```text
    #1 [00:01.20 -> 00:03.50]
    元の字幕テキスト
    ```
  - `parse_subtitle_prompt_script(raw: str, expected_count: int) -> Dict[int, str]` (strips outer Markdown fences only; strictly rejects duplicate, missing, or out-of-range `#N` indices).
- **Timecode Formatter / Parser:**
  - `format_timecode(seconds: float, mode: str = "mmss_cc") -> str` (`00:12.05` or `12.050s`)
  - `parse_timecode(raw: str) -> float` (accepts `HH:MM:SS.mmm`, `MM:SS.mmm`, `MM:SS,mmm`, or decimal seconds `12.05`; rejects `NaN`, `Inf`, negative values).

---

#### [MODIFY] `core/undo_journal.py`
- Add two additive dataclasses (100% backward-compatible with existing deltas):
  - `SubtitleEditDelta(row_index, row_uid, old_text, new_text, old_start_time, new_start_time, old_end_time, new_end_time, file_path="", source="keyboard")`
  - `SubtitleRowsDelta(file_path, old_rows, new_rows, old_selected_idx=0, new_selected_idx=0, old_locked_uids=..., new_locked_uids=..., old_modified_uids=..., new_modified_uids=..., label="Edit Subtitle Rows")`
- Extend `MasterUndoJournal.record()` coalescing: merge consecutive `SubtitleEditDelta` ops for the same `(file_path, row_uid, source)` within `COALESCE_WINDOW_SECS = 2.0` (only when `revision != saved_revision` and `not redo_stack`, identical to `BoxEditDelta`).
- Extend `_auto_label()` for `SubtitleEditDelta` (`f"Edit cue #{delta.row_index + 1}"`) and `SubtitleRowsDelta` (`delta.label`).

---

#### [MODIFY] `core/search_engine.py`
- In `ProjectSearchEngine.search_file()`:
  - Accept `doc: Optional[Union[StoryDocument, SubtitleDocument, str]] = None`.
  - When searching a `.unity3d`/`.asset` file on disk (no in-memory `doc`), use `load_bundle_auto(file_path)` (with `dispose_unity_env` in `finally`).
  - If the document is a `SubtitleDocument`, run `matcher(row.text)` across every `SubtitleRow` and emit `SearchResult(file_path=file_path, file_type="subtitle_bundle", line_number=row_idx + 1, box_index=row_idx, speaker=f"[{format_timecode(row.start_time)}–{format_timecode(row.end_time)}]", full_text=row.text, match_snippet=snippet, start_pos=start, end_pos=end, snippet_start=hs, snippet_end=he, match_in_speaker=False)`.
  - Ensure `Find in Files` on `D:\CDN\a\storydata\assetbundle\` seamlessly searches BOTH ADV and Movie Subtitle bundles without errors!

---

### Slice 2 (`SUB-02`): Dedicated Subtitle Editor Workspace UI, Mode Switching, Save/Undo/Search/Export

> **Scope:** Standalone `ui/subtitle_editor.py` + minimal, clean host wiring in `misora.py` and `ui/mixins/search_replace.py`. Zero new methods/vars on `ChromeMixin`, `PanelsMixin`, or `MtlDrawerMixin` (all `MOD-01..MOD-13` tests remain green unchanged!).

---

#### [NEW] `ui/subtitle_editor.py`
Standalone Tk workspace controller (`SubtitleWorkspaceController`, zero module-scope `import misora`, uses `ui.theme_utils` WCAG helpers and `ui.widgets.create_tooltip`):

- **Root Container:** `self.frame = tk.Frame(app.right_frame, bg=t["bg_panel"])` — created lazily on first movie subtitle open (or eagerly hidden), packed/unpacked symmetrically with `app.v_paned` by `MisoraApp._sync_workspace_mode()`.
- **Row 1 — Subtitle Workspace Header & Filter Bar:**
  - Left: Compact identity badge `🎬 Movie Subtitle · <m_Name> · <N> cues · <total_dur>` + quick filter chips (`All`, `JP`, `Non-JP`, `Modified`, `Repeats`, `Warnings`) styled with WCAG >= 4.5 contrast in both Light and Dark themes.
  - Right:
    - `Source` toggle button (show/hide `Original (JP)` column in the table; auto-hides below 900px width, re-enableable).
    - `🔒 Timings Locked` / `🔓 Timings Unlocked` toggle button (default Locked).
    - `Export ▾` (`.srt`, `.subtitle.json`) and `Import ▾` (`.srt`, `.subtitle.json` with Text-Only Merge vs Full Replace confirmation modal).
    - `Raw Tree` toggle button (opens/toggles a compact read-only TypeTree JSON diagnostic dialog/drawer showing `m_Name`, `path_id`, `TargetPlatform`, exact `float32` values, and raw `recordList`).
- **Center Pane — Vertical `tk.PanedWindow`:**
  - **Top (~65%): Themed `ttk.Treeview` Cue Table**
    - Dedicated `ttk.Style` (`MisoraSub.Treeview` & `MisoraSub.Treeview.Heading`) dynamically updated in `apply_theme()` for all 4 presets (`Misora Purple & White`, `Misora Classic (Dark)`, `Midnight Violet`, `Clean Daylight`) and 125% DPI row height (`rowheight = max(24, int(ui_font_size * 2.5))`).
    - Columns: `#`, `Flags`, `Start`, `End`, `Dur`, `CPS`, `Original (JP)` (toggleable), `Subtitle Text`.
    - Row tags: `row_normal`, `row_modified`, `row_locked`, `row_non_jp` (muted/blue tint), `row_warning` (WCAG-safe Amber tint), `row_repeat_sibling` (subtle accent highlight for siblings of the currently focused row), `row_search_hit`.
    - Keyboard bindings: `Up`/`Down`/`Home`/`End`/`PageUp`/`PageDown` move selection; `Return` / double-click focuses `txt_cue_editor`; `Ctrl+L` toggles lock on selected row(s).
  - **Bottom (~35%): Focused Cue Inspector**
    - **Inspector Header:** `Cue #X / N` · `[◀ Prev]` `[Next ▶]` · `🔒 Lock (Ctrl+L)` · `↺ Restore Original` · live right-aligned metrics pill (`24 ch · 12.6 CPS` — turns Amber `> 25 CPS` or `> 48 ch`, plus `⚠` tooltip detailing any active timing/multiline warning).
    - **Source Strip (Read-Only):**
      - Displays immutable original load-time text (`SubtitleLoadSnapshot`).
      - When MeCab render-only furigana (`app._mecab_runtime` / `app.mecab_config.enabled`) is active, renders via `ui/ruby_view.py:RubyCanvasView` (strictly read-only, zero document mutation); otherwise displays a clean selectable read-only `tk.Text` (`_compute_readonly_tint` background matching `BottomDockMixin` Raw Text).
    - **Cue Text Editor (`self.txt_cue_editor`):**
      - `tk.Text`, 2–3 lines high, uses Misora's configured `dialogue_font_family` / `dialogue_font_size`, stamped in `app._widget_owners["subtitle"] = (file_path, doc_id, row_uid)`.
      - `Enter` commits current edit and advances focus to next cue (or `Shift+Enter` inserts `\n` with non-blocking warning per Q1).
      - `<<Cut>>` / `<<Paste>>` / `<KeyRelease>` / `<FocusOut>` route through one central `_commit_cue_text_edit(source=...)` method pushing `SubtitleEditDelta` to `app.undo_journal`.
    - **Inline Timing & Structural Bar:**
      - `Start:` `tk.Entry` + `[-0.1s]` `[+0.1s]` | `End:` `tk.Entry` + `[-0.1s]` `[+0.1s]` | `Dur: 1.90s` | `Gap: prev +0.25s · next +0.40s` (or Amber overlap notice).
      - Structural buttons (enabled only when `Timings Unlocked`): `[+ Insert After]`, `[Duplicate]`, `[Delete]`, `[Sort by Time]`.
    - **Conditional Repeat Sibling Strip:**
      - Packed only when `len(sibling_indices) > 1`: `⇄ Identical source appears 3× (#4, #9, #12)` · `[Select All Siblings]` · `[Copy Translation to Unlocked Siblings]` (records one atomic `SubtitleRowsDelta`).
- **Clean Lifecycle & Teardown (`destroy()`):**
  - Unregisters all tooltips, cancels any pending debounce `after()` jobs, detaches `RubyCanvasView` if active, clears widget owners, and drops document references so weakref teardown tests pass 100%.

---

#### [MODIFY] `misora.py`
Targeted, cleanly isolated host integration points:
1. **State & Widget Owners (`__init__`):**
   - Add `self.current_doc_kind: str = "empty"` (`"empty" | "adv_story" | "movie_subtitle" | "plain_text"`), `self.current_subtitle_doc: Optional[SubtitleDocument] = None`, `self._subtitle_workspace: Optional[SubtitleWorkspaceController] = None`.
   - Add `"subtitle": None` to `self._widget_owners`.
2. **Unified Open Dispatch (`open_file`):**
   - For `.unity3d`/`.asset`, call `load_bundle_auto(file_path)`:
     - `"adv_story"` → existing path 100% unchanged (`doc_kind = "adv_story"`).
     - `"movie_subtitle"` → stage `doc_kind = "movie_subtitle"`, `doc = None`, `subtitle_doc = sub_doc`, `subtitle_snapshot = capture_subtitle_snapshot(sub_doc)`, `env`, `obj = mb_obj`, `is_bundle = True`, `source_fingerprint = fp`, `cues_count = len(sub_doc.rows)`, `selected_row_idx = 0`, `locked_row_uids = set()`, `modified_row_uids = set()`.
   - Cache-hit switching restores all per-document subtitle state (`selected_row_idx`, `active_filter`, `timing_unlocked`, `locked_row_uids`, `modified_row_uids`).
3. **Workspace Mode Switching (`_sync_workspace_mode` called in `_update_views`):**
   - If `self.current_doc_kind == "movie_subtitle"` and `self.current_subtitle_doc is not None`:
     - Lazily instantiate `self._subtitle_workspace = SubtitleWorkspaceController(self)` if `None`.
     - `self.v_paned.pack_forget()` (preserving sash positions) and pack `self._subtitle_workspace.frame` into `self.right_frame` (`side="left", fill="both", expand=True`, before `side_drawer`/`right_rail`).
     - Refresh `self._subtitle_workspace.bind_document(self.current_subtitle_doc, snapshot, state)`.
     - Return early from `_update_views()` so ADV widgets (`txt_dialogue`, `txt_continuous`, `panel_box0_metadata`, `BottomDock`) are never touched while in subtitle mode!
   - Else (ADV / Plain Text / Empty):
     - If `self._subtitle_workspace` is packed, `pack_forget()` it; ensure `self.v_paned` is packed in `self.right_frame` identically to today.
4. **Flush, Save, Checkpoint & Close:**
   - `_flush_active_widget()`: when `current_doc_kind == "movie_subtitle"`, flush `self._subtitle_workspace.flush_pending_edits()` cleanly.
   - `on_save()` & `_save_document_entry()`: for `doc_kind == "movie_subtitle"`:
     - Enforce DEC-18 external bundle conflict check + DEC-21 stale-disk-divergence guard + **XU003 placeholder scan** over all `subtitle_doc.rows` (`scan_xu003_text`) + collision-resistant backup.
     - Call `save_bundle_subtitle(env, mb_obj, subtitle_doc, target_path, backup_dir=None, expected_source_sha256=...)`.
     - Skip `XUnitySyncManager` XUAT sync (per Q4).
     - Refresh `source_fingerprint`, record saved checkpoint (`subtitle_doc.canonical_checkpoint_digest()`), `undo_journal.mark_saved(...)`, update dirty state & status bar.
   - `_record_saved_checkpoint()` & `_evaluate_checkpoints_for_op()`: compute checkpoint via `subtitle_doc.canonical_checkpoint_digest()` for subtitle documents.
   - `_apply_delta()`: handle `SubtitleEditDelta` and `SubtitleRowsDelta` (switching active file if needed via `_ensure_delta_target_active`, mutating `current_subtitle_doc`, syncing locked/modified UIDs, updating dirty state, refreshing `self._subtitle_workspace`).
   - `_refresh_opened_files_list()`: display ` [SUB · N cues]` for `doc_kind == "movie_subtitle"` entries.
   - `close_file()`, `on_reload()`, `_save_active_document_state()`, `_reset_editor_to_empty_state()`, `_apply_theme_and_fonts_live()`, `_teardown_app_resources()`: cleanly support `movie_subtitle` entries and propagate live theme/font updates to `self._subtitle_workspace.apply_theme()`.
   - `.misora` workspace save/load: persist subtitle locked rows using the existing schema v1 `LockedKeyEntry(box_ordinal=row_idx, jp_sha256=sha256(orig_text))` — zero breaking schema changes!
   - `on_export_script()` / `on_import_script()` / `on_prev_box()` / `on_next_box()` / `on_toggle_lock_current_box()`: route to `self._subtitle_workspace` when `current_doc_kind == "movie_subtitle"`, so existing menu items & keyboard accelerators (`Ctrl+Shift+E`, `Ctrl+Shift+I`, `Alt+Left/Right`, `Ctrl+L`) work seamlessly without adding any methods to `ChromeMixin`!
   - Menu gating: in `_sync_edit_menu_states()` (or a small host helper invoked by `_update_views()`), disable ADV-only menu entries (`Insert Continuation Box`, `Insert {playername}`, `Copy/Paste Script Across Boxes`, `Preview Compiled NGUI`, `All Script View`, `Clear Dialogue Skeleton`, `Import from XUAT`) while in `movie_subtitle` mode, and re-enable them when switching back to ADV!

---

#### [MODIFY] `ui/mixins/search_replace.py`
- In `_select_result_index()`: when `res.file_type == "subtitle_bundle"` (and `self.current_doc_kind == "movie_subtitle"`), delegate to `self._subtitle_workspace.select_row(res.box_index, highlight_span=(res.start_pos, res.end_pos), focus_editor=True)`.
- In single-file Replace / Replace All: when `self.current_doc_kind == "movie_subtitle"`, skip locked rows, mutate unlocked matching rows, record one atomic `SubtitleRowsDelta` (or `SubtitleEditDelta` for single replace), and refresh the table + inspector.
- In multi-file Replace All (`misora.py:10756-11020`): detect `subtitle_bundle` cleanly via `load_bundle_auto`; either apply via `save_bundle_subtitle` with backup/lock parity or cleanly skip with an explicit count in the summary report (Phase 2 safe-skip with explicit note → Phase 3 full multi-file replace support).

---

### Slice 3 (`SUB-03`): Translation Ergonomics — MTL Drawer, Subtitle AI Prompt, Batch Translate & Timing Utilities

> **Scope:** Connects Misora's existing translation powerhouse (Right Drawer MTL, F8, Batch Translate, AI Prompt, Glossary) to Movie Subtitles without breaking `MOD-12` (`MtlDrawerMixin`) structural gates, plus timing utilities.

- **MTL Drawer & F8 Single-Cue Translation:**
  - Provide a thin duck-typed active-target bridge on `MisoraApp` (so `MtlDrawerMixin` keeps its exact 26 callables / 1 `StringVar` / `3 × after(50)` gates intact!):
    - Header shows `Cue #4 / 17 — [00:12.05–00:13.95]` instead of `Box # / Speaker`.
    - Source preview shows `SubtitleLoadSnapshot` original JP (preferring immutable original text for cache lookup, falling back to live text with drift cue `*`).
    - Clicking `Apply` in any MTL card (or `F8` quick translate) commits via `SubtitleEditDelta(source="mtl")` through `SubtitleWorkspaceController`!
- **Batch Translate Subtitles:**
  - Extend `BatchTranslateDialog` (or reuse its `_DialogSource` abstraction) to batch-translate unlocked, JP-bearing (with opt-in toggle for Non-JP) cues in an open `SubtitleDocument`, applying all accepted results in one atomic `SubtitleRowsDelta`.
- **Subtitle AI Prompt Copy / Paste:**
  - In `AIPromptPanel` / `on_copy_ai_prompt()` when `current_doc_kind == "movie_subtitle"`, emit the dedicated numbered-timestamp subtitle script (`#1 [00:01.20 -> 00:03.50]\n...`) with a clean subtitle-specific instruction header (preserving timing boundaries, concise single-line readability, non-JP vocalization handling, and repeated-line consistency) instead of ADV `@@Speaker` CSIF.
  - Paste Subtitle AI Response modal previews changed cues, respects locked rows, rejects index mismatches fail-closed, and commits one atomic `SubtitleRowsDelta`.
- **Timing Utilities (only enabled when `Timings Unlocked`):**
  - `Shift Timings...` modal: shift all cues or selected cues by `±N ms` (rejecting shifts that would push any `startTime < 0` unless clamped with explicit preview).
  - `Fix Overlaps / Negative Durations...` preview dialog: proposes minimal adjustments for official CDN anomalies (like the `2` negative-duration and `8` overlapping cues) with a before/after diff table, applied as one undoable `SubtitleRowsDelta`.

---

### Slice 4 (`SUB-04` — Future Track B Hook, Out of Immediate UI Scope): Glossary v4 / Story CLI v2 Movie Subtitle Automation

Because Slice 1's `core/subtitle_doc.py` and `core/subtitle_io.py` are strictly zero-Tk and expose `opened_subtitle()`, `to_translation_slots()`, `apply_translation_slots()`, and `save_bundle_subtitle()`, future Glossary v4 CLI automation will simply:
1. Scan `storydata2_assetmanifest` for `storydata_movie_<9-digit>.unity3d` alongside recursive `RedirectedResources/` conflict checks (protecting the `125` existing `Legacy_Global/` movie bundles and any `Manual/**` bundles).
2. Open each eligible bundle via `opened_subtitle(path)` and serialize `doc.to_translation_slots()` into the unified Glossary v4 `worker.py` packet (carrying cue timestamps, `is_non_jp` flags, and repeat hints so the translator keeps repeated lines consistent and preserves expressive vocalizations).
3. Rebuild on a private scratch copy using `doc.apply_translation_slots(...)` + `save_bundle_subtitle(...)`, verify reopen parity, and publish atomically to `RedirectedResources/Auto/Misora/storydata_movie_<9-digit>.unity3d` with `overwrite=False` and hash-verified `undo`.

---

## 5. Verification Plan

### 5.1 Automated Headless Tests (CI-Safe, Zero Proprietary Fixtures Required)

All commands run with `py -3.12 -B -W error::SyntaxWarning` (preserving zero `.pyc` files):

1. **Slice 1 (`SUB-01`) New Unit Test Suites:**
   - `tests/test_sub01_subtitle_model_and_codecs.py`:
     - `SubtitleDocument` CRUD, canonical IEEE-754 `float32` bit preservation, no auto-stripping of `\u3000`/spaces, diagnostics (`NEGATIVE_DURATION`, `OUT_OF_ORDER`, `OVERLAP_PREV`, `NON_JP`, `REPEAT_CONSECUTIVE`, `HIGH_CPS`, `MULTILINE`), `canonical_checkpoint_digest()`, `to_translation_slots()` / `apply_translation_slots()` fail-closed bounds & lock enforcement.
     - `.srt` export/parse (incl. negative-duration export clamping warning), Kyouka Schema v1 `.subtitle.json` round-trip, numbered AI prompt script strict parse (rejects duplicate/missing/out-of-range `#N`, strips outer Markdown fences only).
   - `tests/test_sub01_monobehaviour_and_subtitle_io.py`:
     - Synthetic/mocked UnityPy `MonoBehaviour` tests verifying fail-closed rejection of stripped 4-field TypeTrees, non-`Elements.SubtitleData` scripts (`LipSyncOthersData`, `UIAtlas`), multi-`SubtitleData` ambiguity, oversized `recordList` / `text`, non-target object hash tampering, object-count mismatch, `float32` read-back mismatch, and DEC-18 `ExternalBundleModifiedError`.
   - `tests/test_sub01_subtitle_undo_and_search.py`:
     - `SubtitleEditDelta` coalescing within `COALESCE_WINDOW_SECS`, `SubtitleRowsDelta` atomic undo/redo, per-file stack isolation, and `ProjectSearchEngine.search_file()` on mixed ADV + Subtitle documents.
2. **Slice 2 (`SUB-02`) UI & Integration Tests:**
   - `tests/test_sub02_subtitle_workspace_ui.py`:
     - Headless/Tk controller lifecycle, mode switching (`ADV → Movie Subtitle → Plain Text → ADV → Empty`), `_widget_owners["subtitle"]` stale-flush rejection, `Timing Lock` gating, `Repeat Sibling` atomic copy + undo, `Opened Files` `[SUB]` badge, menu state enable/disable sync, `.misora` workspace lock save/restore, XU003 save guard blockade, and weakref teardown zero-leak verification.
   - **Mandatory MOD & Existing Regression Suites:**
     ```powershell
     py -3.12 -B -W error::SyntaxWarning -m unittest discover -s tests -p "test_mod_*.py"
     py -3.12 -B -W error::SyntaxWarning -m unittest tests/test_sub01_*.py tests/test_sub02_*.py
     py -3.12 -B -W error::SyntaxWarning -m unittest discover -s tests -p "test_*.py"
     py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
     ```
3. **Local-Only Real CDN Corpus Smoke Test (Skipped Gracefully in CI when `D:\CDN` Absent):**
   - `tests/test_sub01_cdn_movie_corpus_local.py`: loads real `D:\CDN\a\storydata\assetbundle\storydata_movie_*.unity3d` samples into a `tempfile.TemporaryDirectory()`, exercises `save_bundle_subtitle()` (no-op, text edit, timing edit, row insert/delete), verifies exact `float32` + non-target SHA-256 + reopen parity, and confirms zero writes to `D:\CDN`.

### 5.2 Manual & Visual Verification

1. **Windows 11 125% DPI Light/Dark Visual QA (Slice 2):**
   - Open `storydata_movie_900672401.unity3d` (repeats), `storydata_movie_200701101.unity3d` (overlap warning), `storydata_movie_513700401.unity3d` (max 69 rows), and a standard 7-digit ADV bundle simultaneously.
   - Verify crisp layout, WCAG contrast, column readability, scrollbar alignment, MeCab furigana rendering in Source strip, and zero clipping at 1280×820 and narrow (`< 760px`) widths across **Misora Purple & White** (Light) and **Misora Classic (Dark)** themes; capture QA screenshots into `D:\Reference\Misora-Reference\`.
2. **Live *Princess Connect! Re:Dive* Client QA Gate (Required Before Clearing `Experimental` Tag):**
   - Patch a copy of one movie subtitle bundle (e.g., an easily replayable album/main-story cutscene movie) via Misora, deploy under `RedirectedResources/Manual/` with `PrincessRedirector 2.0.0`, and verify in-game:
     1. Cutscene plays without errors/freezes and displays the patched English subtitles.
     2. Observe exact auto-wrap / clipping width in pixels/characters (to calibrate the advisory `LONG_TEXT` threshold accurately, just like `DEC-08` calibrated ADV's `54d · 3L`).
     3. Verify whether explicit `\n` breaks lines cleanly or renders literally/breaks layout (resolving Q1 permanently).
     4. Verify a modified `startTime`/`endTime` shifts cue appearance on screen as expected.
