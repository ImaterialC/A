# Mimi Worker Protocol v2, Pack Sizing & Loop Redesign Plan

- **Date:** 2026-12-21
- **Baseline Repo:** `ImaterialC/Leave-it-to-Mimi` `main` @ `4c94e4be6dedd84dc7d1cbe3fa22119130181c57`
- **Working-Tree Note:** Local `D:\Leave-it-to-Mimi` currently has uncommitted working-tree edits on top of `4c94e4b` (newline stripping `rhs_newline_strip_fields` / `source_table` / `strip_rhs_newlines`, `const_value`, `tests/test_production_improvements.py`). This redesign explicitly accounts for and complements those edits.
- **Empirical Evidence:** Live 710-entry Agent job `D:\Mimi\jobs\20261220T225616Z_5b34fe40ef3d\w01` (55 packs, 677 ordinary + 33 skill_effects entries, 24,851 JP chars, 710 completed checkpoints).
- **Status:** Architecture Proposal & Implementation Plan — awaiting owner decisions before editing `Leave-it-to-Mimi`.

---

## 1. Empirical Root-Cause Audit (710-Entry Live Job)

Measuring the actual frozen packs and saved results in `D:\Mimi\jobs\20261220T225616Z_5b34fe40ef3d\w01` reveals **five compounding multipliers** behind token bloat and high turn counts:

### 1.1 Measured Baseline Breakdown

| Metric (710-entry job: 677 ordinary + 33 skill_effects) | Measured Baseline | Share / Impact |
| --- | ---: | --- |
| Total packs / agent loop iterations | **55 packs** | Min 1, median 12, max 25 entries/pack; **10 packs ≤ 5 entries**, **21 packs ≤ 10 entries** |
| Worker commands executed | **~110 calls** (55 `save-pack` + 55 `next-pack` + `jq`) | 56–111 turns; quadratic `O(T²)` conversation context growth |
| `next-pack` stdout (minified JSON) | **241,253 B** | Max pack **18,055 B** (exceeds `fastsh` 16 KB cap) |
| `next-pack \| jq '.'` stdout (actual Agent log) | **324,934 B** | **+34.7% pure whitespace bloat** caused by single-line minified JSON |
| `_out.json` output payload (actual saved EN) | **135,428 B** | High-cost LLM output tokens |
| Raw 64-hex `entry_id` chars (IN + OUT combined) | **86,656 B** | Random hex tokenizes at ~0.6–0.75 tok/char → **~50k–60k tokens purely for hashes** (~2× the JP source text!) |
| Intra-pack `context_only` duplication (ordinary) | **27,821 B** | **232 sibling copies** of JP strings that are **already in the same pack** |
| Repeated `field_path` metadata (ordinary) | **18,929 B** | `"field_path":"description"` repeated **539 / 677** times |
| Skill `actions` raw JSON (33 skills) | **27,572 B** | **52.7%** of total skill wire bytes (52,272 B for only 6,768 B of JP popup text) |
| Cumulative quadratic context (`∑ prefix` over 55 turns) | **~12.32 MB** | Dominant real-world billing & compaction driver |

### 1.2 Why There Were 55 Tiny Packs for Only 10 Characters

Per-character totals in the live job show every character's entire ordinary corpus is only **52–89 entries (~1,850–2,560 JP chars)**, yet each character was shattered into **4–6 separate packs**:

- `Hiyori_100101` (89 entries, 2,559 JP chars): `Character` (9) + `Skills` (20) + `UniqueEquipment` (2) + `HomeScreen` (17) + `GuildHouse p01` (25) + `GuildHouse p02` (16) = **6 packs**!
- Root causes:
  1. `config/default_config.json` sets `agent_preset = "precision"` → `SplitConfig(25, 2500, 60)`, which artificially splits `GuildHouse` (41 short lines, 1,034 JP chars) into `25 + 16`.
  2. `splitter.py` partitions strictly by `(category, unit_id, grp_label)`, producing permanent 2-entry `UniqueEquipment` packs and 2–9 entry `Character` packs.
  3. `workflow.py` sets `SKILL_PACK_DEFAULT_SIZE = 8` with no tail absorption, producing a 1-entry tail pack (`skills_units_p05`: 1 entry, 33 JP chars).
  4. `worker.py` serves strictly **1 pack per `next-pack` call** and requires separate `save-pack` and `next-pack` invocations.

