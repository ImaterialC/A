# UX & Architecture Review — Goal-Oriented Downloading (Simple/Advanced Download, Explorer, Aliases)

**Repo:** `ImaterialC/Kyouka-Asset-Explorer-Beta` at `v1.0.112` (live `main` @ `8caaf9b`)
**Date:** 2026-12-09
**Scope:** Stress-test of the revised 4-part proposal (Explorer upgrades, single Download tab with Quick Filter + `▸ Advanced` drawer, one-way Simple→Advanced sync, Glossary "Search Aliases" section) before an implementation plan is written.
**Evidence basis:** current source inspected this session — `src/alias_catalog.py`, `src/ui/explorer_tab.py`, `src/cdn_explorer_tree.py`, `src/gui.py` (Explorer→Download handoff), `src/ui/download_right_panel.py`, `src/glossary.py`, `user_presets.json`, `IMPLEMENTATION_STATUS.md`. No claims below rely on chat history or old audit reports.

---

## 1. Verdict in one paragraph

The revised proposal is directionally right: keeping Explorer as the exact-selection workspace, keeping one Download tab, and refusing reverse-parsing are all correct calls, and the current code already supports them well (the Explorer→Download handoff queues *exact* targets and never touches RegEx — `src/gui.py:2522`, `src/cdn_explorer_tree.py:709`). The two places where the proposal is weakest are (a) **free-text composite queries** ("kyouka ub", "kyouka cg") as the primary Simple-mode input — the current resolver cannot do that and bolting a natural-language parser onto `AliasCatalog.resolve()` is the most brittle path available — and (b) **unspecified compile semantics** of Simple→Advanced (which preset is mutated, which boxes get which RegEx, what `literal` does, what happens to a running queue). Both have cheap, concrete fixes: make the Quick Filter **structured (Who × What chips) instead of free text**, and treat the compiled preset as a **template instantiation with an explicit apply step**, not an in-place silent mutation. Details and pitfalls follow.

---

## 2. What the current code already gives you (so you don't rebuild it)

