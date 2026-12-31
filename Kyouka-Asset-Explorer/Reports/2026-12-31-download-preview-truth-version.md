# Download preview clears after completion

Kyouka-Asset-Explorer · local branch `fix/download-preview-truth-version` · uncommitted against `5004b1633f84322a6cabeedb413f950ac34e8fbd`.

- **Changes** — In `src/dataminer.py`, `preview_targets` now records the resolved TruthVersion on `DataminePreview` using the same value as the request key. In `src/gui.py`, `_current_preview_key` and the preview completion callback read that field. Previously both read the last request key element, now bundle names or None, so a known version caused the summary refresh to clear fresh rows. Request matching is unchanged.
- **Test Focus** — Recheck the reported 10072000 preview (5,676 files, 1.36 GB) with matching inputs. Confirm rows survive completion and tab changes. Cover automatic cold discovery, pinned versions, bundle selection, download reuse and genuine invalidation after filter or version changes.
- **Remaining Chores** — Python AST syntax check passed for both files. GUI, tests and lint unverified. Review docs, version and delivery. Python quality checks already failed on the base revision. Verify CI separately on the fix.