### 1.3 Additional Flaws Found in Existing Code

1. **`auto_flow.py` budgets sessions by pack count (`DEFAULT_AUTO_BATCH_PACKS["agent"] = 4`), not entries or JP chars.**
   - With tiny 2-entry `UniqueEquipment` and 8-entry `Character` packs, 4 packs yields only ~30 entries (leaving a character half-finished). Raising pack size without changing `auto_flow.py` silently multiplies session size by 3–5×.
2. **Uncommitted `source_table` + `strip_rhs_newlines` edits will worsen per-entry bloat if not hoisted.**
   - `manifest.py:project_packet()` now attaches `"source_table":"room_unit_comments","strip_rhs_newlines":true` to every matching entry (+60 B/entry × 25 = +1.5 KB/pack). Hoisting `(source_table, field_path, strip_rhs_newlines)` to the section header absorbs this at **0 B/entry**.
3. **`project_packet()` duplicates intra-pack `context_only` while discarding `sibling_en`.**
   - `manifest.py:232-239` copies up to 3 *same-pack* siblings into `context_only` (legacy behavior for 1-entry `next`), wasting 27.8 KB in pack mode, while `splitter.py:663`'s already-translated `sibling_en` (useful when translating a skill's description whose name was already translated earlier) is never projected.
4. **`PROMPT.txt` (2,246 B) and `README_WORKER.md` (1,634 B) duplicate ~70% of the same rules**, and `PROMPT.txt` embeds full quoted Windows paths (`py -3.12 "D:\Mimi\jobs\...\w01\worker.py"`), causing Agents to repeat 80+ char paths in every shell command even when `cwd` is already `w01/`.

---

## 2. Core Architectural Decision: Decouple Binding Workpacks from Agent Turn Windows

### Alternative Approaches Evaluated

| Approach | Pros | Cons / Risks | Verdict |
| --- | --- | --- | --- |
| **A. Merge cross-category entries inside `splitter.py`** | Fewer `.workpack.json` files; benefits ZIP/GitHub too. | **High blast radius:** breaks single `workpacks.category` column in SQLite, `format_workpack_id()`, `--category` reuse filter, `WorkpackBindingRecord`, `importer.py`, `v3_batching.py`, and dozens of binding tests. Mixes heterogeneous newline-strip and category semantics inside one binding hash. | **Reject** for cross-category merging. Keep `splitter.py` category-homogeneous, only raise its per-category ceilings. |
| **B. Worker-Side Multi-Pack Turn Windowing in `worker.py` + Higher Splitter Ceilings** | **Zero** changes to `binding.py`, SQLite schema, `importer.py`, `collector.py`, `agent_job.observe()`, `zip_bundle.py`, or `github.py`. Captures **100%** of cross-category grouping gains for Agent mode while keeping per-entry cryptographic checkpoints intact! | Only applies to Agent mode (ZIP/GitHub still see category-homogeneous packs — though raising splitter ceilings helps them too). | **Recommended.** Cleanest separation of storage/binding vs. LLM delivery. |

### Why Option B Preserves 100% Binding & Anti-Drift Safety

In Agent mode, `worker.py` already writes **individual per-entry checkpoints** (`results/<sha256([workpack_id, entry_id])>.json`), each carrying its full `{assignment_id, workpack_id, binding_sha256, packet_sha256, entry_id, en|hold}`. Both `agent_job.observe()` and `collector.collect()` reconstruct per-workpack responses from `results/` — they are completely agnostic to whether the Agent translated 1 pack per turn or 4 small packs of the same character in one turn window.

---

## 3. Redesign Specification (4 Orthogonal Pillars)

