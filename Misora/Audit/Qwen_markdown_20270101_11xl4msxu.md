# Misora/Reviews/v169_audit/2027-01-01_Seg06_MTL_XUAT_Glossary_UI_Hosts_Qwen.md

- Repo: `ImaterialC/Misora-Editor` @ `main`
- Canonical commit audited: `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- Optional Riri slice indexes (`83794b7d0d3e`) retrieved for navigation only; **all citations below are canonical line numbers @ `8ced16c5a67a`**, verified against byte-exact sources fetched via GitHub codeload/API (raw.githubusercontent is network-blocked in this sandbox).
- Date: 2027-01-01 · Blind adversarial pass · Segment 06 (MTL / XUAT / Glossary UI hosts)
- Scope respected: no UnityPy, no Windows display, no Tk mainloop.

## Method & label policy (read first)

The sandbox was used for **byte-exact source retrieval, line-number verification, and cross-file symbol tracing**. Behavioral probe harnesses (fake-Tk drivers for queue sequencing, debounce, cache gating, rollback) were **not executed before the tool budget was exhausted**. Therefore:

- **Every finding is labeled `SOURCE-OBSERVED`. Nothing is labeled `PROVEN-IN-SANDBOX`** — no execution evidence exists, and none is claimed.
- Each finding cites file · lines · symbol and gives the concrete trigger path so it can be reproduced in a harness later.

### Probe coverage matrix (honest status)

| Probe family | Files inspected | Depth |
|---|---|---|
| 1. MTL drawer queue / provider-rev / debounce / pin / scratchpad / Batch identity | `mtl_drawer_helpers.py` (full), `mtl_batch_dialog.py` (full), `mixins/mtl_drawer.py` (full), `mtl_assistant_dialog.py` (logic L137–1006), `mtl_host_kernel.py` (L367–1233), `core/mtl_engine.py` (async/config) | Source-complete for cited paths |
| 2. XUAT 3-category gating / superseded callbacks / conflicts / override provenance / cleanup isolation | `xuat_cache.py` (full), `xuat_host_kernel.py` (full), `xuat_snapshots.py` (full), `xuat_import_dialog.py` (identity/reload/conflict/apply), `xuat_cleanup_dialog.py` (**symbol map only — body not audited**) | Partial; cleanup internals deferred |
| 3. Glossary post-clipboard revalidation / atomic rollback / XU003 / post-review re-verify | `glossary_host_kernel.py` (full), `glossary_preview.py` (full) | Source-complete |
| Settings | `mtl_settings_dialog.py` (**symbol map only — body not audited**); commit path verified via `commit_mtl_config_transaction` | Partial; deferred |

---

## 1. BUG (P0/P1/P2)

No unconditional P0 (saved-data corruption in the integrated app) was established. One P1 UI-lockup path; the rest are P2.

### P1

**SEG06-B01 — `BatchTranslateDialog` wedges (and can lock the whole app behind a withdrawn modal grab) when `_begin_batch` fails after setting `_is_running`.** `SOURCE-OBSERVED`
- `ui/dialogs/mtl_batch_dialog.py` · `_begin_batch` L259–306, `_on_close` L151–160, `destroy` L174–193, spinbox L91–93, grab L43.
- Mechanism: L260 sets `_is_running=True` and L262 disables Start **before** fallible work: L272 `delay = float(self.var_delay.get())`, L274 engine construction, L288–298 `target_inputs`. The delay `ttk.Spinbox` (L92) is freely editable with no validation; clearing it or typing `1,5`/`abc` makes `tk.DoubleVar.get()` raise `TclError`. `_worker_cancel` is only created at L306 and `_schedule_poll()` only runs at L356.
- First-run failure: `_is_running=True`, no `_worker_cancel` attribute → every close route (WM_DELETE L106, Escape L107, Close button L109) hits `_on_close` L154 `self._worker_cancel.set()` → `AttributeError` in the Tk callback → the modal dialog (grab at L43) is **unclosable**, Start permanently disabled.
- Later-run failure (a prior batch created `_worker_cancel`): `_on_close` sets the stale event, `withdraw()`s (L157), sets `_close_requested=True` and returns — but no poll is running, so the `done`→`destroy` path (L538–542) never fires. The **invisible Toplevel keeps the application grab** → app-wide input lockup; `safe_grab_release` is never reached.
- Fix: read/validate `delay` and construct the engine **before** flipping `_is_running`; wrap L259–306 in try/except that restores idle state; make `_on_close` tolerate a missing `_worker_cancel` (`getattr`) and release grab + destroy when no poll is pending.

### P2

**SEG06-B02 — Canonical XUAT kernel is internally inconsistent: `_publish_xuat` requires keyword-only `unavailable`, but three internal call sites omit it (masked only by the `misora.py` wrapper).** `SOURCE-OBSERVED`
- `ui/kernels/xuat_host_kernel.py` · def L264 `def _publish_xuat(self, snapshot, *, unavailable):` (no default); call sites **L309** (empty-config branch), **L387** (successful publish), **L459** (error branch) all call without it; only L493 passes it.
- In the shipped app this is masked by `misora.py:3229–3230` (`def _publish_xuat(self, snapshot, *, unavailable=CacheState.FAILED)` delegating to the kernel). For any host that binds the kernel functions directly — the stated purpose of the kernel split / headless seam — **every** async publish raises `TypeError`; since `_poll_xuat_index_queue` only catches `host.queue.Empty` (L468), the exception escapes with `_xuat_index_poll_id=None` (L363) and `_xuat_loading` still True → XUAT pipeline permanently wedged ("Checking sources"), joined callbacks (L471–481) never delivered.
- Fix: give the kernel parameter the same default as the wrapper, or pass `unavailable=` explicitly at L309/L387/L459. The split should not rely on the wrapper to satisfy its own contract.

**SEG06-B03 — `on_import_from_xuat` performs a blocking full index rebuild and drops the 3-category snapshot *before* checking for an already-open Import dialog.** `SOURCE-OBSERVED`
- `ui/kernels/xuat_host_kernel.py` · `on_import_from_xuat` L498–521 (build at L508 precedes existing-dialog check L509–517); `_get_or_build_xuat_index` L486–495.
- Effects: (a) synchronous `host.build_xuat_index` on the Tk thread (L494) freezes the UI for the whole disk scan; (b) `_supersede_xuat_build` (L489) cancels any in-flight async build and clears joined callbacks; (c) `_publish_xuat(None, …)` (L493) sets `xuat_entries=None`, bumps `_xuat_revision`, clears `_xuat_choices` (L267–274) and triggers `invalidate_external` via `not usable` (L278–279); (d) after return, `xuat_index` is set but `xuat_entries` stays None / state UNINITIALIZED → `xuat_cache.usable()` False (`ui/xuat_cache.py` L265–272) → XUAT card "Refresh required", live auto-translate gated off until a fresh async refresh. If the dialog was already open, all of this happens just to `lift()` the old dialog with its old index.
- Fix: check/lift the existing dialog first; prefer the async refresh path; publish a real snapshot (or restore prior state) after the sync build.

**SEG06-B04 — Dialogue→All Script mode switch destroys engine-card scratchpads, discarding user drafts.** `SOURCE-OBSERVED`
- `ui/mixins/mtl_drawer.py` · `_set_mtl_drawer_mode` L497–520: L510–513 destroys every child of `mtl_cards_body`, L514–515 clears `_mtl_drawer_cards`. No flush of dialogue scratchpads exists (only `_flush_mtl_all_scratchpad` for the other direction, L524).
- Provider results survive via `_mtl_drawer_cache`/`restore_cached`, but **user-typed edits** ("Edited" state) and their widget undo stacks are gone. This contradicts the module's own invariant comment at L575 ("A visibility change must not … erase their edits") and the edit-preservation policy in `ui/xuat_cache.py` L458–463.
- Fix: snapshot scratchpad text per (context, engine) before destruction and restore on rebuild, or keep frames alive and `pack_forget` them.

**SEG06-B05 — In-flight *manual* engine results overwrite user-typed scratchpad text (Dialogue and All Script), with `edit_reset()` destroying recovery.** `SOURCE-OBSERVED`
- Dialogue: `ui/mixins/mtl_drawer.py` · `_poll_mtl_drawer_queue` success L1237–1241 unconditionally deletes/inserts/`edit_reset`. The empty-scratchpad guard exists **only for live auto requests**: `ui/mtl_drawer_helpers.py` · `accept_result` L293–307 returns `True` immediately for any non-live seq (L296–297). Trigger: click per-card ↻ (`_on_mtl_drawer_refresh_engine` L925–931), type a draft while the slow/paid request is in flight → arrival wipes it; Ctrl+Z cannot recover (`edit_reset`).
- All Script: L1189–1194 calls `_load_mtl_all_scratchpad(force_text=payload)`; L1377–1378 applies `force_text` with no flush/empty check, L1388 `edit_reset`.
- The codebase explicitly protects typing-while-scanning elsewhere (`ui/xuat_cache.py` L458–463), so this is an inconsistency, not policy. Fix: on arrival, if current text ≠ `provider_text` and non-empty, keep edits and mark "Edited (result available)" instead of clobbering.

**SEG06-B06 — `_flush_mtl_all_scratchpad` silently drops user-edited text whenever XUAT is transiently unusable (e.g., a scan is running).** `SOURCE-OBSERVED`
- `ui/mixins/mtl_drawer.py` · L1310–1322: gated-external branch computes `expected = external_miss_decision(...)` and `if expected is None: return` (L1318–1320) **without storing the typed text**. `external_miss_decision` returns None when `not usable(app)` (`ui/xuat_cache.py` L288–296), and `usable()` is False during `_xuat_loading` (L265–272).
- Trigger: type a draft in the shared All-Script scratchpad, then click another box (L1411–1414 flushes first) while any background XUAT refresh is in flight → draft lost, no toast. Silent loss of typed user input keyed to transient scan state.
- Fix: persist drafts to a separate unvalidated "draft" slot (never applied without re-gating) rather than discarding.

**SEG06-B07 — Assistant `_on_apply` records Undo without segment texts and uses raw `old_box.uid`, diverging from every sibling apply path.** `SOURCE-OBSERVED`
- `ui/dialogs/mtl_assistant_dialog.py` · `_on_apply` L969 (`box_uid = old_box.uid`) and L978–988 (`BoxEditDelta` with no `old_seg_texts`/`new_seg_texts`).
- Siblings all preserve multi-seg layout and use the `_get_box_uid` fallback: batch L446–481 (`mtl_batch_dialog.py`), drawer apply L406–427 and F8 poll L1139–1170 (`mtl_host_kernel.py`), import L1149–1181 (`xuat_import_dialog.py`). Undo of an assistant apply on a multi-seg box cannot restore original internal pause boundaries; uid-0/None boxes lose uid-based remap.
- Fix: mirror the batch-dialog delta construction (capture `old_segs`/`new_segs`, resolve uid via `_resolve_get_box_uid()`).

**SEG06-B08 — Assistant "Fetch All" queries paid engines (DeepL, LLM/OpenAI) with no consent prompt, unlike every other paid path.** `SOURCE-OBSERVED`
- `ui/dialogs/mtl_assistant_dialog.py` · `_on_fetch_all` L862 (`engines_to_query` always includes `"DeepL"`, `"LLM / OpenAI"`), workers L904–930 call `engine.translate` directly.
- Contrasts: drawer Refresh All confirms paid (`mtl_drawer.py` L900–912); All-Script Translate All confirms (`mtl_host_kernel.py` L620–637); live auto requires explicit paid-pin consent (`mtl_drawer_helpers.py` L185–194, L379–380). With keys configured, one Fetch All click silently spends quota on N paid calls, in parallel, with no rate-limit delay.
- Fix: reuse the paid-confirmation gate (count uncached paid engines) before spawning workers.

**SEG06-B09 — Assistant engine combobox mutates shared `app.mtl_config.active_engine` in place, bypassing the transactional commit.** `SOURCE-OBSERVED`
- `ui/dialogs/mtl_assistant_dialog.py` · `_on_engine_change` L689–693. `MTLConfig` is a non-frozen dataclass (`core/mtl_engine.py` L211–212), so this silently succeeds: no persistence, no `_mtl_provider_rev` bump, no drawer/All-Script invalidation, no runtime sync — diverging from `commit_mtl_config_transaction` (L226–335). The unsaved engine later leaks into persisted prefs because `helpers._save` snapshots the live config (`mtl_drawer_helpers.py` L72–79 `replace(app.mtl_config, …)`), e.g., when the user merely pins a card.
- Fix: route through the shared transaction (or keep the choice dialog-local until Apply).

**SEG06-B10 — Ordinary paste raises a bare `IndexError` for out-of-range sparse indices instead of a user-facing error.** `SOURCE-OBSERVED`
- `ui/kernels/glossary_host_kernel.py` · `_show_paste_preview_and_apply` L1150–1155 (`raise IndexError(...)` at L1154). Input is arbitrary clipboard text; the exception escapes to the Tk callback (console traceback, no dialog, paste silently aborts). Every other invalid-input branch in the same function uses `messagebox.showwarning` (e.g., L1146, L1164).
- Fix: `showwarning("Sparse Index Out of Range", …); return False`.

**SEG06-B11 — Ordinary-paste rollback leaks modified-box tracking / box index; lipsync "merged" path can build `DocumentRecordsDelta(old_records=None)`.** `SOURCE-OBSERVED`
- `ui/kernels/glossary_host_kernel.py`: mutations at L1387–1398 (`_modified_boxes`, `_modified_box_uids`, `current_box_idx`, `_resync_box_indices_from_uids`) happen inside the try; the except rollback L1399–1412 restores records/journal but **not** those fields → phantom "modified" boxes after a failed paste (these feed XUAT sync eligibility on save).
- Lipsync risk: L1258 `saved_records = None if is_ls_doc else deepcopy(...)`; the merged branch L1324–1340 passes `old_records=saved_records` (L1327) → for a lipsync doc reaching `merged=True`, the Undo delta carries `old_records=None`. Conditional on lipsync merge behavior in `apply_to_document` (not audited here) — flagged as a risk, not a confirmed crash.
- Fix: snapshot/restore modified-state + index in the except block; use `snapshot_state()`-based delta for ls docs in the merged branch.

**SEG06-B12 — Dispatcher accounting leaks when `translate_async` raises synchronously, and blocked dispatches leave `req_revs` residue + cancel side effects.** `SOURCE-OBSERVED`
- `ui/mixins/mtl_drawer.py` · `_dispatch_mtl_drawer_engine`: gate-block returns at L1016–1021 occur **after** seq bump (L976–978), `req_revs[req_seq]` (L979–981) and cancel-event replacement (L983–992). No message will ever carry that seq → `req_revs` grows unbounded on repeated blocked refreshes; the previous in-flight request is cancelled as a side effect of a *blocked* refresh.
- `core/mtl_engine.py` L747–748: `t.start()` can raise `RuntimeError` (thread exhaustion) synchronously; `_mtl_single_pending` was already incremented (drawer L1022, all-box L1622, host `dispatch()` L1016) with no terminal message → poller reschedules every 50 ms forever (L1267–1268) and the card stays "Translating...". No try/finally around the dispatch.
- Fix: increment pending only after successful thread start (or decrement on exception); assign `req_revs`/cancel events only when a request actually launches.

**SEG06-B13 — `invalidate_engines` launders a previously stale card into a "fresh draft", clearing the "Refresh required" gate.** `SOURCE-OBSERVED`
- `ui/xuat_cache.py`: `invalidate_external` marks edited-survivor cards `provenance=("stale",)`, `stale=True`, status "Refresh required" (L464–468). A subsequent settings change touching that engine runs `invalidate_engines`; since `("stale",)` is not "provider provenance" (L528), the else branch L546–551 resets `prov=None, stale=False` and hides the error bar. `external_card_valid` (L383–397) then returns True at L397 for a verified-miss box → Apply proceeds without the refresh the earlier invalidation demanded. (XUAT-hit boxes remain blocked via `expected is None`, so the core gate holds; the staleness gate is what's lost.)
- Fix: in the else branch, preserve `stale`/`("stale",)` when the card was already stale, or require an explicit user edit event to clear it.

**SEG06-B14 — XUAT card scratchpad is editable and appliable, yet silently wiped on every index publish/box refresh.** `SOURCE-OBSERVED`
- `ui/xuat_cache.py` · `sync_card` L667–671 unconditionally `delete`/`insert(row.value)`/`edit_reset`; called from `_publish_xuat` (`xuat_host_kernel.py` L280–281) and `_refresh_mtl_drawer_box` (`mtl_drawer.py` L864–865).
- The XUAT scratchpad is created as a normal editable `tk.Text` (`mtl_drawer.py` L695–716), and apply reads the **scratchpad text** (`mtl_host_kernel.py` L402) after `card_valid` — which checks source/context but **not** text equality (`xuat_cache.py` L674–680). So edits are meaningful at Apply time but erased by any refresh/navigation: inconsistent edit policy + draft loss.
- Fix: make the XUAT scratchpad read-only (apply `row.value` directly), or treat edits like external-card drafts.

**SEG06-B15 — "Apply All" silently skips manual-override (direct ↻) results that the list shows as ✓ ready.** `SOURCE-OBSERVED`
- `ui/kernels/mtl_host_kernel.py` · `_on_mtl_all_script_apply_all` L890 calls `all_result_valid(self, box, ctx)` **without** `allow_manual_override=True`, while Apply Selected (L523–529) and list rendering (`mtl_drawer.py` L1470) both allow overrides. A box refreshed via per-box direct bypass (`_on_mtl_all_script_refresh_selected` L1652–1658, `bypass_xuat_gate=True`) renders ✓ ready but is excluded from Apply All with no explanation beyond the count.
- Fix: pass `allow_manual_override=True` (and `allow_untracked` per policy) consistently, or badge override rows distinctly.

**SEG06-B16 — Batch dialog statistics/message miscount.** `SOURCE-OBSERVED`
- `ui/dialogs/mtl_batch_dialog.py`: L252 `_cache_skipped = len(targets) - len(eligible)` counts boxes newly locked during prep (L244–246) as "unresolved"; L253 `_cache_fallbacks` sums unregistered-key rows over **all** prepared sources, including skipped/conflict rows never translated → "Current text used for N" overstates. L235–237 shows "Engine changed. Start the batch again." even when the true cause is `_is_running`.
- Fix: compute counters over eligible targets only; separate the re-entrancy message.

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

**SEG06-O1 — Hand-rolled `_DaemonMTLPool` + semaphore + dispatcher thread reimplements `ThreadPoolExecutor` badly.** `SOURCE-OBSERVED`
- `ui/kernels/mtl_host_kernel.py` L716–858: bespoke pool (L767–831), busy-wait `submit` with 50 ms timeouts (L809–815), separate dispatcher thread (L834–858), `threading.local` rate-limit counters. ~140 lines of concurrency where a bounded `ThreadPoolExecutor` (or `Semaphore` + executor) suffices. The worker-loop exception handler (L797–804) can emit a **second** error for a `req_meta` already reported by `_run_one`'s own except (L759–761), drifting the pending accounting (masked by `max(0,…)`/pop-at-≤0). Rate limiting is per-worker (3 workers ⇒ up to 3× the configured delay rate).

**SEG06-O2 — Assistant dialog polls its queue every 50 ms for its entire lifetime, even idle.** `SOURCE-OBSERVED`
- `ui/dialogs/mtl_assistant_dialog.py` L643–644: unconditional `_schedule_poll()` while the window exists. The drawer/host pollers correctly stop when pending==0 (`mtl_drawer.py` L1267–1268; `mtl_host_kernel.py` L1220–1225). Permanent 20 Hz wakeups for an idle dialog.

**SEG06-O3 — Production behavior keyed on test doubles.** `SOURCE-OBSERVED`
- `ui/kernels/glossary_host_kernel.py` L790, L1033, L1179: `host.messagebox.askyesno.__module__ != "tkinter.messagebox"` selects a *different UX path* (plain yes/no vs. full preview dialog) whenever messagebox is monkeypatched. Plus `_glossary_test_hook` injection points in the live copy/apply paths (L626–629, L888–897, L929–936). Any legitimate wrapper around messagebox silently changes user-facing review behavior. Use an explicit headless/test flag instead of introspecting `__module__`.

**SEG06-O4 — Glossary atomic apply: triple full-AST deepcopy + manual journal-state surgery.** `SOURCE-OBSERVED`
- `ui/kernels/glossary_host_kernel.py` L870 (`deepcopy(doc.records)`), L905 (`deepcopy(staged_doc.records)`), L939 (again on publish); journal internals manipulated under `_lock` at L849–856, L880–886, L966–975 (`_batch`, `_batch_depth`, `_get_state`, stack replacement). Correct but heavy for large stories and tightly coupled to journal privates; a staged-document swap plus one records delta (as the ordinary paste path already does) would halve the copies and the coupling.

**SEG06-O5 — Positional `req_meta` tuple algebra with arity-dependent decoding.** `SOURCE-OBSERVED`
- Producers: dialogue 6/10-tuples (`mtl_drawer.py` L1000–1018), all-script 7/8/10-tuples (L1608–1621; host L700–702), F8 5/7-tuples (`mtl_host_kernel.py` L986, L1049). Consumer decodes by length checks and raw indices (`mtl_drawer.py` L1047–1064, L1119–1137, L1149–1175: `req_meta[8]`, `req_meta[9]`, `len>=9`, `len>=10`). Three incompatible layouts multiplexed on one queue; a single named dataclass (`mode`, `batch_gen`, `index_seq`, `provenance`) would remove the arity landmines that already required defensive `len()` guards everywhere.

**SEG06-O6 — HTML/bidi "sanitization" of error text destined for Tk labels is lossy.** `SOURCE-OBSERVED`
- `ui/xuat_cache.py` L64–65, L81–84: strips `<…>` tags and unescapes entities before showing errors in `tk.Label` — Tk renders no HTML, so legitimate messages containing angle brackets (e.g., `expected <int>`, `<urlopen error …>`) are mangled. Secret scrubbing + control/bidi strip + length cap are worthwhile; the HTML pass is not.

---

## 3. OPINI / KRITIK / SARAN (OPINION)

1. **Verified-good patterns worth keeping.** Batch identity is genuinely robust: strong `_target_doc` reference prevents `id()` reuse, plus uid + source-hash + normalized-path re-checks (`mtl_batch_dialog.py` L124–139, L380–441). Glossary post-clipboard revalidation (`glossary_host_kernel.py` L631–655) and post-review re-verification with candidate-equality (L815–826) are the right shape. Import validates document identity both before and **after** the confirm modal (`xuat_import_dialog.py` L979–987, L1067–1075). Cleanup-dialog teardown (`xuat_host_kernel.py` L579–623) is unusually careful. These are the standard the rest of the segment should meet.
2. **XU003 guards are arming-scoped — a laundering gap.** Save/paste guards short-circuit when the glossary is disarmed (`glossary_host_kernel.py` L352–354, L380–381, L154–166). Disabling the glossary after a masked copy lets `[[G_…]]` tokens paste and save as literal story text; the config-commit warning (L308–316) mentions session invalidation but not token leakage. Placeholder tokens are never legitimate content — scan for them on save/paste **regardless of arming**, or at least block disarm while leaked tokens exist in the open doc.
3. **Aborted glossary copy leaves the masked payload on the OS clipboard.** On revalidation failure (L650–655) the session is not published (good), but the clipboard still holds the masked export; a later paste hits the route chooser/rejection. Consider scrubbing the clipboard (or restoring prior content) on abort to reduce confusion.
4. **Drawer poller bypasses the canonical open-doc key resolver.** `mtl_drawer.py` L1114–1117 uses `Path(file_p).resolve() not in self.open_documents` directly. Windows `Path` equality is case-insensitive so casing is fine, but symlink/junction project dirs resolve to a different key than stored → valid results silently dropped. Use `_find_open_doc_key` (`document_io_kernel.py` L1918–1933, the BUG-24 normcase logic) for consistency.
5. **F8 discards results for uid-None/0 boxes.** `mtl_host_kernel.py` L1100–1107 requires a non-zero uid, while the batch dialog supports an index fallback (`mtl_batch_dialog.py` L396–402). If any text-script doc produces uid-less boxes, F8 silently no-ops there. Verify uid coverage for `.txt`/`.json` stories or add the same fallback.
6. **Assistant cancel leaves a stale status.** `_poll_worker_queue` handles only `translate_success`/`translate_error` (L634–639); `translate_cancelled` (emitted at L783–784) is ignored, so the label stays "Translating via X…" after engine-change/close-cancel. Add a cancelled branch.
7. **`sync_cards` relies on a fragile dict-order invariant.** `mtl_drawer_helpers.py` L117–124 KeyErrors on a missing card and silently drops (without `pack_forget`) any card not in `order`. Today `MTLConfig.from_dict` normalizes the engine order (`core/mtl_engine.py` L314–315) and rebuild keeps keys in sync, so it holds — but `helpers._save` uses `dataclasses.replace` without re-normalization. Make the reorder defensive (iterate `cards ∪ order`, `pack_forget` extras).
8. **Minor grab-hygiene.** `review_matches` calls `parent.grab_current()` unguarded (`xuat_cache.py` L1060); `ask_glossary_or_ordinary_route` wraps `grab_set`/`focus_set`/`wait_window` in one try (`glossary_preview.py`, function tail ≈L410–417) — a `grab_set` failure skips the wait and returns "cancel" while leaving an orphan non-modal dialog. Split the try blocks.
9. **Callback fan-out semantics.** `_poll_xuat_index_queue` L471–481 clears the callback list, then `break`s mid-fan-out if a callback supersedes the generation — remaining joined callbacks (e.g., drawer `ready` appended at `mtl_drawer_helpers.py` L408) are dropped without terminal notice. Low impact today (drawer readies are token-guarded and navigation reschedules), but the "one generation, one terminal notification" contract advertised by `xuat_cache.refresh` (L1166–1167) is not actually guaranteed for joined listeners. Document or fix.
10. **Coverage debt / follow-up (Seg06b).** `mtl_settings_dialog.py` (DPAPI split, ATLAS detect poll, `_commit_save`) and `xuat_cleanup_dialog.py` (async scan worker, preview isolation, execute path) were only structurally mapped this pass; `mtl_host_kernel.py` lock/remap region (L85–360) likewise. No claims are made about their internals. Recommend a dedicated pass with executable fake-Tk harnesses to convert the P1/P2 above (especially B01, B05, B06, B13) into `PROVEN-IN-SANDBOX` evidence before Proceed authorization.

*End of Segment 06 report. All findings SOURCE-OBSERVED @ 8ced16c5a67a; no sandbox execution evidence was produced this pass.*