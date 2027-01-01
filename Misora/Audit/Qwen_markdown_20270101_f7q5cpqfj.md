# Misora/Reviews/v169_audit/2027-01-01_Seg09_CAT_ADV_Commands_Edits_Ruler_Qwen.md

**Repo:** `ImaterialC/Misora-Editor` · **Baseline:** `main` @ `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
**Slice indexes (Riri):** `83794b7d0d3e…` — both indexes declare `Base: 8ced16c`, and their `sha256-lf` prefixes (`bcda6eba1dbf` / `f450a6a66f19`) match the downloaded canonical blobs, so slice line numbers == baseline line numbers.
**Mode:** blind adversarial, stdlib-only sandbox (no UnityPy, no Windows display; `tkinter` stubbed). Canonical blobs fetched via jsDelivr at the exact commit and line-enumerated.

**Citation fidelity:** `core/adv_commands.py` (328 L), `core/adv_edits.py` (700 L), `ui/kernels/adv_host_kernel.py` (1844 L) line numbers were enumerated directly from the blobs → exact. `core/ruler_tiers.py` (287 L) and `ui/adv_inspector.py` (392 L) are cited **symbol-first** with `~` reconstructed ranges (±2 L).

**Probe ledger**

| # | Target | Result | Label |
|---|--------|--------|-------|
| 1 | ADV projection; TEXT_SIZE(36) local 1-box override vs shared; tombstones; PA-04; CHOICE(11); WINDOW_VISIBLE(41/80); VO(12); `replay_matches` / `replay_local_override_matches` / `valid_native_payload` / `local_override_records` / `local_result_matches` | All exercised; isolation `[30,40,30]`, no-source `[23,40,23]`, reset `[30,40,28]`, eof 1-gap; tombstone reverts to prior setter; CHOICE taints downstream boxes; PA-04 blocks box+predecessor; undo/redo replay verified; unrelated tamper rejected, target-text edit rejected, non-target text edit allowed | **PROVEN-IN-SANDBOX** |
| 2 | `s23-normal` calibration math; `ensure_clean_editor_and_ruler_packed`; ruler retry/map hooks; Quick Edit flush/sync; `_on_dialogue_key_up/_down`; `_highlight_dialogue_matches` / `on_clear_search_highlights` | Inclusive boundaries (570→S1, 571→S2, 1440→S7, 1441→OOR); vertical coupling 4L→S3/5L→S5/6L→S7/7L→OOR; reasons/inline→`uncalibrated`+no fit; non-monotonic measure→`{}`; retry capped at 5; map hook idempotent; pack re-order correct; Shift/Ctrl/Alt guards suppress nav; highlight/clear gating correct. `txt_dialogue` confirmed `wrap="none"` (`ui/mixins/panels.py:1515`) → no wrapped-line nav bug | **PROVEN-IN-SANDBOX** (math/guards/retry/pack); Quick Edit flush race = **SOURCE-OBSERVED** |
| 3 | `_dispose_picker` popdown/grab disposal; scope prompt; focus-out cancel; rapid box-switch races | `_dispose_picker` fully proven (Unpost → `grab current` for picker+`.popdown` → release → `grab_release` → destroy; early-return when destroyed; `TclError` swallowed). `open()`/`post`/`leave`/`_choose` race guards **read but not executed to completion** (fake-Tk harness hit a module-cache fault, then the re-run timed out) | `_dispose_picker` **PROVEN-IN-SANDBOX**; race/scope guards **SOURCE-OBSERVED** |

**Headline:** the native-ADV edit/projection/replay core is *correct and heavily armored* — no P0/P1 reproduced. Findings cluster in P2 edge defects, over-engineering, and UX practicality.

---

## 1. BUG (P0/P1/P2)

### P0 — none reproduced
No data-corruption, crash-on-normal-path, or replay-divergence bug survived the probes. Local/shared isolation, tombstone reversion, PA-04 ownership, and undo/redo replay all held (**PROVEN-IN-SANDBOX**, Probe 1).

### P1 — none proven
The Quick Edit raw-tab race below (P2-2) is the only candidate with data-loss potential; it is left at P2 because reachability was not demonstrated in-sandbox. Escalate to P1 if the timing window is confirmed reachable.

### P2-1 · `logger.exception` called with a stray positional arg — SOURCE-OBSERVED
`ui/kernels/adv_host_kernel.py:654` (`_on_quick_edit_changed`):
`self.logger.exception(f"Quick Edit inject_box failed for box {box_idx}:", exc)`.
`Logger.exception(msg, *args)` treats `exc` as a %-format argument; the f-string has no conversion specifier, so record formatting raises `TypeError: not all arguments converted during string formatting` inside `logging` (swallowed by `handleError`). The intended message is mangled and the exception object is not interpolated. Fix: `self.logger.exception("Quick Edit inject_box failed for box %s:", box_idx)` (exc_info is implicit) or fold `exc` into the f-string.

### P2-2 · Raw-tab branch discards a dirty Quick Edit session without journaling — SOURCE-OBSERVED
`ui/kernels/adv_host_kernel.py:501-528` (`_refresh_quick_edit_pane`, `_bottom_tab != "quick_edit"` branch) overwrites the QE mirror and resets `live_sess["dirty"]=False` / `old_snapshot` (L521-525) **without** flushing. The active-tab branch does the opposite: L548-553 flushes a dirty session (`sync_from_widget=False`) before an external mutation overwrites the widget. Because QE edits are injected live into the model (`_on_quick_edit_changed` → `inject_box`, L652) but only journaled at flush (`_flush_quick_edit_session`, L748-759), an external mutation (MTL Apply / Replace / Undo) landing while Raw Commands is active and a QE session is still dirty can absorb or erase the pending QE transaction from undo history. Narrow window (focus-out flush is `after_idle`, L601), hence P2; symmetry with L548-553 is the fix.

### P2-3 · `BoxAdvState.field()` emits a size/window default for *any* command — SOURCE-OBSERVED (latent)
`core/adv_commands.py:216-217` (`field`): `return "Default (~23)" if command == TEXT_SIZE else "Default (~Normal)"`. For `WINDOW_VISIBLE` (41) or any other tracked command with no setter this returns `"Default (~Normal)"`, which is semantically wrong for visibility. Not triggered in-scope (callers query only 36/85: `adv_inspector.refresh`, `ruler_help`), but it is a loaded gun for future callers. Gate the default on `command in (TEXT_SIZE, CHANGE_WINDOW)`.

### P2-4 · `ensure_clean_editor_and_ruler_packed` can silently no-op across parents — SOURCE-OBSERVED (latent)
`ui/kernels/adv_host_kernel.py:1557-1572`: `parent = dual_target_frame or clean_row.master`; `need_pack` includes `clean_row not in slaves`; then `ruler.pack(before=clean_row, …)`. If `dual_target_frame` exists but `clean_row` is managed by a *different* master, `clean_row not in slaves` forces `need_pack=True`, and `pack(before=clean_row)` raises `TclError` (not a slave of this master) which is swallowed at L1577-1578 → ruler never packed, `ruler_changed` stays False, no retry. Guard that `clean_row` and `ruler` share the chosen parent before `pack(before=…)`.

### P2-5 · Official-id branch set vs v2 name→id map divergence — SOURCE-OBSERVED (conditional)
`core/adv_commands.py:157` `BRANCH_COMMANDS = frozenset({7, 8, 11})` uses **official** Assembly-CSharp ids (TAG/GOTO/CHOICE). `core/story_ast.py:43-78` `_CMD_MAP`/`_INV_CMD_MAP` map the *names* `bgm→7`, `se→8`, `wait→11`. `from_v2_text` (`story_ast.py:1186-1197`) assigns `cmd_id=_INV_CMD_MAP[name]` for a bare name header. Consequently a hand-authored v2 line `bgm` / `se` / `wait` (no explicit `#id`) yields `cmd_id` 7/8/11 and is misclassified as a branch by `resolve_document_adv_state` (`adv_commands.py:301`), tainting every downstream box. Editor-round-tripped files are safe (they re-emit `name#official_id` via `render_v2`, `story_ast.py:240-247`); the hazard is hand-edited/foreign v2. Probe 1 confirmed the taint mechanism with official ids (**PROVEN-IN-SANDBOX**); the name-only misclassification itself was not executed → conditional.

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### O-1 · Redundant detached re-simulation / deepcopy pipeline — SOURCE-OBSERVED
`core/adv_edits.py`: `assess_existing_adv_edit` calls `_simulate` (L275) → `plan_existing_adv_edit` calls `_simulate` again (L317) → host `_apply_native_adv` re-proposes (`adv_host_kernel.py:1102`) which re-runs assess+plan → `prepare_local_override` runs `_simulate_local_override` again (L575). Each `_simulate`/`_detached` deepcopies the whole record list and rebuilds boxes (`adv_edits.py:189-206, 430-435`), and `_ownership`/`_prove_override`/`_validate_records`/`_same_structure` re-verify structure each pass. Correct and integrity-preserving (Probe 1), but O(n) deepcopy ×5+ per single edit. A single validated trial reused across assess/plan/apply would cut most of it.

