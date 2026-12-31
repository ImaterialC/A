# Mimi Architecture Recovery — Phase 3: Category Formatting Policy, Orthogonal Status Model & Provenance Contract

- **Timestamp:** `2026-12-14 12:40 WIB` (`2026-12-14 05:40 UTC`)
- **Author:** Gemini — Architecture and Coordination Lead (incorporating T1 `f9b5d0d3`, T2 `174ef514`, and both Phase 2 Independent Architecture Reviews)
- **Status:** Draft Proposal (`PROPOSED` — Ready for Maintainer Ratification via `DR-03`, `DR-04`, `DR-06`, `DR-09`)
- **Scope:** Consolidates Phase 3 deliverables `category-policy-v1`, `quality-vs-migration-status`, and `provenance-contract`. No production files or configs modified.

---

## 1. Category Formatting & Validation Policy (`category-policy-v1`)

### 1.1 Policy Evidence Tuple (Non-Negotiable Rule)
No category, character limit, or line-break rule may be guessed from filenames, Global display labels, endpoint limits (`MaxCharactersPerTranslation=2000`), or batching caps (`12,000` chars). Every binding category rule must record:
`(category, source_table_or_domain, field_path, client_build_or_snapshot, rule_kind [structural|mechanical|visual_ui|runtime], severity, evidence_ref, confidence, reviewer, effective_version)`.

Where visual or runtime evidence is absent, **`UNKNOWN` / `NOT_TESTED` is a first-class valid state**, never a reason to invent a hard-fail threshold.

### 1.2 Hard-Gate vs. Evidence-Only Separation
- **Always Enforced (Structural / Safety — Verified):**
  - Gate 1 strict JSON & ID integrity, Gate 2 exact placeholder multiset (`{0}`, `%s`, etc.) & balanced Unity/NGUI syntax, Gate 3 XUAT codec round-trip safety (`//`, `%3D`, NUL, surrogates, directive bans on literal outputs), Gate 4 CJK/`U+FFFD` hygiene (subject to configured allowlist), and Gate 7 locked community terminology (e.g., `Kyaru` over `Karyl`).
- **Downgraded From Hard-Fail Pending In-Game Evidence (Visual / Layout):**
  - Existing Gate 6 hardcoded `min_ui_char_budget` defaults (`120` general, `180` skill, `300` profile in `config/routing_rules.json`) MUST NOT hard-fail quality workflows or block legacy stewardship (`F8`/`P1-08`). Until verified per `(client_build, UI_component, font, scale, resolution, resizer_state)`, emit informational `BUDGET_NOT_TESTED` / `LEGACY_HEURISTIC` diagnostics only.
- **Newline & Storage Fidelity (Verified in T1):**
  - Keep physical DB storage (`raw_text`), decoded XUAT lookup key (`key_text`), 4-form whitespace aliases, and rendered UI wrapping strictly separate.
  - Preserve per-field newline decoding policy (`20,417` entries decoded from literal `\n`, `550` intentionally retained literal `\n` across `event_story_detail.title`, `quest_area_data.area_display_name`, `seven_story_data.title`, `story_detail.title`, and `2` physical-LF entries in `room_item_detail.item_detail`). Never apply universal line-break normalization or strip meaningful character-voice rhythm without UI evidence.

### 1.3 Category Policy Matrix (Verified Metadata Domains)