### Pillar 1: Deterministic Multi-Pack Turn Windows + Ephemeral Slot IDs (`1..N` + `batch` Token)

#### Window Formation Algorithm (in `worker.py`)
Given the ordered list of packs in `ASSIGNMENT.json` and the current `saved_by_eid` set, `worker.py` deterministically builds the next **Turn Window** starting at the first pending entry:

1. **Hard Compatibility Boundaries (never cross within a single window):**
   - `pack_type` must match (`ordinary` vs `skill_effects` never mix in one turn).
   - `speaker_guidance` (v2 voice profile) must match identically.
   - **Unit boundary (recommended default):** Keep consecutive packs of the **same character (`unit_id` / unit stem)** together, and do not mix two different named characters in the same turn (prevents subtle character-voice bleed on HomeScreen/GuildHouse dialogue). *(Non-unit/shared categories like `Caravan`, `Items`, `UI` may still pack consecutive small packs up to budget.)*
2. **Window Budgets (tuned for peak LLM attention & zero tool truncation):**
   - **Ordinary window:** `max_entries = 60`, `max_jp_chars = 3,500`, `max_wire_bytes = 12,000`, `max_merged_glossary = 60`.
   - **Skill-effects window:** `max_entries = 12`, `max_jp_chars = 2,500`, `max_wire_bytes = 12,000`, `max_merged_glossary = 60`.
   - Always admits at least the first pending pack's remaining entries (if a single oversized pack ever exceeds `max_entries` or `max_wire_bytes`, `worker.py` can cleanly slice that pack into sub-pack chunks on entry boundaries because checkpoints are per-entry!).
3. **Deterministic Slot Mapping & Anti-Stale `batch` Token:**
   - The window's ordered items `[(spec_1, eid_1), ..., (spec_N, eid_N)]` are numbered **`1..N`** on the wire.
   - `batch_token = sha256(encode([[spec["workpack_id"], eid] for spec, eid in window]))[:8]`.
   - `worker.py` maps each submitted index `i ∈ 1..N` deterministically back to its true `(spec, packet, entry, 64-hex entry_id, binding_sha256, packet_sha256)`.
   - **Zero hash copying by the LLM:** Eliminates ~50k–60k hex-hash tokens AND eliminates hash-typo failures, while `batch_token` guarantees stale `_out.json` files can never bind to the wrong window.
4. **Idempotent Retry & Conflict Protection:**
   - On successful commit, `.worker.counts.json` (already in `_PROTECTED_JOB_FILES`) records `last_batch = {"token": batch_token, "items": [[wid, eid], ...], "payload_sha": sha256(canonical_answers)}`.
   - If a tool call times out after commit and the Agent retries the exact same `_out.json`, `worker.py` verifies `token == last_batch["token"]` and `payload_sha` matches → returns `OK already_saved=N` + the next window. If the content differs → fails closed with `Conflicting saved result`.
   - If `reopen-hold` removes a checkpoint file, the `.worker.counts.json` directory fingerprint invalidates automatically and the reopened entry deterministically re-enters the next window.
5. **100% Preserved Built-In Self-Audit:**
   - Every item `#i` runs `check_checkpoint()` against **its own owning pack's** `glossary`, `rhs_newline_strip_fields`, `compile_meta`, `placeholders`, `tags`, `adaptive_newlines`, `JP_CHAR`, `TL_NOTE_RE`, `XU003_RE`, and `detect_dummy_translation`.
   - `detect_batch_collapse` runs **both** per-pack (for packs with ≥ 3 non-held entries) **and** across the whole window (catches sabotage spanning multiple 2-entry packs!).
   - `.NET` regex batch verification runs once across all skill items in the window.
   - Error reporting names **both** the local slot index and short ID: `item #14 (a3f9c12e): Preserve placeholders (expected ['{0}'], got [])`.

---

### Pillar 2: Wire Format v2 (Zero-`jq` Readable Input + Unified Compact JSON Output)

#### Input Wire Format: Compact Structured Text (Default for `next` / `step`)

Designed to be **instantly readable without `jq`**, escape-safe against prompt injection, and minimal in tokens:

**Ordinary Window Example:**
```text
BATCH a1b2c3d4 | type=ordinary | items=48 | saved=0 held=0 rem=710
GLOSSARY: ヒヨリ=Hiyori | トゥインクルウィッシュ=Twinkle Wish | 騎士くん=Kishi-kun (!Knight-kun)
--- character_Hiyori_100101 (9) ---
1 [unit_name]: 春咲 ひより
2 [bg_name]: ランドソル ギルドハウス
3 [comment|1line]: いつも元気いっぱいな獣人族の少女。\n困っている人を見ると放っておけない性格。
...
--- uniqueequipment_Hiyori_100101 (2, field=description) ---
30 [name]: 肉球グローブ
31: ひよりが愛用している肉球型のグローブ。
--- homescreen_Hiyori_100101 (17, field=description) ---
32: あっ、騎士くん！\n今日もいい天気だねー！
33: ギルドのみんなと、\nこれからお出かけなんだー♪
```

**Skill-Effects Window Example:**
```text
BATCH f9e8d7c6 | type=skill_effects | items=12 | saved=677 held=0 rem=33
--- skills_units (12) ---
[1] Akari / union_burst | ph={1},{2}
  name: スイートデビルエール
  desc: 味方全体の魔法攻撃力を中アップ、ＨＰ吸収を小アップさせる。
  jp: 味方全体の魔法攻撃力を{1}アップ味方全体のＨＰ吸収を{2}アップ
  act: s1 t10 dur=18s rng=2160 det=30,1 val=v1:1,v2:8.5,v3:8.5 | s2 t10 dur=18s rng=2160 det=90,1 val=v1:1,v2:1 | s3 h t26 rng=2160 det=100600101,2 val=v1:13,v2:9.5,v3:9.5,v4:8.5,v5:8.5 | s4 h t26 dep=s3 rng=2160 det=100600102,2 val=v1:13,v2:1.12,v4:1 | s5 h t28 det=1211,100600103 val=v2:1
```

**Key Input Rules & Safety Details:**
- **Strict 1-line-per-entry escaping (ordinary):** Every `jp` escapes `\` → `\\` and `\n` → literal `\n` (just like XUnity `.txt`). This (a) prevents untrusted JP text from spoofing `--- ` headers or `N: ` item lines, and (b) makes explicit `\n` line breaks visually unambiguous!
- **Section-level field hoisting:** Compute dominant `(source_table, field_path, strip_rhs_newlines)` per pack section; print once in `--- <short_pack> (N, field=description[, 1line]) ---` and only emit `[...]` bracket overrides on entries that differ, or have `ph=...`, `tags=...`, `1line`, or `repair`.
- **Zero intra-pack `context_only` duplication:** Omit `context_only` whenever the referenced sibling is already present in the same displayed window (keeps `context_only` in legacy single-entry `next-entry` / when a sibling is outside the window; also allows compact `ctx:` hint if `sibling_en` is projected later).
- **Merged window-level `GLOSSARY:`:** Deduplicated across all packs in the window; shows `jp=en (!avoid1/avoid2)` and optional `[note]` only if non-empty.
- **Speaker guidance (v2):** Emitted once at window top (`SPEAKER: ...`) when present.
- **Skill `actions` compaction:** Collapses verbose multi-line JSON dicts into one compact pipe-delimited `act:` line per skill and drops redundant `actions[].jp` substrings already present in `jp_popup`. *(Optional Phase 2 optimization: benchmark dropping raw scaling `values` on visible actions with `{k}` placeholders to save an extra ~15% and discourage hardcoding scaling numbers — NOT enabled until verified on complex conditional skills.)*
- **Escaping for `skill_effects`:** `name`, `desc`, `jp` also escape literal newlines to `\n` so multi-line popups cannot break block boundaries.

#### Output Wire Format: Unified Compact JSON Map (`_out.json`)

```json
{
  "batch": "a1b2c3d4",
  "t": {
    "1": "Hiyori Harusaki",
    "2": "Landosol Guildhouse",
    "32": "Oh, Kishi-kun!\nNice weather today, huh!"
  },
  "hold": {
    "33": "Ambiguous referent"
  }
}
```
*(Omit `"hold"` when empty. Identical schema for BOTH `ordinary` and `skill_effects`!)*

#### Why Compact JSON Map Beats TSV / Plain-Text Output (Criticism & Trade-off)

| Output Format | 710-Entry Output Bytes | Savings vs Baseline (135,428 B) | Parse Reliability & Failure Modes |
| --- | ---: | ---: | --- |
| Baseline `[{"entry_id":"<64hex>","en":"..."}]` | 135,428 B | 0% | Hash typo risk (~45k hex tokens). Separate `entry_id` vs `id` keys. |
| **JSON Map `{"batch":"...","t":{"1":"..."}}` (Recommended)** | **70,890 B** | **-47.7% bytes (~58–62% tokens)** | **Highest.** LLMs handle JSON string escaping (`\"`, `\n`, `►`, multi-line skill bullets) near-flawlessly; `decode()` enforces unique keys & UTF-8 strictly. |
| JSON Pairs `{"batch":"...","t":[[1,"..."]]}` | 67,190 B | -50.4% bytes | High, but doesn't get free JSON duplicate-key rejection (must check in code); slightly less readable when editing a single entry by key. |
| TSV `1\t...` | 64,240 B | -52.6% bytes | **Fragile.** Models confuse spaces vs tabs, emit unescaped newlines inside multi-line `skill_effects` bullets, or collide with `HOLD:` prefixes. **One parse retry wipes out the 4% byte advantage 10× over.** |