### O-2 · Two parallel ruler models + hardcoded WCAG palette — SOURCE-OBSERVED
`core/ruler_tiers.py`: legacy 5-tier (`compute_dialogue_tier`, `~L72-112`) **and** calibrated 7-step `s23-normal` (`PROFILE_CALIBRATED_S23_NORMAL`, `~L166-174`; `evaluate_dialogue_resize`, `~L215-252`), plus a 10-entry light/dark WCAG palette (`get_tier_palette`, `~L114-130`). The legacy path is retained "for legacy callers" but the clean editor only uses the calibrated profile (`adv_host_kernel.py:1176,1276`). Dual taxonomy (tier vs step) doubles the mental model and the test matrix; palette constants are unversioned magic numbers.

### O-3 · Monotonic branch taint + global branch veto — SOURCE-OBSERVED (also UX, see §3)
`core/adv_commands.py:301` `branch |= record.cmd_id in BRANCH_COMMANDS` never resets, so after the first TAG/GOTO/CHOICE **every** later PRINT is branch-uncertain → `field()`="Unknown" (`adv_commands.py:214-215`) and `evaluate_dialogue_resize` returns no fit whenever reasons are present (`ruler_tiers.py:245`). Additionally `assess_existing_adv_edit` vetoes a shared edit if **any** branch record exists anywhere (`adv_edits.py:238-240`), even after the consumer range/boundary. Probe 1 showed box0 clean / box2 "Unknown" after one CHOICE (**PROVEN-IN-SANDBOX**). In real scripts (early choices, ubiquitous labels) this disables the inspector/ruler prediction for most of the document — conservative to the point of impracticality.