| Capability | Status in `main` | Where |
|---|---|---|
| 2-pane Explorer with cross-root search, tri-state selection, pagination | Implemented (Wave 5C, #161) | `src/ui/explorer_tab.py`, `src/cdn_explorer_tree.py` |
| Alias resolution: numeric-ID pass-through, kana/romaji folding, feature phrases ("ub", "event", "side story", …), composite **seasonal-variant + base** splits ("summer kyouka"), ★6 rarity hint | Implemented | `src/alias_catalog.py:1426` (`resolve`), `:1380` (`_split_composite_query`) |
| `kyouka ub` / `kyouka story` / `kyouka cg` (character × feature cross-product) | **Not implemented** — `_split_composite_query` only splits *variant* phrases, not feature phrases | `src/alias_catalog.py:1380` |
| Event number ↔ name ↔ 3-letter CDN codename | **Not implemented**; only generic `"event" → hatsune` prefix hints exist | `src/alias_catalog.py:223` |
| Explorer → Download handoff: exact targets queued, CDB/.sig isolated, large-batch confirm | Implemented | `src/gui.py:2522` (`_handle_explorer_send_to_download`), `src/cdn_explorer_tree.py:720` |
| Download right panel as capability-aware UI (Delta / CDB / standard profiles) | Implemented | `src/ui/download_right_panel.py:276` (`apply_capability`) |
| User presets with `cdn_path_filter`, `manifest_filter`, `assetbundle_filter`, `file_filter`, `except_filter`, `literal`, content profile, conversion flags | Implemented | `user_presets.json`, `src/preset_store.py` |
| Alias user file: atomic writes, corruption backup, transaction lock, template bootstrap | Implemented | `src/alias_catalog.py:486–792` |
| Glossary terms, `decode_story_id`, `decode_unit_id` | Implemented | `src/glossary.py:226,248` |

The practical consequence: **the proposal's items 1, 2, and 4 are mostly additive UX work on an existing, tested skeleton. Item 3 (the sync) is the only part that touches the preset engine's semantics, and it deserves a written contract before any code.**

---

## 3. Stress test, item by item

### 3.1 Explorer upgrades (item 1) — sound, with three watch-outs

**Rarity variants `<base4>[0-9]{2}`.** The ★6 rarity hint already exists (`alias_catalog.py:1507`), so this is an extension, not a new mechanism. Watch-outs:

- Seasonal variants are *different unit IDs* (resolved today via name matching), while rarity variants are *the same base ID with a different 2-digit suffix*. These are two distinct mechanisms and the plan should name both explicitly, or a search for "kyouka" will silently mean one or the other depending on which code path fires.
- The pattern is only safe against **real manifest entries** (the Explorer tree only contains files that exist), so a "kyouka ★1–6" expansion can never produce phantom downloads. Good — keep it that way; do *not* turn this pattern into a Download RegEx without the same manifest-bounded scoping.
- ★6 exists only for some units. The UI should show the resolved unit IDs (already available as `resolved_unit_ids` in `AliasResolution`) rather than just "6-star rarity hint", so the user can see the count before committing.

**7-digit Bond Stories.** `decode_story_id` exists (`glossary.py:226`); the risk is **ID-domain ambiguity**: a 7-digit number could be a story ID, a unit-derived ID, or a raw filename token. The current `resolve()` passes any all-digit query straight through as literal (`alias_catalog.py:1438`). That's correct as a default, but for a *goal-oriented* flow the Quick Filter should decode-and-label ("this looks like Bond Story 9000xxx for unit 1001") rather than silently filter. Wrong-domain IDs are the #1 silent-failure mode for "I typed an ID and got nothing" support questions.

**Splitting `Movie (m/)` into `Union Burst (cutin_)` vs `Cutscenes (movie_)`.** Cheap and correct — the tree already discriminates `m/` vs other movie groups at `cdn_explorer_tree.py:543`, and `cutin_`/`movie_` are stable filename prefixes inside `m/`. Two notes: (a) keep the node-ID scheme stable or bump it deliberately, since selection state and tri-state counts are keyed by node IDs; (b) a "Union Burst" *goal* is character-scoped (`cutin_` + the character's unit ID), which is exactly the cross-product problem — the Explorer can list it, but the user still has to find "their" character among all cutins. That is the argument for the structured Quick Filter in §5, not against this split.

**Event Aliases (number ↔ name ↔ codename).** This is the highest-risk data item in the whole plan:

- AGENTS.md is explicit: *do not infer DB-to-CDN ownership from numeric ID or filename matches; preserve provenance*. A 3-letter codename mapping guessed from filenames is a **Candidate**, not a fact. The implementation plan must state its evidence source (a verified Master-DB table column, or a manually curated shipped catalog) and mark unverified entries.
- Recommendation: ship it as a versioned data file next to `config/aliases.json` (curated, evidence-labeled), *not* as hard-coded Python, and expose the evidence level in the Glossary "Search Aliases" tab — that doubles as the provenance UI the repo rules already demand.
- Event names repeat across years/rounds; the alias label must include year/round or the disambiguation dropdown will be unusable.
- Events span multiple roots (`hatsune`, `a/hatsune/<code>`, `shiori`, sound, movie). One alias must expand to a **root-scoped candidate set**, or the Quick Filter preview will mix unrelated files.

### 3.2 Single Download tab + `▸ Advanced` drawer (item 2) — correct, with two journeys to define

Collapsing the technical boxes is the right call; the capability-profile system (`download_right_panel.py:276`) already swaps the whole right panel for Delta/CDB, so the drawer only ever applies to the standard profile. Two things the plan must define:

1. **Queue vs. filter separation.** Today, an Explorer handoff queues exact targets (`_queue_metadata_targets`) *and* clears the active preset (`gui.py:2582–2591`). If the user then types into the Quick Filter, does "Download" mean "the queued exact files", "the filter results", or both? This must be answered in the plan, not discovered in code review. Suggested answer: keep two visibly separate counts — "Pending queue: N exact files" vs "Filter preview: M files" — and make the primary action apply to whichever is active, with the other one's badge muted. This preserves the "no blanket CDN downloads" invariant *and* the "failed tasks remain visible/retryable" rule.
2. **Drawer persistence.** If the user edits Advanced, collapses the drawer, and the app restarts, the muted "Modified in Advanced" state must survive (it is preset state, not widget state). Decide where it lives: derived (recompiled each time Simple changes) or persisted (a `advanced_modified` flag on the session/preset).

### 3.3 One-way Simple→Advanced sync (item 3) — right call, but it needs a contract

Refusing reverse-parsing is correct — bidirectional sync between free text and RegEx is a maintenance trap and always ends in a second, worse parser. The muted "*(Modified in Advanced — type here to reset)*" with no popup is also the right pattern (silent-but-visible beats modal). The pitfalls are all in the unspecified parts:

**P1 — What gets mutated.** The proposal says "compiles into the active preset's Advanced boxes". If that means *persisting into `user_presets.json`*, then every Quick Filter experiment rewrites a saved recipe, and the recipe the user saved last month is gone after a casual trial. Recommended contract:

- Compiling produces a **pending session edit** on top of the active preset; the preset file only changes on an explicit Save.
- The panel header shows the base preset name with a dirty dot: `Comic ● (modified)`.
- "Reset to preset" reverts to the saved boxes; "Save" persists. This also matches the existing preset-first philosophy rather than fighting it.

**P2 — What "clean RegEx" means per box.** A goal like "Kyouka UB animations" is not one box; it is at minimum `manifest_filter` (which root/manifests: `unit`? `m`?), `cdn_path_filter` (`m/` vs `a/unit/…`), and `file_filter` (`cutin_…<unit-derived-id>…`). The plan should include a small table: Quick Filter field → advanced box(es) → semantics — and state that the compiler **always sets `literal=false` and fills `file_filter` with an escaped, alternation-capped pattern**. Note that `AliasCatalog` already caps expansions (`MAX_ALIAS_EXPANSIONS`); reuse that constant here, and surface truncation in the preview ("showing 12 of 38 resolved variants") rather than silently clipping the RegEx.

**P3 — Reset semantics.** "Type here to reset" implies overwriting Advanced edits. Make the *first* Simple keystroke after a modification non-destructive in effect but explicit in UI: the muted indicator stays until the user either presses a small `Apply` (compile) or keeps typing past a debounce, and the pre-overwrite Advanced text is recoverable (one level of undo in-session is enough — no persistence machinery needed).

**P4 — Interaction with capability profiles.** The compiler must be a no-op (drawer hidden/disabled) under Delta and CDB profiles, and must interact correctly with the Explorer-handoff path that clears the preset selection. A state machine sketch (Idle → Editing → Compiled → ModifiedInAdvanced → Recompiled…) with the transitions triggered by: preset switch, Explorer handoff, busy download, Simple edit, Advanced edit — would cost an hour and prevent a class of bugs. Given the repo's test discipline, this state machine should be a unit-testable pure function, not Tkinter callbacks.

**P5 — Latency.** Alias resolution loads units from `master.db` (bounded at 5000, `alias_catalog.py:834`). Live feedback in the Quick Filter must reuse the Explorer's debounce pattern (`explorer_tab.py:1192` `schedule_filter`) and run off the UI thread; the Metadata tab already shows what a slow synchronous resolve feels like.

**P6 — One resolver, three surfaces.** After this change, alias resolution is user-facing in Explorer search, Metadata search, and Download Quick Filter. Drift between three call sites is the classic failure. Extract/keep a single `AliasCatalog.resolve()` entry point and one shared banner/preview widget (the `metadata_footer.py` alias banner is a good base), and require all three surfaces to render the same `AliasResolution`.

### 3.4 Glossary "Search Aliases" (item 4) — cheap and worth it

The Glossary tab is small (`glossary.py`, 335 lines) and this addition is low-risk. Three refinements:

- Separate **read-only dev codenames** (data, evidence-labeled) from **editable user aliases** (the existing user file with its lock/atomic-write machinery) at the *data-model* level, not just visually — two lists from two sources, so "Reload Aliases" can never clobber shipped codenames.
- `Reload Aliases` must rebuild the in-memory `AliasCatalog` phrase maps for all consumers (Explorer banner, Metadata, Quick Filter), not just the Glossary view. `refresh_units` exists; extend the same idea to a catalog-wide refresh and add a test that a user alias added in the Glossary is resolvable in Explorer without restart.
- Add a "used by" hint per alias ("resolves in Explorer search, Download Quick Filter, Metadata DB") so users learn the system has one brain.

---

## 4. Redundancy / journey audit (what the proposal doesn't say)

| # | Finding | Severity | Note |
|---|---|---|---|
| R1 | **Free-text composite parsing is the weak core.** "kyouka ub" requires a token-cross-product resolver that today doesn't exist; the existing splitter handles only seasonal variants. bolting feature-token splitting onto `_split_composite_query` invites ambiguity ("ub" appears inside filenames, unit names, and glossary codes). | High | Fix: structured Quick Filter (§5) makes composites a UI concern, not a parsing concern. Free text can stay *supported* (same two-axis resolution) but must not be the only path. |
| R2 | **Three alias surfaces, no shared preview.** Explorer banner, Metadata alias banner, and (new) Quick Filter feedback will drift. | Medium | One widget/one resolver (P6). |
| R3 | **Queue-vs-filter ambiguity after Explorer handoff.** | High | §3.2 item 1. |
| R4 | **"kyouka cg" has no well-defined CDN target.** CG/art for a character lives under event roots (`a/hatsune/<code>/…`) and profile assets; without the event codename linkage the goal is unanswerable, and with it the result can be enormous. | Medium | Define "CG" as an asset-kind chip that resolves via *event* aliases + profile prefixes, and always show the file count before download. Consider a per-chip expected-size warning threshold reusing the existing large-batch confirm. |
| R5 | **Event alias provenance.** | High | §3.1; keep Candidate-vs-verified evidence levels visible. |
| R6 | **Preset mutation semantics** (P1) — silently persisting compiled RegEx into user presets is the most likely way to lose user trust in one session. | High | §3.3 P1. |
| R7 | **ID domain confusion** for the "ID" Quick Filter field. | Low | Decode-and-label via `decode_unit_id`/`decode_story_id`. |
| R8 | **The `▸ Advanced` drawer hides Flatten/Prefix** — these are output-layout options, not filters, and they already have wiring (`gui.py:3680`). Burying an *output* control inside a *filter* drawer is a category error users will feel when their extracted files come out nested. | Low | Keep Flatten/Prefix visible near the output-directory row, outside the drawer. |

---

## 5. Recommended stronger shape for the Quick Filter

Replace "default Quick Filter (Character / Event / ID) with live alias feedback" with a **structured two-axis picker**:

```
[ Who ]  Kyouka ▾ (resolved: unit_id 100101, ★1–6 variants; 2 seasonal variants)   ← alias autocomplete + inline disambiguation
[ What ] (UB) (Cutscene) (CG) (Spine) (Voice) (BGM) (Story text)                    ← asset-kind chips, multi-select
[ Scope ] All events ▾  (or: pick a resolved event)                                 ← only for event-scoped kinds
─────────────────────────────────────────────
Preview: 34 files · ~180 MB   [Open in Explorer]  [Compile → Advanced ▸]  [Add to Queue]
```

Why this beats pure free text:

- The resolver's job shrinks from "parse a sentence" to "resolve one Who token", which `AliasCatalog` already does well and testably.
- The What-axis → manifest/path/file-box mapping is a static, documented table (P2) — deterministic, testable, and it makes the compiled Advanced RegEx *predictable*, which is what makes the muted "Modified in Advanced" state honest.
- "Open in Explorer" gives the reverse bridge (trust: users see the exact files before bytes move) and reuses the handoff path instead of adding a new download trigger.
- Free text remains a fallback: typing "kyouka ub" in the Who box can auto-select the UB chip once the two-axis resolver exists — but it is sugar on top of structure, not the foundation.

Additionally, consider implementing this as **parameterized template presets** ("Character pack", "Event pack") rather than a new UI subsystem: the Quick Filter instantiates a template into the pending-preset fields (§3.3 P1), the existing capability-profile and conversion plumbing is reused untouched, and the sync problem collapses to "fill the boxes once, then the user owns them." That is materially less machinery than a live compiler and matches the repo's preset-first design.

---

## 6. Suggested acceptance checks for the implementation plan

1. Resolver: unit tests for `kyouka ub`, `kyouka cg`, `★6 kyouka`, `summer kyouka`, `9000xxx` bond-story decode-and-label, ambiguous-event disambiguation (two events sharing a name), and truncation at `MAX_ALIAS_EXPANSIONS`.
2. Sync state machine: pure-function tests for every transition in P4, including preset switch mid-edit, Explorer handoff mid-edit, and busy-download lockout.
3. Compile table: test that each What-chip produces the exact documented box contents (`manifest_filter`, `cdn_path_filter`, `file_filter`, `literal=false`), and that repeated compiles are idempotent.
4. Provenance: every event alias entry carries an evidence level; a test asserts no unverified codename is used to auto-build a download filter without a preview confirmation.
5. Queue separation: test that Explorer handoff + Quick Filter edit + download produces the intended behavior for both counts (R3) and that failed items remain visible/retryable.
6. Glossary reload: user alias added via Glossary is resolvable in Explorer and Quick Filter without app restart (R2/P6).
7. No behavior regression: existing handoff CDB isolation (G-07) and "failed conversion must not destroy valid raw asset" tests still pass; version bump to `1.0.113` per the versioning rule with `src/__init__.py`, README header, and `LEDGER.md` preamble updated in the same PR.

---

## 7. Bottom line

- **Keep:** items 1, 2, 4 as scoped; the one-way sync decision; the muted modified indicator.
- **Change before planning:** make the Quick Filter structured (Who × What chips) instead of free-text-first; define compile targets per box in a documented table; compile into a *pending session edit*, never silently into `user_presets.json`.
- **De-risk:** event codename provenance (evidence-labeled shipped catalog, not inferred), queue-vs-filter separation after Explorer handoff, and a single shared alias resolver/preview across the three surfaces.
- **Don't build:** reverse parsing, a second Explorer-like mode, or a popup on the modified state.
