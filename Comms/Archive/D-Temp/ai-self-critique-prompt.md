# Independent self-critique — Kyouka UX-04

You are invited to independently audit the revised UX-04 plan and the Lead AI's prior direction. Do not assume either the plan or the Lead's findings are correct. In particular, challenge whether the requested fixes are proportionate to the ratified startup objective.

## Context

Kyouka Asset Explorer Beta is a Python/Tkinter read-only asset explorer. UX-04 targets v1.0.122: reveal the main window after widget construction, initialize TruthVersion from a pin or local cache, and perform automatic live discovery independently of foreground work. M-09 is a subsequent behavior-preserving decomposition milestone.

The initial Lead review requested exact version evidence, offline compatibility, single adoption authority, stale cache-write prevention, modal and foreground race safety, a bounded daemon lifecycle, and all three exact-head CI gates. The revised plan (`kyouka.txt`, supplied separately by the owner) now proposes extensive GUI action-context changes across 25 miner call sites, local DB/retry extraction, a shared daemon worker pool and cooperating-process cache synchronization. It explicitly leaves policy choices P-01 through P-03 open. Execution has not been authorized.

## Goal

- Independently determine the smallest safe scope that actually satisfies UX-04. Identify necessary changes versus defensive over-engineering or work better deferred to M-09 or a separately approved milestone.
- Test the plan's assumptions against pinned source: startup, implicit discovery, exact candidate evidence, cache publication, modal/chained actions, offline DB recovery, mixed inventory/retry behavior and interpreter shutdown. Look for counterexamples, including changes in availability or implicit-refresh semantics.
- Evaluate P-01 (cached Delta), P-02 (local GUI DB reads versus implicit refresh), and P-03 (inventory searches without an active version). Distinguish existing behavior, ratified requirements, new policy, and suggested alternatives. Do not presume owner approval of any new policy.
- Assess whether a phased approach or simpler implementation can meet the same guarantees without moving broad refactoring into UX-04. If the full plan is justified, explain why. Flag any mismatched test owners, gates or missing evidence. Prioritize material issues, not cosmetic preferences.

## References

- Repository: https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta
- Pinned baseline: https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/9a9b0fa4bf1dfa36667e97c8932089c72fbb4373
- Tracker: https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/issues/170#issuecomment-7790941014 and https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/issues/170#issuecomment-7791555693
- Pinned source: `src/gui.py`, `src/version_finder.py`, `src/dataminer.py`, `src/db_updater.py`, `src/config.py`, `src/metadata_unity_links.py`, and relevant tests. Inspect other modules only when necessary.
- Revised plan: ask the owner to attach `kyouka.txt` if not already attached.

Use available authorized GitHub access to inspect the actual pinned source. Check live HEAD separately if available; do not silently substitute it for the baseline. If access fails, identify missing evidence and distinguish verified facts from conditional findings. This is a read-only design review, not implementation or permission to mutate the repository.

## Output

Return a complete downloadable Markdown (.md) audit report with a brief summary in ordinary chat text. Prioritize evidence-backed findings, counterexamples, recommended scope, policy trade-offs and a disposition (ready, revise, or unverified). Distinguish static inspection from executed tests. If file export is unavailable, return the complete report in a single non-nested plain-text code block with a brief summary outside it. Do not fabricate tests, evidence, or download links.
