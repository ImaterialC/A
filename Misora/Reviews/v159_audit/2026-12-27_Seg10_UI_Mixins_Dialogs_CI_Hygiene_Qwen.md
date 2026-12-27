# Misora-Editor — Segment 10 Blind Adversarial Audit Report (Qwen Archive)

**Archived by:** Lead Web AI (from user-supplied Qwen Segment 10 report replacing duplicate `Qwen_10markdown_20261228_0hmlm0lgm.md`)
**Target:** `ImaterialC/Misora-Editor` @ `v1.5.9` (`main@24380f09d8db820cfea581655af3e73e7e49800a` · `ai-slices@3af4fae6afbffd86d6be7cc1605fe9594890e502`)

## Executive Summary

| ID | Lens | Sev | Label | One-liner |
|---|---|---|---|---|
| B-01 | BUG | P2 | PROVEN | `ui/geometry.py:95-112,148-200` misparses Tk `-N` right/bottom offsets → restored window jumps to top-left (`+0+0`) |
| B-02 | BUG | P2 | SOURCE | `core/logger.py:282,289` writer thread mutates `_history` and `log_to_file` without `self._lock` |
| B-03 | BUG | P2 | SOURCE | `ui/dialogs/common.py:576,878` (`ScriptPastePreviewDialog`, `AutoWordWrapDialog`) call `grab_set()` unguarded → `TclError` crash path |
| B-04 | BUG | P2 | PROVEN | `ui/ruby_layout.py:159-186` `hit_test_token` exact-boundary row tie snaps to wrong row |
| B-05 | BUG | P3 | PROVEN | `ui/ruby_layout.py:188-201` `_clamp_range` wholly-out-of-range selection returns first/last token instead of `""` |
| B-06 | BUG | P3 | SOURCE | `ui/dialogs/debug_console.py:22-26` `ERROR` filter drops `CRITICAL` entries that `_render` colors as `ERROR` |
| B-07 | BUG | P2 | SOURCE | `tools/generate_symbol_index.py:121,26,63,76` strict `utf-8` vs CI `utf-8-sig` BOM contradiction; `core/*.py` misses `core/glossary_v4/` & `core/mecab/`; quoted porcelain `.py"` missed |
| B-08 | BUG | P2 | SOURCE | `core/win_clipboard.py:150-151` `win32_clipboard_get` returns `""` (not `None`) for CF_TEXT-only clipboard, suppressing Tk fallback |
| B-09 | BUG | P3 | SOURCE | `core/boot_guard.py:22-24,63-66,128-129` lacks `faulthandler.enable()` and silently loses crash log if app dir is read-only under `pythonw` |
| BL-01 | BLOCK | P1 | SOURCE | `core/logger.py:238,253` prints to `sys.stdout` (`flush=True`) **while holding `self._lock`** → full-app freeze under Windows QuickEdit or blocked pipe |
| BL-02 | BLOCK | P2 | SOURCE | `core/win_clipboard.py:87-88,115-126,147-172` retry budget ~3.2s synchronously on UI thread |
| BL-03 | BLOCK | P2 | PROVEN | Hosted CI runs only 43 of 129 `tests/test_*.py` files; several headless safety suites excluded |
| BL-04 | BLOCK | P2 | SOURCE | `misora_console.bat:9,15,21` omits `PYTHONUTF8=1`/`PYTHONIOENCODING=utf-8`; logger swallows `UnicodeEncodeError` on redirected stdout |
| BL-05 | BLOCK | P3 | PROVEN | Hosted CI never installs `requirements.txt` (`UnityPy`, `Pillow`) |
| OE-01..07 | OVERENG | — | MIXED | 3 AI indexes; `AGENTS.md` only 38 B below 6,144 B cap; ledger sprawl; `fetch-depth: 0`; luminance pivot `0.5` (`continuation_warning.py:31`) vs `0.179` (`theme_utils.py:80`); orphan `ruby_view.py:477` `grab_release()`; `PROJECT_STATE.md` drift |
