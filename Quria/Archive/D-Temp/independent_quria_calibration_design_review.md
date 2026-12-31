# Independent Design Review: Quria Name + VA Renderer Calibration Plan

**Subject:** `quria.txt` (Revised Plan Artifact — Self-Evaluated Renderer Calibration)  
**Repository:** `ImaterialC/Quria-Texture-Studio`  
**Reported Baseline:** `main@f3ec447bce2c2afa12ab091a9901b9e207274fd1` (`v0.1.6`)  
**Verdict:** **NEEDS FOCUSED REVISION AND SIMPLIFICATION** (Do not proceed to full Phase A implementation as written)

---

## 1. Executive Summary

The revised plan demonstrates strong engineering discipline in its safety boundaries: preserving `round6a` as the default, isolating Serif rendering, enforcing explicit font-fallback states, preventing data leakage between training and held-out folds, and separating numerical gate passage from production activation.

However, the plan is **not ready for core implementation** due to four material issues:

1. **Unverified layer identifiability on flattened PNGs (High):** The loss function relies on six layer-specific measurements (Name fill, Name stroke, shadow, VA fill, VA outline, VA pill), but the reference PNGs are flattened. The plan neither specifies how those layers are segmented from flattened references nor resolves an internal coordinate contradiction (`y=75` for VA pill vs. `y=79` for the Name/VA split).
2. **Disproportionate search and checkpointing architecture (High):** A 5,000-evaluation, 6-stage black-box search with per-candidate atomic checkpointing and generator-state serialization is over-engineered for calibrating a deterministic 2D Pillow renderer on six 256×128 images. Several parameters (especially palette curves and coarse geometry) are directly estimable.
3. **High-risk "code blind" Phase A handoff (High):** Deferring `compileall`, `pytest`, and even basic mask-extraction verification until Phase B guarantees avoidable rework and wastes quota when implementing a complex image-analysis and search harness.
4. **Hard blocking gate on an unverified, potentially edited fallback archive (Medium-High):** The plan acknowledges that `REPO_GLOBAL_FALLBACK` may contain manually edited textures and includes 512×128 assets (absent from the six 256×128 calibration pairs), yet makes zero aggregate deterioration across every dimension and palette a hard abort gate.

---

## 2. Evidence Classification & Review Scope

To avoid conflating verified repository state with plan-internal claims, findings are separated into three categories:

