# Misora/Reviews/v169_audit/2027-01-01_Seg15_CI_Tests_Release_Repo_Hygiene_Qwen.md

**Target:** `ImaterialC/Misora-Editor` @ `main` — `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
**Segment 15:** CI / tiered tests / release automation / repo hygiene (19 canonical files, no monolith slices, no UnityPy runtime).
**Method:** raw blobs fetched at the pinned SHA; GitHub contents-API used for authoritative byte sizes and directory inventories; logic re-executed in a Python 3.12 sandbox. Labels: `PROVEN-IN-SANDBOX` (re-executed/measured here) vs `SOURCE-OBSERVED` (read from the pinned blob, not executed end-to-end).
**Fidelity caveat (important):** the fetch/summarization layer strips Markdown link tails `](…)` from prose and f-strings. A first pass therefore mis-read `misora_announce.py` `footer` as a broken `str.append`. Byte-size calibration (reconstructed 5848 B vs API truth **5926 B**) plus a compile check proved the real `footer` is a **list with intact links** and the module compiles — that “bug” is **RETRACTED** as an extraction artifact. The same calibration validated `.gitignore` (684 B exact), root `__init__.py` (50 B exact), `run_tier.py` (7561≈7567 B), `build_exe.py` (1749≈1751 B). YAML/doc citations below are step/symbol-anchored where links were normalized; Python citations use verified 1-based line numbers.

---

## 1. BUG (P0/P1/P2)

### P0 — CI is structurally red at this SHA; release automation is dead-locked
- **`AGENTS.md` (whole file, 6250 bytes) vs `.github/workflows/ci-headless.yml:92` — Step B `limits = {"PROJECT_STATE.md": 15_360, "AGENTS.md": 6_144}`.** `PROVEN-IN-SANDBOX` (arithmetic) + `SOURCE-OBSERVED` (API size confirmed twice: 6250 B).
  Step B asserts `size <= limit` with **no `continue-on-error`**. `6250 > 6144` (by 106 B) ⇒ `AssertionError` on **every** push/PR/dispatch, on both matrix OSes (CRLF checkout only grows the file). `PROJECT_STATE.md` 14007 ≤ 15360 passes, so the failure is specifically the AGENTS budget.
  Cascade: `release.yml` `build` requires `workflow_run.conclusion == 'success'` (never true), and the `workflow_dispatch` path requires `needs.manual_ci.result == 'success'` (manual_ci runs this same workflow) ⇒ **`v1.6.9` cannot be built/published/announced by any automated path at this commit.** A prose byte-budget guard has hard-blocked the release pipeline. This is the single highest-impact defect in the segment.

### P1 — Release artifact can be published with ZERO unit tests on the release SHA
- **`tests/run_tier.py:148` `classify_path`, `:98` `_TIER0_EXACT {"__init__.py", …}`, `:186` `resolve_tier`; `.github/workflows/release.yml` `workflow_run`/`build`.** `PROVEN-IN-SANDBOX`.
  `classify_path("__init__.py") == 0`. The canonical release trigger is a **version-only bump commit** (`__init__.py`). On that push, `BASE_SHA=github.event.before` ⇒ auto diff = `["__init__.py"]` ⇒ `resolve_tier → "0"` ⇒ `run_tier.py:233` prints “skipping unit tests” and returns 0. CI reports success having run **no** unittest suite; `release.yml` then builds and publishes the EXE from that SHA. The same holds for `workflow_dispatch` release (`BASE_SHA=''` ⇒ `HEAD~1..HEAD`). Tier-pruning created a gate where the exact released commit is never required to pass Tier 1/2.

### P1 — Tier map misroutes real subsystems away from their own regression suites
- **`tests/run_tier.py:120` `_TIER2_PREFIXES "core/mecab_"` vs actual package `core/mecab/` (dir confirmed via API).** `PROVEN-IN-SANDBOX`: `classify_path("core/mecab/ruby.py") == 1`, `classify_path("core/mecab/__init__.py") == 1`. The prefix has a trailing underscore but the directory is `core/mecab/`, so **all MeCab core changes fall to Tier 1** and skip `tests.test_mecab_ruby_headless_contract` (Tier 2).
- **`tests/run_tier.py:148` default→1 for the Tk host and search kernel.** `PROVEN-IN-SANDBOX`: `classify_path("misora.py") == 1` (the 160 KB single-`Tk()` host composing all nine mixins) and `classify_path("core/search_engine.py") == 1`, `classify_path("core/inject_workflow.py") == 1`. Edits to the host/search/inject kernels therefore skip the 23 Tier-2 UI/mixin/CLI suites (`test_bugfix_w2a_search_engine_mixin`, `test_story_family`, `test_bugfix_w3a_ui_shell_codec`, …) that exist precisely to guard them. `ui/` correctly maps to 2, but the host that wires the mixins does not.

### P2 — `.github/scripts/build_gemini_index.py` is never compiled and never tested
- **`.github/workflows/ci-headless.yml:74` Step A selection `path.parts[0] in {"core","ui","assets","tools","tests"}`.** `PROVEN-IN-SANDBOX`: the selection predicate returns `False` for `.github/scripts/build_gemini_index.py` (`parts[0] == ".github"`). It is also untested: `classify_path(...) == 1` (default) but no Tier-1/2 module exercises it. A syntax error in the backup-index script would ship undetected by CI.

### P2 — N-4 symbol index silently excludes nested `core/` packages
- **`tools/generate_symbol_index.py:24` `INDEXED_PATHSPECS = (…, ":(glob)core/*.py", …)` and `indexed_paths()` `folder.glob("*.py")` (non-recursive) for `core`/`assets`.** `PROVEN-IN-SANDBOX` on a synthetic tree: `core/mecab/ruby.py`, `core/glossary_v4/core.py`, `core/mtl_plugins/atlas_worker.py` are **excluded**, while `ui/**` is recursed. With `:(glob)`, `*` does not cross `/`, so `indexed_source_revision()` and `check_clean_indexed_sources()` also ignore those paths. N-4 `--check` (the strict push/release gate) can pass while nested core packages change without re-indexing — a parity blind spot in the very artifact CI treats as authoritative.

### P2 — `backup-to-gdrive.yml` records the commit *message* as the commit *SHA*
- **`.github/workflows/backup-to-gdrive.yml` “Generate Gemini Context Index” env: `COMMIT_SHA: ${{ github.event.head_commit.message }}` (copy-paste of `COMMIT_MSG`), consumed by `.github/scripts/build_gemini_index.py` `main()` `commit_sha = os.environ.get("COMMIT_SHA","unknown")[:10]`.** `SOURCE-OBSERVED`. The Drive index header prints the first 10 chars of the commit **message** as “Commit”, and on `workflow_dispatch` `head_commit` is null ⇒ empty. Should be `github.sha` / `head_commit.id`.

### P2 — `.gitignore` malformed comment + over-broad `*.ini`; missing build-output ignores
- **`.gitignore:43` `Windows System` (no leading `#`) and `:44` `*.ini`.** `PROVEN-IN-SANDBOX` via `git check-ignore -v` (reconstruction matched API 684 B exactly): line 43 is a **live pattern** matching a path literally named “Windows System” (intended as a section comment); line 44 ignores `pytest.ini`, `mypy.ini`, `tox.ini`, etc.
- **Missing `dist/`, `build/`, `*.spec`, `*.exe`.** `PROVEN-IN-SANDBOX`: `git check-ignore dist/x.exe`, `build/x`, `Misora-Editor_v1.6.9.spec` ⇒ **NOT IGNORED**. PyInstaller (`build_exe.py`) emits exactly these in the repo root; `AGENTS.md` mandates post-merge cleanup, but the ignore file does not backstop it.

### P2 — `read_repo_version()` hard-rejects any non-3-part version
- **`tools/release/__init__.py:14` `re.findall(r'^__version__\s*=\s*"(\d+\.\d+\.\d+)"\s*$', …)`, `:15` `if len(versions) != 1: raise ValueError`.** `PROVEN-IN-SANDBOX`: accepts `1.6.9`; rejects `1.6.9.1` and `1.7.0-rc1`. Any four-part internal stabilization bump or pre-release suffix in root `__init__.py` makes the release step raise before build. The regex is the sole version authority gate and is brittle to the project’s own versioning conventions.

### P2 — Discord announce failure modes: no rate-limit retry, non-idempotent, over-broad catch
- **`tools/release/misora_announce.py:90` `send()`.** `SOURCE-OBSERVED`. A Discord `429` raises `HTTPError` ⇒ `SystemExit` with no backoff/retry (webhooks rate-limit routinely). A network timeout after Discord accepted the message raises “delivery unconfirmed”; an operator re-run re-POSTs (no idempotency key) ⇒ duplicate announcement. The handler also catches `AttributeError` broadly, masking genuine programming errors as “delivery unconfirmed”. Missing webhook is a silent `::warning::` + return (release announced nowhere, job green).

### P2 — “Canonical temp dir” parity is illusory on Linux
- **`.github/workflows/ci-headless.yml:122` prep step `if: runner.os == 'Windows'` vs `:139` `TMPDIR/TEMP/TMP: ${{ runner.temp }}/td04-temp` applied to BOTH OSes in Step D.** `PROVEN-IN-SANDBOX`: with `TMPDIR` pointing at a non-existent dir, `tempfile.gettempdir()` silently falls back to `/tmp`. The Linux runner never creates `td04-temp`, so the “canonical Windows temp” guarantee is a no-op there — harmless today, but a false parity signal.

### P2 — “Pure-Python headless” CI imports a tkinter-dependent module with no deps installed
- **`.github/workflows/ci-headless.yml:106` `import assets.icon`; `assets/icon.py` module-scope `import tkinter as tk`; no `pip install -r requirements.txt` anywhere in the workflow.** `SOURCE-OBSERVED`. Step B imports a module that imports `tkinter` on `ubuntu-latest`; success depends on the setup-python build shipping `_tkinter`. The 37 retained suites are stdlib/local-only (verified: `test_script_codec`, `test_stab_w1_11` mock UnityPy; `core/bundle_io.py` lazy-loads UnityPy; `core/story_ast.py` pure stdlib), so the no-deps design is intentional — but the tkinter import in the smoke step is a latent cross-platform fragility, not a guaranteed headless pass.

### P2 — Stale state dashboard contradicts the version authority
- **`PROJECT_STATE.md:3` “Snapshot: 2026-12-30 · v1.6.4 …”, `:4` “Version authority: root `__init__.py` (1.6.4)” vs root `__init__.py:2` `__version__ = "1.6.9"`.** `SOURCE-OBSERVED`. The dashboard also admits “Full Tier 1/2 execution is pending local/CI verification” for the pruning — i.e., the tier system this segment audits was never green-verified, consistent with the P0 above.

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

- **Release trigger surface (`release.yml`).** Three triggers (`workflow_run` + `workflow_dispatch` + `release`) × a reusable `manual_ci` × compound `!cancelled()`/`needs.*.result`/`inputs.*` guards × a triple tag-race check (`git show-ref` + `gh api matching-refs` + `gh release view`) × publish concurrency. The SHA-pinning and sha256 re-verification are genuinely good; the event/input guard matrix is far heavier than a single-maintainer desktop tool needs and is hard to reason about (the P1 Tier-0 release gap hides inside it).
- **Install-then-exclude FMOD (`tools/release/requirements.txt` pins `fmod_toolkit==0.1.3`, `pyfmodex==0.7.2` vs `build_exe.py:18–20` `--exclude-module pyfmodex/fmod_toolkit/UnityPy.export`).** Wheels are installed only to be excluded from the bundle; meanwhile exact release pins diverge from root `requirements.txt:1–2` loose `>=` bounds, so dev/CI and the shipped EXE can run different UnityPy/Pillow versions.
- **Announce greeting engine (`misora_announce.py:20` `greeting`, `:51` `clip`, `:57` `payload` + 8671 B `misora_greetings.json`).** Birthdays/calendar/seasons/serifu-i18n, SHA-seeded rotation, UTF-16-le budget clipping — a large, mostly untested surface (3 unit tests total) for a release ping. Elaborate relative to its risk budget.
- **Hardcoded tier tables (`run_tier.py` 14+23 module tuples + prefix/exact sets).** Duplicates the suite counts prose in `AGENTS.md`/`PROJECT_STATE.md` and is already wrong for `core/mecab/`, `misora.py`, `core/search_engine.py`. A manual path→tier map of this size is a maintenance trap; a discovery+marker approach would not misroute.
- **N-4 as a strict release blocker (`generate_symbol_index.py` + `ci-headless.yml:113`).** The index self-describes as “navigation aid only … not proof of runtime behavior,” yet a stale index fails push CI and blocks release. Fingerprint tables, heuristic `domain_for`, and “Safe use” boilerplate are disproportionate for an artifact that gates shipping (and misses nested core, above).
- **Drive mirror + Gemini bundle (`backup-to-gdrive.yml` + `build_gemini_index.py`).** A 5 MB capped all-code bundle + repo tree regenerated on every push duplicates what git/Drive already hold; rclone installed via `curl … | sudo bash` fallback in a job that later handles `RCLONE_CONF` secrets.
- **Five-step CI ceremony with prose byte-budgets (`ci-headless.yml` Steps A–E).** Compile/hygiene/N-4/temp/bytecode assertions are individually reasonable, but asserting byte sizes of prose documents is over-engineering that **directly caused the P0** (AGENTS.md grew 106 B past budget and blocked all releases).

---

## 3. OPINI / KRITIK / SARAN (OPINION)

1. **Unblock CI first (P0).** Either raise the AGENTS.md budget to fit reality (≥ ~7 KB) or trim AGENTS.md; better, replace prose byte-budget asserts with a line-count/soft warning so documentation growth can never hard-block a release. Re-run Tier 1/2 to close the “pending verification” debt before trusting the pruning.
2. **Decouple release from auto-tier (P1).** Require Tier 2 (or `all`) on the exact release SHA in `release.yml` regardless of which files the bump commit touched; a version bump must not be able to satisfy the release gate with zero unit tests.
3. **Fix the tier map (P1).** Correct `core/mecab_` → `core/mecab/`; route `misora.py`, `core/search_engine.py`, `core/inject_workflow.py` to Tier 2; consider default-unknown core/ui paths → Tier 2 (fail-safe) instead of Tier 1. Add `requirements-dev.txt`-style files to `_TIER1_EXACT` so new dependency files are not Tier-0 `.txt`.
4. **Compile + test the backup script (P2).** Add `.github/scripts` to Step A’s selection and a small contract test for `build_gemini_index.py`; fix `COMMIT_SHA → github.sha`.
5. **Index nested core or stop gating on it (P2).** Use `:(glob)core/**/*.py` + `rglob` in `indexed_paths`, or demote N-4 from a release blocker to a warning on all events.
6. **Harden announce (P2).** Add bounded 429/5xx backoff, an idempotency guard before re-POST, and narrow the `except` (drop blanket `AttributeError`). Cover the `Discord` context and the success/429 paths in `test_release.py`.
7. **Repo hygiene (P2).** Comment `.gitignore:43` (`# Windows System`), narrow `*.ini` to specific files, and add `dist/`, `build/`, `*.spec`, `*.exe`. Sync `PROJECT_STATE.md` to `1.6.9`.
8. **Backup workflow least privilege.** Add `permissions: contents: read`, pin the rclone install (no `curl | sudo bash`), and consider a `schedule` trigger so backups are not push-coupled.
9. **Test quality.** `test_release.py` `test_contexts` asserts “Yui” on `date(2027,4,5)` — but “Yui” appears **only** in the `04-05` birthday event in `misora_greetings.json`, so the assertion is tautological on that date and proves nothing about the per-context lines (`PROVEN-IN-SANDBOX` by data inspection). Pick a neutral date and assert context-specific content; add coverage for `release_notes.generate/previous_tag/published_release` and `build_exe` argument construction. `test_architecture_guard.py` MRO lock checks only `bases[:9]` — a 10th appended mixin passes (`PROVEN-IN-SANDBOX`); assert full base length/order if the lock is meant to be exclusive.
10. **Version policy.** If four-part internal stabilization versions are used, relax `read_repo_version()` (or map internal→release version explicitly) so the regex is not a silent release guillotine.
11. **Platform claim.** README advertises Python 3.11+ but the matrix is 3.12-only (`ci-headless.yml:39`); either add a 3.11 job or narrow the documented baseline.
12. **Audit integrity note.** The “broken `footer`/stripped release-note links” hypothesis was retracted after byte-size + compile calibration (see header). Remaining findings are independent of Markdown-link normalization; YAML/doc citations are step/symbol-anchored where the fetch layer normalized links.