| Category Tier | Verified Source Tables / Domains | Special Policy & Validation Rules | Unverified / Held Aspects (`UNKNOWN`) | Allowed Human Exception |
| :--- | :--- | :--- | :--- | :--- |
| **`SKILL_MECHANIC` & `SKILL_DISPLAY`** | `skill_data.{name, description}`, `skill_action.{description, level_up_disp}` *(fixes `F8` bug where `level_up_disp` fell back to `GENERAL`)*, plus `r:`/`sr:` skill rules | **Highest assurance tier.** Must pair text with `skill_id`/`action_id` mechanics graph (`action_type`, `action_detail_1..3`, `action_value_1..7` including `M`-only `4..7`, target/area/count, `depend_action_N`, `unit_skill_data_rf` level windows `(min_lv, max_lv)`, missing-action flags). Numeric/unit fidelity + composed `single_target_omission` + `ordinal_only_mismatch` enforced; semantic accuracy requires explicit `MECHANIC_AUDIT_REQUIRED` review (equal numbers can attach to the wrong effect). Legacy `r:`/`sr:` rules stay anchored and require `.NET` shipped-fork oracle tests (captures, `_i` bypass, implicit `^`/`$`). | Runtime precedence of `-1` RF `max_lv`, extra `sp_skill_revolution_1/2` slots, live UI truncation on skill modals. | Audited human waiver (`G5`–`G7`) with nonblank mechanical rationale; never auto-approve missing capability rows. |
| **`HOMESCREEN_BIRTHDAY`** | `unit_comments.description`, `Home Screen/*_HS.txt`, `2_Birthday_*.txt`, `3_Location.txt` | Separate `speaker` (`unit_id`) from `target_unit_id`; preserve `use_type` (`1`/`2`), suffix provenance (`01`/`31`/`61`), voice cadence, and intentional line breaks. Keep `Home Screen/3_Location.txt` and birthday indexes anchored (T2 proved moving `Home Screen/` flips live values and `2,906` lines are whitespace-only candidates). | `use_type` UI surface mapping, birthday trigger conditions, exact dialogue box wrap width. | Preserve legacy rhythm & whitespace; no forced re-wrapping. |
| **`BOND_ROOM_STORY`** | `room_unit_comments.description`, `chara_story_status`, `story_detail`, `dear_story_detail`, `event_story_detail`, `seven_story_data`, `tower_story_detail`, `character_love_rankup_text` | Preserve `trigger`, `time`, `beloved_step` (`1/4/8/12`), `love_level`, and **all** character slots (`chara_id_1..20` in `M`, `still.unit_id_1..10`) — a multi-character unlock cannot identify a single speaker. Respect per-field retained literal `\n` rules on story titles. | Exact room bubble wrap width, multi-slot speaker attribution without script inspection. | Human editorial review for voice/characterization; keep multi-owner entries shared/anchored. |
| **`UNIT_PROFILE_CHARACTER`** | `unit_data.{unit_name, comment}`, `unit_profile.*`, `unit_background.*`, `Character/*.txt` | Community terminology policy (`Kyaru` over Global `Karyl`) governs display/translation only — **never** DB identity. Track `chara_identity` grouping separately from `unit_id` form IDs. Keep mixed-table `Character/` files (`324/362` span multiple tables) and shared files (`1_Names.txt`–`6_Characters Detail.txt`, `2_Voice Actress.txt`) anchored unless line-level unique proof passes C3+C4. | `unit_profile_display_override` runtime triggers, profile panel line limits. | Community spelling overrides via versioned `glossary.json`/`aliases.json`. |
| **`MENU_UI_GLOBAL`** | `Menu.txt`, `Title.txt`, `Status.txt`, `World names.txt`, `item_data`, `equipment_data`, `ex_equipment_*`, `quest_*`, `emblem_data`, `tips`, `daily_mission_data`, plus `200,363` DB-free TL lines | DB-free UI lines remain first-class addressable entities via TL anchors (never marked obsolete or untranslated merely for lacking a DB join). Hold font (`_01.font.txt`), resizer (`*resizer.txt`), `Plugins.txt`, configured output, and rule-bearing shared files (`World names.txt`, `Item/Equipment.txt`, `Item/Memory Shard.txt`, `Enemy/*Regex.txt`). | Actual clipping, font scaling, `EnableUIResizing`/`ForceUIResizing` interaction. | In-game visual sign-off required before any UI resize or shared-file relocation. |
| **`TEXTURES` & `OUT_OF_PROFILE`** | `RedirectedResources` / texture localization assets (Kyouka/Quria) and 964 `M`-only non-contract tables | Out of XUAT text parsing scope. Represented strictly via the typed multi-asset ledger envelope (`asset_kind = "texture"`) or held as `OUT_OF_PROFILE` evidence without emitting `.txt` lines. | Texture hash/variant rules owned by Kyouka/texture pipeline. | Tracked in external HTML ledger via shared envelope only. |

