# Issue #46 — MeCab Phase 2C Windows Live QA Walkthrough

**Date:** 2026-12-16 (Asia/Bangkok)  
**Code baseline:** `D:\Misora-Editor` · `feat/mecab-render-ruby-dec26` · `6ec841c8f1d608d8714837f04f17455fa95794d1`  
**Reference artifact repo:** `D:\Reference\Misora-Reference`  
**Operator:** Codex local QA runner; tests drove the real Tk UI on the Windows desktop.

## Result

The requested live backend, render, process-lifecycle, and teardown checks passed. `tests.test_pa02b_live_tk::test_04` reproduced the already-documented `category="mtl"` grid-button baseline failure. The machine reported native system DPI **96 (100%)**, so Phase 2C did **not** establish native 125% display scaling. For compact captures, Tk scaling was explicitly set to `1.2496924969249692`; this is reported separately and is not represented as native 125% DPI.

## Baseline and scope

- The code repo was read-only throughout QA. Its branch, HEAD, pre-existing modified paths, and untracked `PA-05a_Walkthrough.md` were left intact. No QA runner or output was written there.
- Each app run used an isolated `TemporaryDirectory` config path. `D:\Misora-Editor\misora_config.json` was not passed to the application; its observed last-write time remained 2026-12-14 06:14:07 local.
- MeCab was read from `D:\Reference\Misora-Reference\T++\3rdParty\MeCab`. No executable, DLL, or dictionary was copied into either repo.
- The scratch runner lived under `%TEMP%\issue46_live_qa\` and was removed after evidence was archived.

## Commands

### Phase 1 reference

`Issue46_Phase1_Implementation_Report.md` records the BOM-safe Python 3.12 syntax check as `py -3.12 -B -W error::SyntaxWarning`, with 13 implementation modules passing. That report does not preserve a more specific module argument list.

### Phase 2A / 2B reference

The Phase 1 handoff assigns the MeCab headless contracts, suite-count pins, docs, symbol-index generation, and this Windows live gate to Phase 2. No separate Phase 2A/2B run report or executed command record was present in the supplied Reference workspace at the start of this run. This walkthrough does not infer or claim those results. The applicable repeat commands are:

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_mecab_ruby_headless_contract -v
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
```

Those Phase 2A/2B commands were not run as part of this Phase 2C gate.

