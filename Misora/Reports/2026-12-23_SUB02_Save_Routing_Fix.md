# SUB-02 save routing handoff

**Changes** — Uncommitted on `feat/sub-02-desktop-ui` over `acfb750bb773f22784c252c1565a51e88c890f25`. In [the failed guard](2026-12-23_SUB02_Verification_Report.md), Tk forwarded a missing session lookup to the mocked interpreter. In `misora.py`, `on_save()` and sibling subtitle checks now read instance state through `vars(self)`. Missing fields no longer select movie mode or fabricate a workspace or preference. In `ui/mixins/shell_integration.py`, drop identity checks read the current instance session again after batch safety review. Search/replace already gates on instance state. Shared lookup behavior, fixtures and prepared tests are unchanged.

**Test Focus** — Rerun Test15's seven persistence guards and secondary XUAT abort first. Check missing and explicit None sessions, active movie save, shortcut routing, workspace teardown and a tab change during drop review.

**Remaining Chores** — One Windows `py -3.12 -B -W error::SyntaxWarning -` in-memory compile of both edited files passed. No tests or lint run for this fix. Focused tests, structural locks, 42-suite CI, live smoke, docs review and N-4 remain pending. No source commit or push. Roll back only the instance lookup edits if needed, preserving the existing SUB-02 work.