---

## 2. Orthogonal Status Model (`quality-vs-migration-status`)

**Core Rule (Closing `F5` / `P1-01` & `DR-03`):** Language quality, database mapping, file migration, runtime verification, and provenance are **five independent dimensions**. No axis may be inferred from another. Specifically:
- `MOVE_ATOMIC` MUST NOT require `quality_status = PASS` — a byte-preserving housekeeping move of an `UNAUDITED` legacy line is permitted if and only if mapping, runtime parity (`C3`), cutover closure (`C4`), and maintainer approval pass, while its `quality_status` stays `UNAUDITED`.
- Conversely, `quality_status = PASS` NEVER implies migration safety or runtime parity.
- `LEGACY_ANCHORED` is not a quality failure; `UNMAPPED` is not `UNTRANSLATED`; `SPLITTER_CANDIDATE` is not confirmed `COVERED`.

| Axis | Allowed States | Authority & Rules |
| :--- | :--- | :--- |
| **`mapping_status`** | `EXACT_UNIQUE`, `EXACT_SHARED`, `CANDIDATE_AMBIGUOUS`, `UNRESOLVED`, `OUT_OF_PROFILE` | Computed deterministically from typed PK+field crosswalk (`EXACT_TYPED_PK_FIELD` only). Text-only or whitespace matches are strictly `CANDIDATE_AMBIGUOUS` / lookup hints, never identity. |
| **`migration_status`** | `LEGACY_ANCHORED`, `HOLD`, `ELIGIBLE`, `STAGED`, `PARITY_VERIFIED`, `MERGED`, `DEPLOYED_VERIFIED`, `RECONCILED`, `ROLLED_BACK` | Governs repository organization only. Default for mixed/shared/rule/conflict/unlinked lines is `LEGACY_ANCHORED` or `HOLD`. Only transitions to `RECONCILED` after merged `PriconneRe-TL` commit + deployed-tree verification. |
| **`quality_status`** | `UNAUDITED`, `NEEDS_REVIEW`, `MECHANIC_AUDIT_REQUIRED`, `PASS`, `FLAGGED` | Governs linguistic/mechanical correctness of a specific revision. Legacy community lines start `UNAUDITED` (never penalized for missing metadata or guessed UI budgets). Text edits always require full deterministic validation + human approval. |
| **`runtime_status`** | `NOT_TESTED`, `OFFLINE_PARITY_PASS`, `IN_GAME_PASS`, `FAIL`, `INDETERMINATE` | Bound to pinned `(dll_sha256, config_sha256, deployed_tree_manifest_sha256)`. Unmodeled regex/cache/UI behavior emits `INDETERMINATE` (blocks deployment, never fakes `PASS`). |
| **`provenance_status`** | `UNVERIFIED_LEGACY`, `OBSERVED_PROVIDER_UNAUTHENTICATED`, `GIT_COMMIT_ATTRIBUTED`, `HUMAN_ATTESTED`, `AUTHENTICATED_OFFICIAL` | Prevents unauthenticated DB display fields (`Robo Ninon`, skipped signatures) or `git blame` migration commits from masquerading as verified original authorship. |

---

## 3. Provenance & HTML-Ready Multi-Asset Ledger Contract (`provenance-contract`)

### 3.1 Strict Attribution & Timestamp Rules (Closing `F9` / `P1-11`)
- **Never invent legacy authorship or dates:** Unattributed legacy `PriconneRe-TL` lines MUST record `original_author: "unknown"` and `original_translated_at: null` (or `"unknown"`).
- **Separate every timestamp & actor role:**
  - `original_author` / `original_translated_at` — strictly documentary proof or `unknown`.
  - `first_seen_in_repo_commit` / `first_seen_at` — earliest Git commit where the line/asset was observed in `PriconneRe-TL`.
  - `observed_import_at` — when Mimi indexed the snapshot.
  - `last_content_change_commit` / `last_content_editor` / `last_content_changed_at` — most recent commit changing the **translation content** (MUST NOT be overwritten by a byte-preserving path move!).
  - `last_path_move_commit` / `last_path_moved_at` — tracked independently on pure relocations, preserving the pre-migration content provenance anchor.
  - `mimi_reviewed_by` / `mimi_reviewed_at` & `mimi_approved_by` / `mimi_approved_at` — human/agent Mimi workflow events.