### Phase 2C executed

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_stab_w0_02_teardown_lifecycle -v
py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_pa02b_live_tk -v
$env:PYTHONIOENCODING = 'utf-8'
py -3.12 -B -W error::SyntaxWarning "$env:TEMP\issue46_live_qa\issue46_live_qa.py"
```

`PYTHONIOENCODING=utf-8` was set only for runner output because the console's CP932 encoding could not print the application's middle-dot diagnostic. The application checks did not depend on that setting.

## Environment and capture geometry

- Windows 11 Pro, `10.0.26100` (Build 26100); CPython `3.12.10` x64; `fugashi` installed and selected as `python:fugashi`.
- Two displays: primary `1920x1080`, secondary `1024x768`.
- Native system DPI: `96` (100%). Tk scaling: `1.2496924969249692` (approximately 125%). Main-window geometry: `860x640`; Options modal: `900x650`.
- Light and Dark theme captures used Win32 `PrintWindow` with `PW_RENDERFULLCONTENT`. The eight PNG files and pixel dimensions are indexed below.

## Results

### Existing live-Tk suites

| Suite / test | Result | Details |
|---|---:|---|
| `tests.test_stab_w0_02_teardown_lifecycle` | **9 PASS** | 9 tests, 0 fail, 0 skip, 0 error. `test_01_weakref_release_after_destroy` confirmed `weakref.ref(app)() is None`. |
| `tests.test_pa02b_live_tk::test_01` | PASS | Dialogue/Dual symmetry and restore prompt. |
| `tests.test_pa02b_live_tk::test_02` | PASS | All Script/Dual actor headers and dock synchronization. |
| `tests.test_pa02b_live_tk::test_03` | PASS | Ribbon/toggle/collapse/layout regression. |
| `tests.test_pa02b_live_tk::test_04` | **FAIL — documented baseline** | `tests/test_pa02b_live_tk.py:509`: expected at least 3 grid buttons for `category="mtl"`, found 0. This matches `docs/project/TEST_DEBT.md` §E.4: outdated pre-PA-03 layout assumptions. It is not attributed to Issue #46. |
| `tests.test_pa02b_live_tk::test_05` | PASS | Box 0 Dual View wrap and layout restoration. |
| `tests.test_pa02b_live_tk::test_06` | PASS | P0 fresh-open/startup restore/cross-file guard. |
| `tests.test_pa02b_live_tk::test_07` | PASS | All Script ruler and dock resize. |

Suite total: **6 PASS / 1 documented baseline FAIL / 0 SKIP / 0 ERROR**.

### MeCab executable

| Setup | Live `[Test]` result | Cold / warm |
|---|---|---:|
| Explicit `bin\mecab.exe` + `dic\ipadic` | PASS; `charset=utf-8`; returned `新(あたら)しい物語(ものがたり)が始(はじ)まる / 食(た)べた` | **47.8 ms / 0.4 ms** |
| Blank `dic_dir`, adjacent `bin\mecabrc` discovery | PASS; `-D` metadata probe and tokenization returned the same output and UTF-8 charset | **40.0 ms / 0.3 ms** |
| Options Save-gated `[Test]` | PASS; UTF-8 status and successful tokenization | **0.4 ms / 0.2 ms** |

Both warm executable measurements were below 5 ms. The blank-path run exercised the `mecabrc` expansion to IPADic; path/probe validation completed without reparse or traversal rejection, and the worker tokenized successfully. During normal test runs the supervised process was present; it was absent after each required lifecycle event.

### Python `fugashi` output

All outputs came from the installed `python:fugashi` backend with no errors:

| Target | `食べた` | `美しかった` |
|---|---|---|
| Hiragana | `食(た)べた` | `美(うつく)しかった` |
| Katakana | `食(タ)べた` | `美(ウツク)しかった` |
| Romaji | `食(ta)べた` | `美(utsuku)しかった` |
| Wakati | `食べ た` | `美しかっ た` |

### Real-Tk surfaces and lifecycle

- Bottom Dock Raw Text mounted the above-kanji Ruby canvas while `txt_raw_text` remained alive; its hidden `tk.Text` contained populated inline output. Collapse/expand refresh retained the Ruby view.
- Dialogue + Dual Source mounted the Ruby canvas while `source_text` remained alive and populated. Box 0 had no Ruby canvas, no horizontal scrollbar, and `wrap="word"`. MeCab OFF restored `source_scroll_x` before `source_text`; ON restored Ruby with a **0 px** source-row geometry difference.
- Wakati under `render_style="ruby"` returned spaced inline text in the visible `tk.Text` widget.
- All Script + Dual recycled pool cards carried `win_id`; visible Source cards displayed inline parentheses. Example: `日本語(にほんご)の美(うつく)しい物語(ものがたり)を食(た)べた。`.
- Options displayed the exact non-sandbox disclosure without clipping at the captured scroll position. `[Test]` was disabled after an unsaved target edit and enabled after `[Save MeCab Settings]`; the live test then passed.
- Clean-copy verification returned the original Japanese surface without generated MeCab readings such as `食(た)`.
- `mecab.exe` process count was 0 after MeCab OFF, 0 after the Options path draft edit, 0 after `app.destroy()`, and 0 at final audit. After Cancel, the committed consent continued to pass `[Test]` without saving the draft path.
- `weakref.ref(app)() is None` after rendering Ruby and destroying the real app.

## Screenshot index

All captures are Win32 `PrintWindow` PNGs in `issue46_mecab_qa_screenshots/`:

| File | Theme | Window pixels |
|---|---|---:|
| `dialogue_dual_ruby_light.png` | Light | 860x640 |
| `dialogue_dual_ruby_dark.png` | Dark | 860x640 |
| `raw_text_ruby_light.png` | Light | 860x640 |
| `raw_text_ruby_dark.png` | Dark | 860x640 |
| `all_script_dual_inline_light.png` | Light | 860x640 |
| `all_script_dual_inline_dark.png` | Dark | 860x640 |
| `options_mecab_light.png` | Light | 900x650 |
| `options_mecab_dark.png` | Dark | 900x650 |

`metrics.json` stores per-capture dimensions and PrintWindow return status, backend outputs and timings, suite outcomes, DPI values, UI checks, and process/weak-reference counts.

## Rollback

This delivery adds only the walkthrough, metrics, and eight screenshots to `Misora-Reference`; it changes no production checkout, tests, configuration, or code. To roll back the Reference publication, revert the single artifact commit in `Misora-Reference`. The native 125% display-scaling check remains pending and requires a monitor/session reporting 120 DPI; this run must not be used as evidence for that condition.