| Category | Scope in This Review |
|---|---|
| **Source-backed findings** | GitHub repository metadata confirms `main` HEAD is `f3ec447bce2c2afa12ab091a9901b9e207274fd1` (`v0.1.6`, post-PR #6) with no open PRs. |
| **Plan-internal findings** | Mathematical, statistical, architectural, and operational analysis of `quria.txt` itself. |
| **Unverified claims** | Raw file contents of `src/quria/core/typography.py`, `src/quria/modules/name/qc.py`, and `tests/` were not readable through the available GitHub MCP endpoint, and the 12 raw PNGs were not attached. All plan claims regarding `render_draft_png()`, `measure_qc_pair()`, baseline metrics, SHA-256 reproduction, and the 221-record archive audit remain unverified. |

---

## 3. Material Findings

### Finding 1 (High): Flattened-PNG Layer Identifiability & Coordinate Contradiction

* **Plan-internal finding:** §3.1 exposes intermediate masks (Name fill, outline, shadow, VA fill, VA outline, halo) from the candidate renderer, while §4.3 requires applying "the same versioned image-analysis rules to references, baseline renders and candidate renders" to score six component losses (including outline thickness, shadow extent/opacity/color, VA pill profile, and 16-bin eroded interior fill/stroke gradients).
* **Why this is a blocker:**
  * The six Global reference PNGs are **flattened single-layer RGBA images**. Exact intermediate masks do not exist for them.
  * If the evaluator uses renderer-emitted masks for candidates and heuristic color/alpha segmentation for references, it introduces systematic measurement asymmetry.
  * If it uses heuristic segmentation on both, **the segmentation rules for separating Name fill from Name stroke, Name stroke from neutral-gray shadow, and VA outline from VA pill are not defined in `quria.txt`**. Separating same-hue PINK/GOLDEN fills from strokes on antialiased 256×128 text is non-trivial and brittle.
  * **Internal contradiction:** §2 measures VA pill central alpha at `y=75` (82 in Global vs. 11 in Quria), whereas §4.2 defines the Name region as $0 \le y < 79$ and the VA region as $79 \le y < 128$. Thus, the VA pill extends into the region §4.2 assigns to Name.
* **Evidence needed to verify:** Before building any search harness, prototype the exact flattened-PNG mask extraction rules on the six reference PNGs and Round 6A renders, and visually inspect the extracted layer masks to confirm they are clean, non-empty, and free of cross-layer bleed.

---

### Finding 2 (High): Search Budget, Checkpointing, and Orchestration Are Disproportionate

* **Plan-internal finding:** §6 specifies a 5,000-profile search budget (1,000 per fit × 5 fits, up to 24,000 pair renders), 6 search stages with top-5 retention, 3-batch refinement with 0.5% relative-improvement stopping, per-candidate atomic JSON checkpoints with generator-state serialization, replay-once semantics, and partition-isolated caches.
* **Why this is disproportionate:**
  * The calibration harness will be significantly larger, more complex, and more bug-prone than the actual renderer improvements in `typography.py`.
  * Several stages do not need black-box search at all:
    * **Stage 5 (Palette — 500 evals):** PINK/GOLDEN fill and stroke RGB curves can be estimated directly from the reference pixels in milliseconds.
    * **Stage 1 (Typography — 500 evals):** Only a handful of local non-condensed Bold fonts exist; enumerating them with a small tracking grid takes dozens of evaluations, not 500.
    * **Stage 2 & 4 (Geometry & VA pill):** Coarse bounds (top `y`, width, pill height/radius) are directly measurable from the reference masks; only fine refinement needs search.
  * Per-candidate atomic checkpointing with resumable RNG state is only justified for multi-hour/multi-day jobs. A simplified, directly initialized + coordinate/grid search of ~100–250 evaluations per fit on 6 tiny 256×128 images will run in seconds to a couple of minutes, making fold-level caching sufficient.

---

### Finding 3 (High): Phase A "Code Blind" Handoff Is Impractical and Quota-Inefficient

* **Plan-internal finding:** §9 authorizes implementing the entire calibration stack and authoring all unit/integration tests in Phase A while deferring `compileall`, `pytest`, and all local verification to Phase B.
* **Why this is a problem:**
  * Authoring a large image-processing, mask-segmentation, search, checkpointing, and reporting subsystem without running even `compileall` or offline synthetic unit tests almost guarantees a cascade of runtime, Pillow-API, and threshold bugs in Phase B.
  * That turns Phase B into a multi-turn debugging and rework phase, which is *less* quota-efficient than running lightweight syntax and unit-test verification during implementation.
* **Recommended boundary:** Keep heavy calibration runs, archive regression, visual review, and production activation in Phase B/C, but allow `python -m compileall` and offline synthetic `pytest` checks during Phase A (or split out a tiny Phase 0 measurement-verification spike first).

---

### Finding 4 (Medium-High): Sample Size, Over-Parameterization, and Archive Gate Risk

* **Sample size vs. degrees of freedom:** Tuning ~25–40 effective parameters (fonts, tracking, geometry, strokes, shadow, VA pill, and multi-stop palette curves) on **6 images (4 characters)** carries high overfitting risk. In LOCO CV, Folds C and D have **zero long-name training examples** for the held-out palette (Tsumugi is the only long PINK name; Kokkoro is the only long GOLDEN name). The plan candidly notes that all 6 images were visually inspected during planning, so LOCO CV tests algorithmic stability rather than true out-of-sample generalization.
* **256×128 vs. 512×128 blind spot:** All 6 calibration pairs are 256×128, yet §5.4 and §7 gate on archive regression "by dimension" (which includes 512×128 textures per §10). Width-fitting and adaptive squeeze calibrated solely on 256×128 may not transfer cleanly to 512×128.
* **Noisy fallback archive as a hard blocking gate:** §5.3 acknowledges `REPO_GLOBAL_FALLBACK` "may contain manually edited material", yet §5.4 and §7 make zero aggregate IoU/MAE deterioration for *every* dimension and palette a hard abort condition. A genuinely more accurate renderer could fail against manually edited or inconsistent fallback textures. Archive regression should be **diagnostic/advisory** (or gated only on a verified-clean subset) rather than an automatic hard abort on unverified fallback assets.

---

### Finding 5 (Medium): Loss-to-Gate Mismatch and Normalization Edge Cases

* **Objective vs. gate mismatch:** The search ranks candidates solely by composite loss $L_{\text{total}}$ (with tie-breakers), while §7 imposes 9+ hard adoption gates (including unweighted mean IoU $\ge 80\%$, mean MAE $\le 12\%$, median width error $\le 5$ px, median vertical errors $\le 2$ px, and per-pair regression caps of 2 pp IoU / 1 pp MAE). A candidate that minimizes $L_{\text{total}}$ can easily violate a single hard gate (e.g., 2.1 pp IoU drop on one pair) while another evaluated candidate satisfies all gates.
* **Zero-baseline explosion in $L_j$:** In §4.5, $L_j = 1 + \frac{E_j - B_j}{\max(B_j, 10^{-6})}$. While this prevents division by zero, if any component baseline $B_j$ is near zero (e.g., $B_j = 0$) and a candidate introduces a tiny error $E_j = 0.01$, $L_j$ spikes to $10{,}001$, completely swamping all other components. A practical floor (e.g., $\max(B_j, 0.05)$) or cap prevents pathological dominance.
* **Submeasurement scaling:** Averaging raw dimensionless submeasurements inside each component (§4.3) mixes different scales (e.g., $\Delta x / 256$, $\Delta y / 128$, and unit-scale ratios) before baseline normalization. This is manageable if documented, but worth checking during prototyping.
* **Sound math worth noting:** The character/palette weighting scheme in §4.4 is mathematically coherent across all four LOCO folds (each training character receives $1/3$ weight and each palette receives $1/2$ weight in Folds A–D).

---

### Finding 6 (Low / Mostly Sound): Font Portability, Round 6A Compatibility, and Serif Isolation

* **Well-protected invariants:** Keeping `round6a` as the default, adding a keyword-only profile parameter to `render_draft_png()`, forbidding silent font substitution under `CALIBRATED`, explicitly classifying `OVERRIDE_ROUND6A` / `FALLBACK_ROUND6A` / `FONT_ERROR`, and leaving Serif rendering untouched are all sound design choices.
* **Long-term portability caveat:** Binding `CALIBRATED` strictly to an exact font file SHA-256 is right for offline reproducibility, but fragile for future production use (minor OS font updates will silently drop users to `FALLBACK_ROUND6A`). If promoted in Phase C, consider either an OFL-licensed bundled font (e.g., Nunito/Nunito Sans, which are not proprietary) or a documented family/metrics compatibility check.
* **Unverified against source:** Exact signature compatibility with `typography.py`, `qc.py`, and existing tests could not be verified without raw file access.

---

## 4. Sound Decisions to Preserve

Do not discard the following elements during revision:

* **Round 6A as default** with explicit opt-in for experimental profiles.
* **Explicit font-state classification** (`CALIBRATED`, `OVERRIDE_ROUND6A`, `FALLBACK_ROUND6A`, `FONT_ERROR`) and no silent substitution.
* **Immutable frozen session manifest** and SHA-256 verification of baseline inputs.
* **Balanced character/palette weighting** (§4.4) and **leave-one-character-out** cross-validation structure.
* **Archive deduplication and conflict quarantine** (e.g., `Kyaru` / `NYKyaru`, `1098` `UNMAPPED_VA`).
* **Strict separation of numerical gate passage from production activation**, requiring human visual review.
* **Zero new core dependencies** (Python stdlib + Pillow only) and full Serif isolation.

---

## 5. Smallest Necessary Revision Delta

Before authorizing Phase A implementation, apply these five focused edits to `quria.txt`:

1. **Specify and validate flattened-PNG layer segmentation (resolves Finding 1):**
   * Explicitly define the exact pixel/alpha/color rules used to extract Name fill, Name stroke, shadow, VA fill, VA outline, and VA pill from flattened RGBA images (applied identically to references and candidates).
   * Resolve the `y=75` vs. `y=79` boundary contradiction between §2 and §4.2.
   * Run a small pre-implementation check (or Phase 0) on the 6 reference PNGs to confirm the masks are clean before building the search.
2. **Simplify the search and drop per-candidate checkpointing (resolves Finding 2):**
   * Replace Stage 5 (palette search) with direct empirical curve estimation from training references.
   * Reduce the search budget from 5,000 evaluations to a fast, deterministic ~100–250 evaluations per fit (~500–1,250 total) using analytical initialization + local coordinate/grid refinement.
   * Replace per-candidate atomic checkpointing and RNG-state serialization with simple fold-level output persistence.
3. **Allow basic offline verification in Phase A (resolves Finding 3):**
   * Permit `python -m compileall` and offline synthetic `pytest` execution during Phase A so the delivered implementation is verified to compile and pass its own unit tests, while keeping calibration runs, archive regression, visual review, and production activation in Phase B/C.
4. **Calibrate the archive regression gate to its provenance (resolves Finding 4):**
   * Downgrade unverified `REPO_GLOBAL_FALLBACK` archive regression from a hard zero-deterioration abort gate (especially on 512×128 assets) to a required **diagnostic review gate**, or restrict the hard gate to a verified-clean 256×128 subset.
5. **Align selection with hard gates and guard $L_j$ (resolves Finding 5):**
   * Either rank candidates that satisfy the structural/per-pair calibration gates ahead of those that fail them, or explicitly allow selecting the best gate-passing candidate *before* locking for archive regression.
   * Raise the normalization floor in §4.5 from $\epsilon = 10^{-6}$ to a sensible non-explosive floor (e.g., `0.05`) if any component baseline can approach zero.

---

## 6. Limitations of This Review

* **No raw source inspection:** `src/quria/core/typography.py`, `src/quria/modules/name/qc.py`, and `tests/` could not be read line-by-line via the available GitHub MCP tool; all code-integration points remain unverified against `main@f3ec447b`.
* **No raw PNG inspection:** The 12 baseline PNGs and 221 archive records were not attached, so baseline metrics (e.g., 68.124% IoU, 13 px median width error) and visual claims (e.g., `y=75` halo alpha) could not be independently recomputed.
* **No code execution:** No scripts, tests, or prototypes were executed during this review.