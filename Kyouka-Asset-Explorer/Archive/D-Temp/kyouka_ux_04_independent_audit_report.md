# Independent Self-Critique — Kyouka UX-04

- **Disposition:** **UNVERIFIED** (Blocked on missing plan document and unavailable repository access)
- **Audit Mode:** Static review only (no tests executed; no repository mutations)
- **Target Milestone:** UX-04 (`v1.0.122`) vs. M-09 (behavior-preserving decomposition)
- **Pinned Baseline Requested:** `9a9b0fa4bf1dfa36667e97c8932089c72fbb4373`

---

## 1. Executive Summary

This audit cannot be finalized as **Ready** or **Revise** because neither the revised plan (`kyouka.txt`) nor the pinned source code / issue tracker comments could be inspected in this environment.

- **Missing Plan:** `kyouka.txt` was not attached to the request.
- **Repository Access Failure:** Attempted read-only retrieval of the repository root, the pinned commit tree (`9a9b0fa4bf1dfa36667e97c8932089c72fbb4373`), and issue `#170` returned `URL_FETCH_STATUS_NOT_IN_SEARCH_INDEX`. No authorized GitHub API or local git checkout is available in this session.
- **No Fabrication:** No source-level claims, line numbers, test owners, CI gate definitions, or counterexamples are fabricated below. All architectural observations are explicitly labeled as **Conditional** pending inspection of the actual files.

---

## 2. Evidence & Verification Ledger

### 2.1 Verified Facts (From Prompt & Tool Execution)
1. **Ratified UX-04 Objective (per prompt):** Target `v1.0.122` to reveal the main window after widget construction, initialize `TruthVersion` from a pin or local cache, and perform automatic live discovery independently of foreground work.
2. **Subsequent Milestone Boundary (per prompt):** M-09 is a separate, behavior-preserving decomposition milestone.
3. **Prior Lead Review Requests (per prompt):** Exact version evidence, offline compatibility, single adoption authority, stale cache-write prevention, modal and foreground race safety, a bounded daemon lifecycle, and all three exact-head CI gates.
4. **Revised Plan Scope Summary (per prompt, unverified against `kyouka.txt`):** Proposes GUI action-context changes across 25 miner call sites, local DB/retry extraction, a shared daemon worker pool, and cooperating-process cache synchronization, while leaving policies P-01 through P-03 open.
5. **Tool Access Result:** Web browsing against `https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta`, `.../tree/9a9b0fa4bf1dfa36667e97c8932089c72fbb4373`, and `.../issues/170` failed with `URL_FETCH_STATUS_NOT_IN_SEARCH_INDEX`.

### 2.2 Missing Evidence Required to Complete Audit
To move this audit from **Unverified** to **Ready** or **Revise**, the following artifacts must be supplied:
1. **`kyouka.txt`** (the revised UX-04 plan).
2. **Tracker Comments:** Exact text of `#170` comments `7790941014` and `7791555693`.
3. **Pinned Source (`9a9b0fa4bf1dfa36667e97c8932089c72fbb4373`):**
   - `src/gui.py`
   - `src/version_finder.py`
   - `src/dataminer.py`
   - `src/db_updater.py`
   - `src/config.py`
   - `src/metadata_unity_links.py`
   - Relevant unit/integration test files and CI workflow definitions.
4. **Live `HEAD` Diff (optional, separate):** Commit hash and diff against `9a9b0fa4bf1dfa36667e97c8932089c72fbb4373` to verify whether baseline drift exists.

---

## 3. Conditional Scope & Proportionality Analysis

> **Note:** Every item in Sections 3–5 is **conditional** and must be verified against the pinned source and `kyouka.txt` before acting.

Based solely on the stated UX-04 objective versus the summarized revised plan, there is a strong **prima facie proportionality risk** that UX-04 is absorbing M-09 decomposition work and speculative multi-process hardening:

| Proposed Element (per prompt) | Conditional Assessment | Key Question to Verify in Source |
| :--- | :--- | :--- |
| **Window reveal after widget construction + pin/cache `TruthVersion` init** | **Likely Necessary (Core UX-04)** | Does `src/gui.py` currently block window reveal on network discovery or DB checks? |
| **Single adoption authority + stale cache-write prevention** | **Likely Necessary (Core UX-04)** | Can background discovery race with manual version selection, pins, or foreground refreshes? |
| **GUI action-context changes across 25 miner call sites** | **High Over-Engineering / M-09 Drift Risk** | Can foreground/modal race safety be enforced at a single central gate (e.g., version-state lock/epoch or miner entrypoint) rather than touching 25 call sites? |
| **Local DB / retry extraction** | **Likely Deferred to M-09** | Is extraction strictly required to decouple startup discovery, or is it structural refactoring that belongs in M-09? |
| **Shared daemon worker pool** | **Potential Over-Engineering** | Does UX-04 only need a single bounded background discovery worker (with cancellation/shutdown guard) rather than a general-purpose worker pool? |
| **Cooperating-process cache synchronization** | **Potential Scope Creep** | Is multi-instance concurrent cache writing a ratified UX-04 requirement, or is atomic temp-file-and-rename sufficient for single-instance/crash-safe cache publication? |

---

## 4. Conditional Policy Triage (P-01 through P-03)

Without the pinned source and `kyouka.txt`, existing behavior cannot be confirmed. Once source is available, each policy must be classified strictly into: **(a) Existing behavior**, **(b) Ratified UX-04 requirement**, **(c) New policy requiring explicit owner sign-off**, or **(d) Deferrable**.

- **P-01 (Cached Delta):** Must verify how `src/dataminer.py` and `src/version_finder.py` currently handle cached vs. live version deltas. If UX-04 changes availability or stale-delta semantics, that is a **new policy** requiring owner approval, not an implicit implementation detail.
- **P-02 (Local GUI DB Reads vs. Implicit Refresh):** Must verify whether current GUI DB reads trigger implicit network discovery/refresh in `src/db_updater.py` or `src/gui.py`. Suppressing implicit refresh could silently change offline/online availability semantics and should not be assumed without owner sign-off.
- **P-03 (Inventory Searches Without an Active Version):** Must verify current behavior when `TruthVersion` is unset (e.g., cold start with no pin and no cache, while background discovery is still running). Allowing, queueing, or blocking searches in this window directly affects UX-04 availability and must be checked against existing error/empty-state handling.

---

## 5. Verification Checklist for Next Pass

Once `kyouka.txt` and the pinned source are provided, the audit will test these specific failure modes:
1. **Startup & Reveal Order:** Exact sequence of Tkinter root creation, widget build, `deiconify()`/`update()`, and background thread launch.
2. **Exact Candidate Evidence:** How `version_finder.py` proves a candidate version is valid before adoption/cache publication.
3. **Modal & Chained Actions:** Whether modal dialogs or chained foreground tasks can observe a mid-flight `TruthVersion` mutation.
4. **Offline DB Recovery:** Behavior when network is unreachable, cache is cold/corrupt, or local DB is present without network.
5. **Interpreter Shutdown:** Whether daemon threads can touch Tk widgets or partially write cache files during exit.
6. **Test Owners & CI Gates:** Mapping each claimed guarantee in `kyouka.txt` to actual test files and the three exact-head CI gates.

---

## 6. Next Step

Please attach `kyouka.txt` along with the pinned source files (`src/gui.py`, `src/version_finder.py`, `src/dataminer.py`, `src/db_updater.py`, `src/config.py`, `src/metadata_unity_links.py`), relevant test files, and the two `#170` tracker comments so I can complete a full, evidence-backed audit.