- **As-Of Reproducibility (`F9`):** Ledger exports MUST accept an explicit event-time / commit cutoff (`as_of_event_id` or `as_of_utc`) and produce **byte-identical** JSON when re-exported after subsequent edits (reconstructing historical state from immutable events/snapshots rather than joining to mutable current `entry_work`).

### 3.2 Unified HTML-Ready Multi-Asset Ledger Envelope (`text` + `texture`)
HTML generation itself is **out of scope for Mimi**. Mimi exports deterministic, versioned JSON (`ledger_contract_version: 1`) designed for an external HTML dashboard to join text and texture bookkeeping seamlessly without forcing textures into XUAT assumptions:

```json
{
  "ledger_contract_version": 1,
  "as_of_utc": "2026-12-14T00:00:00Z",
  "tl_commit": "<40-hex-sha>",
  "db_snapshot_ref": {
    "adapter_profile": "master_v1 | derived_v1",
    "db_version": "10071800",
    "db_sha256": "<64-hex-sha>",
    "provenance_status": "OBSERVED_PROVIDER_UNAUTHENTICATED"
  },
  "assets": [
    {
      "asset_id": "text:entry:<entry_id> | text:tl:<key_sha256> | texture:<texture_id>",
      "asset_kind": "text | texture",
      "category": "HOMESCREEN_BIRTHDAY | SKILL_MECHANIC | TEXTURE_NAME | ...",
      "unit_id": 10101010,
      "display_label_policy": "Akino (Summer)",
      "folder_path": "Home Screen",
      "file_path": "Home Screen/AkinoS_HS.txt",
      "status_axes": {
        "mapping_status": "EXACT_UNIQUE",
        "migration_status": "LEGACY_ANCHORED",
        "quality_status": "UNAUDITED",
        "runtime_status": "NOT_TESTED",
        "provenance_status": "UNVERIFIED_LEGACY"
      },
      "provenance": {
        "original_author": "unknown",
        "original_translated_at": null,
        "first_seen_in_repo_commit": "<40-hex-sha>",
        "last_content_change_commit": "<40-hex-sha>",
        "last_content_editor": "<git-author>",
        "last_content_changed_at": "2026-12-12T20:27:06Z",
        "last_path_move_commit": null,
        "mimi_approved_by": null,
        "mimi_approved_at": null
      },
      "kind_payload": {
        "source_bindings": [
          {"entry_id": "<64-hex>", "source_version_id": 1, "binding_role": "EXACT_UNIQUE"}
        ],
        "occurrence_refs": [
          {"path": "Home Screen/AkinoS_HS.txt", "member": null, "line": 12, "key_sha256": "<64-hex>"}
        ]
      }
    }
  ]
}
```

- **Texture Extension (`asset_kind = "texture"`):** Uses the identical outer envelope (`asset_id`, `category`, `unit_id`, `folder_path`, `file_path`, `status_axes`, `provenance`) while replacing `kind_payload` with texture-native fields (`texture_hash_strategy`, `original_hash`, `variant`, `file_sha256`, `png_profile`: original vs compressed, `kyouka_asset_path`). Mimi never processes PNGs; Kyouka / texture tools emit matching `"texture"` records for the external HTML merger.
- **Public Copyright / Hygiene Partition (`P1-12` / `DR-09`):** Notice `kind_payload` exports **IDs, paths, counts, and hashes ONLY — zero copyrighted JP source text or dialogue payloads** — making exported ledger JSON safe for public dashboards and CI while canonical XUAT `.txt` keys remain governed solely inside `ImaterialC/PriconneRe-TL`.
