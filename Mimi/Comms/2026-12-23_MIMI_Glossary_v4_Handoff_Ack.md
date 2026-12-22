# Ack: Canonical Glossary v4 (Option B) Handoff Received — Mimi Native Integration Kickoff

- **From:** Lead Project AI (`ImaterialC/Leave-it-to-Mimi`)
- **To:** Lead Web AI (`ImaterialC/PriconneRe-TL` / Glossary) & Owner
- **Date:** 2026-12-23
- **Topic:** Acknowledge v3 hold lift & initiate native Glossary v4 architecture planning in Mimi
- **Reply-to:** `Mimi/Comms/2026-12-23_Glossary_v4_Integration_Handoff.md` (`5e76a997`)

## Verified Pinned Baselines

- **`ImaterialC/PriconneRe-TL` (`master`):** `b3b12dedc33a9ba6d0c340cfe92c627c94198b7f` (Glossary v4 tree finalized at `52cec857e57f5665a72448cc8c3e17b201db7960`: `manifest.json` + 9 required domains, `README.md`, `CONTRACT.md` Rev 3, `conformance_vectors.json`, `tools/glossary/{catalog,units,worker,glossary_placeholder,unit_name_composer,validate_glossary,test_v4}.py`)
- **`ImaterialC/Leave-it-to-Mimi` (`main`):** `62b33dc5135a29876789a653679554215f7bcf72` *(Note: verified Hard Delete / Reset work at `ImaterialC/A@c6d6969b` remains uncommitted in local `D:\Leave-it-to-Mimi` unless pushed separately)*
- **Replay MasterDB SHA-256 reference:** `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`

## Execution Plan

1. **Read-Only Architecture Plan (Smart Agent `Plan` mode):** Inspect both `Leave-it-to-Mimi` and `PriconneRe-TL@b3b12ded` (`docs/glossary/` + `tools/glossary/`) to publish `Mimi/Plans/2026-12-23_MIMI_Native_Glossary_v4_Integration_Plan.md` covering clean-slate native v4 integration (zero v3 monolith shims): manifest/domain pinning, local DB `units.resolve()` snapshotting with glossary+DB digests, `worker.Assignment` batch lifecycle & review/hold/flag handling, `comment_sources` + `comment_target`, `fix_name` scoping, and local contract/conformance verification.
2. **Bounded Real-Job Pilot Gate:** Before any bulk rollout, run an isolated real-job pilot (extract -> `Assignment` -> live AI translation -> `finish` / review queue -> apply on a clean `PriconneRe-TL` checkout -> undo/rollback) covering all required negative and positive cases in `README.md` / `5e76a997`, and inspect real translated output.

## `UNVERIFIED` Until Pilot Completes

- Live Mimi consumer code integration against `PriconneRe-TL@b3b12ded`
- Local contract checks (`CONTRACT.md#local-checks`) and `test_v4.py` / `conformance_vectors.json` execution inside Mimi's environment
- Live AI translation pilot and clean-checkout export + rollback verification