### O-4 · `on_clear_search_highlights` duplicate work + blanket excepts — SOURCE-OBSERVED
`ui/kernels/adv_host_kernel.py:329-331` removes `search_hit` from `_as_box0_card.txt_summary`, then L356-364 does the **same** removal again; L332-339/350-355/360-364 wrap each widget in `try/except Exception: pass`. `_highlight_dialogue_matches` likewise swallows everything (`L416-417`). The duplicate block is dead redundancy; the blanket excepts hide real tag/engine faults (Probe 2 confirmed the matcher returns a list, so the `except` is not even needed for the generator case).

### O-5 · Mega-token rebuilt and value-compared on every apply — SOURCE-OBSERVED
`ui/kernels/adv_host_kernel.py:1047-1050` (`_adv_propose`) packs epoch, path, three `id()`s, lifetime id, locked frozenset, **full `snapshot(doc)`**, sorted tombstones, font parts, font size, Tk scaling, bundle into the token; `_apply_native_adv:1102` re-proposes and compares the entire `AdvEditProposal` (incl. that token and the projected `BoxAdvState`) by value. Strong staleness detection, but it re-serializes the whole document twice per commit on top of O-1.

### O-6 · Tcl-level digit-typing workaround in the picker — SOURCE-OBSERVED
`ui/adv_inspector.py` `open()` (`~L260-275`): registers a Python callback and binds `<KeyPress-0..9>` on `f"{picker}.popdown.f.l"` to unpost-and-type. Reaching into ttk's private popdown listbox path is fragile across Tk/theming versions; a readonly-vs-normal combobox or a small entry+listbox would avoid the private-path dependency.

---

## 3. OPINI / KRITIK / SARAN (OPINION)