**Verdict:** Choose **Compact JSON Map** — never trade parse reliability for 4% fewer bytes.

---

### Pillar 3: Fused Worker Loop (`step`) & Zero-Ceremony Prompt

#### New CLI Commands on `worker.py` (Backward-Compatible!)

| Command | Behavior |
| --- | --- |
| `py -3.12 worker.py next` *(or `batch`)* | Prints the current Turn Window in compact structured text (or `STATUS: Ready for collection` / `Needs clarification`). Add `--json` for structured JSON inspection/tests. |
| `py -3.12 worker.py step _out.json` *(also accepts `--file _out.json` or stdin `-`)* | **Single atomic process & lock:** validates `_out.json` (full self-audit + `.NET` regex check) → writes per-entry checkpoints → updates `.worker.counts.json` → prints `OK confirmed=N held=H` **followed immediately by the next Turn Window** (or terminal `STATUS:` line)! |
| Legacy `next-pack`, `save-pack`, `save`, `responses` | **Kept 100% intact** for backward compatibility with existing tests, ZIP mode (`check_bundle.py responses`), and any in-flight jobs. *(Note: `next` previously returned 1 entry in JSON — to preserve 100% backward compatibility with existing `worker.py next` tests, name the new commands **`batch`** and **`step`**!)* |

> [!IMPORTANT]
> **Naming Guard for Zero Test Breakage:** Existing `test_m_ops_01_dispatch_collect.py` tests `worker.py next` (1-entry JSON), `worker.py save`, `worker.py next-pack`, and `worker.py save-pack`. Naming the new v2 commands **`worker.py batch`** (fetch current window) and **`worker.py step <file>`** (save current window + emit next window) keeps **100% of legacy commands and tests untouched** while giving v2 Agents an ultra-clean 2-verb loop!

#### Error-Retry Trade-Off: Atomic Batch vs. Partial Commit

When translating a 60-entry window and 1 entry (`#47`) fails self-audit:
- **Atomic batch (Recommended default):** Write 0 entries, exit 5, print up to 5 errors (`item #47 (a3f9c12e): ...`). Instruct the Agent in `PROMPT.txt`: *"On error, edit ONLY the failing key(s) in `_out.json` (never rewrite the whole file) and re-run `py -3.12 worker.py step _out.json`."*
  - *Why atomic wins:* Simple, idempotent, zero token-mismatch surprises when the Agent uses `edit_file` on `_out.json` (~40 output tokens for a 1-line fix!).
  - *Optional enhancement:* If an Agent lacks `edit_file`, we can add `--allow-partial` later, but atomic + targeted edit is vastly cleaner and avoids state-machine bugs.

