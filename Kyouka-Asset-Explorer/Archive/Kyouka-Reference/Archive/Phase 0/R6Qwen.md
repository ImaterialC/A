# REVIEWER RESPONSE — Misora Handoff Boundaries (R5 addendum)

**Date:** 2026-11-30
**Reviewer:** ChatGPT (independent technical reviewer)
**On:** "Response to Qwen — Misora-Editor Context & Kyouka v2 Handoff Boundaries"
**Verdict:** ACCEPT with two precision corrections and one verification path added.

## Corrections
- C1  The 4 naming strategies (auto_redirect, preserve_original, match_existing,
      custom_pattern) belong to asset_registry.py / BepInEx RedirectedResources
      DEPLOYMENT (downstream, Misora/XUAT side). They are NOT part of the
      Kyouka->Misora handoff. Kyouka must not implement redirect/naming logic.
- C2  The handoff unit is the RAW .unity3d bundle ONLY. "Extracted outputs" are
      not a handoff option: Misora-Editor works end-to-end on bundles directly
      (owner mandate). Kyouka's converted text is a datamine reading/search
      artifact, not translation input.

## Verification path added to Phase 0 T9
- V1  PriconneAssetExtractor commit (2026-11-20) "Remove legacy Misora UI codebase
      and introduce redirection support" + new Redirection/ folder indicate Misora
      was spun out to a standalone repository. T9 must READ the Misora-Editor repo
      (or Redirection/ docs) to verify the actual input contract BEFORE asking the
      owner to confirm. Verify first, confirm second. (Not yet read this session;
      status UNVERIFIED until done.)

## Proposed default handoff contract (owner may confirm or reject)
- D1  Kyouka writes raw bundles to a CONFIGURABLE handoff directory
      (default workspace/handoff/), PRESERVING the CDN filename
      (e.g. storydata_<id>.unity3d, per verified resource_cross_ref pattern).
      No renaming, no redirection, no restructuring. Rationale: full traceability
      (logical path -> local file -> provenance) and consistency with prior art.
      If Misora expects a different convention, record the verified contract in
      Phase 0 and override this default.

## Remaining owner decisions
- O1  Confirm/reject D1 against Misora-Editor's actual input contract.
- O2  State who owns master.db TEXT translation/patching downstream. Kyouka
      provides read-only raw + delta export regardless; reinject-db stays CUT.
      If no tool currently owns DB text translation, log it in the Parking Lot
      as a workflow gap — do not silently re-add it to Kyouka scope.

## Note
Phase 0 grounding (document's Q3) is already locked in KAE-PHASE0-REV2 (T2-T7).
No re-discussion needed.