**Kritik utama — prediksi ruler mati untuk sebagian besar skrip nyata.**
Karena taint branch monotonik (`adv_commands.py:301`) dan veto branch global (`adv_edits.py:238-240`), begitu ada satu CHOICE/TAG/GOTO di awal, hampir semua box sesudahnya menampilkan "Unknown" dan `evaluate_dialogue_resize` menolak memberi fit (`ruler_tiers.py:245`). Secara desain ini "jujur/konservatif", tapi secara praktis inspector + ruler jadi tidak berguna untuk mayoritas dokumen. Saran: (a) tampilkan setter terakhir yang diketahui dengan badge ketidakpastian, bukan "Unknown" kosong; (b) heuristik rekonvergensi sederhana (reset taint setelah label yang menjadi target GOTO dan tidak ada choice aktif) atau proyeksi per-jalur; (c) longgarkan veto shared-edit agar branch *setelah* batas konsumen tidak memblokir (`adv_edits.py:238-240`).

**Simetri Quick Edit perlu dirapikan.** Cabang raw-tab (`adv_host_kernel.py:501-528`) sebaiknya memanggil flush dirty-session yang sama dengan cabang active-tab (L548-553) sebelum menimpa mirror — ini menutup P2-2 dan membuat perilaku antar-tab konsisten. Tambahkan regresi test untuk race "QE dirty + Raw tab + mutasi eksternal".

**Perbaikan kecil yang layak segera:**
- `logger.exception` di `adv_host_kernel.py:654` (P2-1) — perbaiki format argumen.
- Default `field()` untuk command non-size (`adv_commands.py:216-217`, P2-3) — batasi ke 36/85.
- Guard parent sebelum `pack(before=clean_row)` (`adv_host_kernel.py:1557-1572`, P2-4).
- `WINDOW_VISIBLE` hanya menerima `"true"/"false"` (`adv_commands.py:230-231`; `_local_gaps.visible` `adv_edits.py:370-371`). Pertimbangkan menerima `1/0` agar skrip lama tidak ditandai "Invalid" dan anchor gap tidak terlewat.

**Soal numbering (P2-5):** divergensi `_CMD_MAP`/`_INV_CMD_MAP` (nama `bgm/se/wait` → 7/8/11) vs id resmi TAG/GOTO/CHOICE adalah bom waktu untuk v2 tulisan tangan. Saran: normalisasi id saat parse ke skema resmi, atau dokumentasikan bahwa header nama-only tidak didukung untuk command yang bertabrakan dengan branch set.

**Yang sudah solid (apresiasi, terbukti di sandbox):**
- Isolasi local-override 1-box vs shared, tombstone yang mengembalikan setter sebelumnya, blokir PA-04 (box + predecessornya), dan seluruh rantai replay (`replay_matches`, `replay_local_override_matches`, `valid_native_payload`, `local_override_records`, `local_result_matches`) — semuanya lulus Probe 1, termasuk penolakan tamper record tak-terkait dan edit teks pada box target.
- `_dispose_picker` (`adv_inspector.py`) benar: Unpost → cek grab picker & `.popdown` → release → `grab_release` → destroy, early-return saat widget sudah hilang, dan `TclError` ditelan dengan aman (**PROVEN-IN-SANDBOX**).
- Guard modifier `_on_dialogue_key_up/_down` (`adv_host_kernel.py:794-819`) tepat, dan karena `txt_dialogue` `wrap="none"` (`panels.py:1515`) tidak ada bug navigasi baris-wrap. Retry ruler terbatas 5 dan map-hook idempoten juga terbukti.

**Arah penyederhanaan (OVERENG):** pakai satu trial tersimulasi yang di-reuse lintas assess/plan/apply (O-1), pensiunkan jalur legacy-54 bila tidak ada pemanggil aktif (O-2), hapus blok duplikat + except blanket pada highlight (O-4), dan cache token/snapshot alih-alih membangun ulang per commit (O-5). Integritas data sudah sangat terjaga; langkah berikutnya adalah memangkas redundansi dan membuat prediksi ruler benar-benar terpakai di skrip bercabang.

**Batas audit:** Probe 3 untuk `open()`/`post`/`leave`/`_choose` (race rapid box-switch & scope prompt) belum dieksekusi tuntas karena kendala harness fake-Tk + timeout; guard identitas `self.picker is not picker` dan recheck `self._context() != context` (`adv_inspector.py` `open`/`_choose`) baru **SOURCE-OBSERVED**. `_dispose_picker` sendiri sudah **PROVEN-IN-SANDBOX**. Tidak ada klaim P0/P1 yang dibuat tanpa bukti sandbox.