#### Zero-Ceremony `PROMPT.txt` + Deduplicated `README_WORKER.md`

- Instruct Agent to `cd` into `<job_dir>` once (or use it as `cwd`) and run short relative commands:
  - `py -3.12 worker.py batch`
  - `py -3.12 worker.py step _out.json`
- Move detailed translation & skill formatting rules exclusively into `README_WORKER.md` (verified by `rules_sha256`); cut `PROMPT.txt` to ~14 crisp lines (mode guard, job folder, 4-step loop, `edit_file` retry rule, `auto-collect-apply` final command, stop conditions). Eliminates ~250 duplicated tokens and prevents rule drift between the two files.

---

### Pillar 4: Pack Sizing, Skill Tail-Absorption & `auto_flow.py` Budget Fix

1. **`src/mimi/ops/capacity.py`:**
   - Keep `"precision"`, `"standard"`, and `"bulk-zip"` intact (backward compatibility).
   - Add `"agent-v2"` (or switch default `OpsConfig.agent_preset` from `"precision"` to `"standard"`, which is `SplitConfig(50, 4500, 60)` — or add `"agent"` preset `SplitConfig(60, 4500, 60)`).
   - *Immediate impact:* `GuildHouse` (41 entries, 1,034 JP chars) stays **1 pack** instead of splitting `25 + 16`; Hiyori's 6 packs drop to 5 packs, which form **2 ultra-cohesive turns** (`Character + Skills + UE + HomeScreen` = 48 entries; `GuildHouse` = 41 entries).
2. **`src/mimi/skill/workflow.py`:**
   - Raise `SKILL_PACK_DEFAULT_SIZE` from `8` → `12` (keep `SKILL_PACK_MAX_JP_CHARS = 3500`, or raise to `4000`).
   - Add **tail-chunk absorption**: if the last chunk has `≤ 2` items and appending it to the previous chunk stays within `pack_size + 2` and `max_jp_chars * 1.25` (and same shared/unit kind), absorb it instead of emitting a 1-entry tail pack like `skills_units_p05`.
3. **`src/mimi/ops/auto_flow.py`:**
   - **Criticism of current design:** `DEFAULT_AUTO_BATCH_PACKS["agent"] = 4` budgets sessions by pack count, which breaks whenever pack size changes and regularly cuts a single character in half (`Character` + `Skills` + `UE`, leaving `HomeScreen` and `GuildHouse` behind).
   - **Fix:** For `auto_start(..., mode="agent")` when `max_packs` is NOT explicitly passed, budget by **target entries** (e.g., `DEFAULT_AGENT_TARGET_ENTRIES = 250` or `300`, ~3–4 complete characters, plus all paired `skill_effects` for those exact characters!), while preserving explicit `--max-packs N` override and `ops.auto_batch_packs` config compatibility!

---

## 4. Verified Quantitative Projections (710-Entry Live Job)

Simulated directly on `D:\Mimi\jobs\20261220T225616Z_5b34fe40ef3d\w01` using all 710 real Japanese inputs and real saved English outputs:

| Configuration | Turns / Windows | Wire Input Bytes | Max 1-Turn Stdout | Wire Output Bytes (`_out.json`) | Cumulative Context (`∑ prefix`) | Reduction vs Baseline |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Baseline (actual run: 55 packs, `jq`, 64-hex)** | **55** *(~110 cmds)* | 324,934 B *(241 KB min)* | **33,641 B** *(triggers truncation)* | 135,428 B | **12.32 MB** | — |
| **Wire v2 only (55 packs, no windowing)** | 55 *(56 cmds)* | 109,467 B | 11,430 B | 70,890 B | ~5.05 MB | -66% in, -48% out, -59% cum |
| **Conservative (`50e / 3000c / 12KB`, unit-bound)** | **24** *(25 cmds)* | 105,937 B | **10,357 B** | 71,020 B | **2.36 MB** | **-56% turns, -80.9% cum** |
| **Balanced (`60e / 3500c / 12KB`, unit-bound) ★** | **19** *(20 cmds)* | **105,429 B** | **10,357 B** | **70,890 B** | **1.76 MB** | **-65% turns, -67.6% in, -47.7% out (~60% out tok), -85.7% cum** |
| **Full-Unit (`90e / 4500c / 12KB`, unit-bound)** | **14** *(15 cmds)* | 104,920 B | 10,357 B | 70,760 B | **1.51 MB** | -75% turns, -87.7% cum *(higher long-output fatigue risk)* |
| **Cross-Unit (`60e / 3500c / 12KB`, cross-unit)** | **17** *(18 cmds)* | 105,283 B | 10,357 B | 70,838 B | **1.64 MB** | -69% turns, -86.7% cum *(mixes 2 characters' voices)* |

### Quality vs. Aggressiveness Assessment

- **Why `Balanced (60e / 3500c / 12KB, unit-bound)` is the sweet spot (★):**
  - Moving from `60e` → `90e` saves only 5 more turns (19 → 14) and only 2% more cumulative context (-85.7% → -87.7%), while pushing single-turn output past 80–90 entries where LLMs begin exhibiting long-output flattening and higher skip rates.
  - Keeping `unit-bound=True` costs only 2 turns vs cross-unit (19 → 17) while guaranteeing **character voice cohesion** (never mixing Hiyori and Yui in the same turn).
  - Max stdout stays at **10,357 B** across all 19 windows — **zero `fastsh` / terminal truncation**!

---

## 5. Criticisms & What We Deliberately Choose NOT to Do

1. **Do NOT drop JSON on the output side for TSV:** Saves only ~4% bytes while introducing tab/newline/multiline-skill parse fragility.
2. **Do NOT silently drop `skill_effects` `actions[].values` / `hidden` slots in v1 of this redesign:** Compacting them into 1-line `act:` already saves ~55% with zero information loss. Dropping raw scaling `values` on `{k}` actions should be a separate A/B-evaluated follow-up on tricky conditional skills.
3. **Do NOT break `workpack` category homogeneity or `binding_sha256`:** Worker-side windowing gives all cross-category batching benefits without touching SQLite schema, bindings, `importer.py`, `collector.py`, `zip_bundle.py`, or `github.py`.
4. **Do NOT remove legacy `next-pack` / `save-pack` / `next` / `save`:** Keeping them avoids breaking existing tests and allows seamless fallback.
5. **Do NOT expose `worker.py` window state in a mutable JSON index file that could drift:** Compute windows deterministically from `(ASSIGNMENT.json, results/)` + 8-hex `batch` token, using `.worker.counts.json` solely as an O(1) cache + last-batch idempotency record.

---

## 6. Phased Implementation Plan

### Prerequisite
- Commit or settle the existing uncommitted working-tree edits in `D:\Leave-it-to-Mimi` (newline stripping / production improvements) first so the Worker Protocol v2 diff lands cleanly on top of a known commit.

### Slice 1 — Worker Protocol v2 (`protocol.py`, `agent_job.py`, `dashboard.py`)
1. `src/mimi/ops/protocol.py`:
   - Add deterministic window builder `_build_turn_window(root, job, saved_by_eid, ...)` with `(max_entries=60, max_jp_chars=3500, max_wire_bytes=12000, max_glossary=60)` for ordinary and `(12, 2500, 12000, 60)` for `skill_effects`, respecting `pack_type`, `speaker_guidance`, and unit boundaries (with sub-pack slicing fallback if a single pack exceeds budget).
   - Add compact structured text renderer `_render_window_text(...)` with section-level `(source_table, field_path, strip_rhs_newlines)` hoisting, strict 1-line `\n`/`\\` escaping, intra-pack `context_only` suppression, merged window glossary, and compact 1-line skill `act:` formatting.
   - Add `batch` (`--json` optional) and `step <file>` (`--file` or positional or stdin `-`) CLI commands.
   - Implement compact JSON map decoder (`{"batch":"<8hex>","t":{...},"hold":{...}}`) mapping `1..N` back to exact `(spec, packet, entry, 64-hex entry_id)`, running full per-entry `check_checkpoint`, per-pack + window-wide `detect_batch_collapse`, and `.NET` batch verification, writing exact cryptographic per-entry checkpoints, updating `.worker.counts.json` (with `last_batch` idempotency guard), and emitting `OK ...` + next window in one stdout response.
   - Update `AGENT_RULES`, `SKILL_AGENT_RULES`, `MIXED_AGENT_RULES` to document the v2 `batch` / `step` format cleanly.
2. `src/mimi/ops/agent_job.py` & `src/mimi/ops/dashboard.py`:
   - Update `agent_job.prompt()` to use relative `cwd` commands (`py -3.12 worker.py batch` / `py -3.12 worker.py step _out.json`), deduplicate rules already in `README_WORKER.md`, and instruct targeted `edit_file` fixes on error.

### Slice 2 — Pack Sizing & Session Budgeting (`capacity.py`, `workflow.py`, `auto_flow.py`, `config.py`)
1. `src/mimi/ops/capacity.py` & `config/default_config.json`:
   - Add `"agent"` preset (`SplitConfig(60, 4500, 60)`) or set default `agent_preset` to `"standard"` (50/4500/60) while keeping `"precision"`, `"standard"`, `"bulk-zip"` intact.
2. `src/mimi/skill/workflow.py`:
   - Raise `SKILL_PACK_DEFAULT_SIZE = 12` and add tail-chunk absorption (`≤ 2` items within `+25%` slack).
3. `src/mimi/ops/auto_flow.py`:
   - Switch default Agent `auto_start` budgeting from arbitrary pack count (`4` packs) to cohesive entry-target budgeting (e.g., ~250–300 ordinary entries + paired skills for those exact characters), keeping `--max-packs` as an explicit override.

### Slice 3 — Tests & Empirical Verification
- Unit & integration tests covering:
  - Multi-pack window formation (ordinary unit-bound, cross-category same-unit merge, `pack_type` isolation, `speaker_guidance` isolation, `max_wire_bytes` cap, sub-pack slicing, glossary dedup).
  - Compact wire escaping (literal `\n`, `\\`, injection strings like `\n--- fake\n99: inject`).
  - `step` end-to-end: valid submit → checkpoint integrity (`agent_job.observe()` + `collector.collect()` unchanged!), idempotent retry of same `_out.json`, conflicting retry rejection, stale `batch` token rejection, single-item error reporting (`item #i (short_id)`), `detect_batch_collapse` across multi-pack window, `.NET` skill regex verification, `reopen-hold` resume.
  - Full legacy command compatibility (`next`, `save`, `next-pack`, `save-pack`, `responses`).
- Replay smoke benchmark on a copy of the 710-entry job verifying exact byte/turn counts and 100% `agent_job.observe()` equivalence.

---

## 7. Decisions Needed from Owner Before Coding

1. **Window Size Default:** Confirm **Balanced (`60 entries / 3,500 JP chars / 12 KB`, unit-bound → 19 turns, -85.7% cumulative context)** vs. **Full-Unit (`90e / 4,500c`, 14 turns)** vs. **Cross-Unit (`60e`, 17 turns)**.
2. **Error Handling on `step`:** Confirm **Atomic batch + targeted `edit_file` retry** (recommended, simpler & idempotent) vs. **Partial commit on isolated entry errors**.
3. **`auto_start` Agent Session Budget:** Confirm switching default Agent `auto_start` from `4 packs` to **~250–300 ordinary entries (3–4 full characters) + their paired skills** (still overridable via `--max-packs`).
4. **Uncommitted Working Tree in `D:\Leave-it-to-Mimi`:** Should the existing uncommitted newline-strip / production-improvement edits be committed first before starting Worker Protocol v2 implementation?
