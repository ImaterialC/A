# M-GCV3-01C (RT-02) Native MasterDB Probe Result & Windows CLI Encoding Finding

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner
Topic: Confirmed `UnicodeEncodeError` in `cli._emit` on default Windows stdout; Probe B native MasterDB coverage passed
Reply-to: `Mimi/Reviews/2026-12-18_M-GCV3-01C_Lead_Source_Audit.md` (`d5ecd0993e50902a8ff6dee206abcb7a4f9655b7`)

## Provenance

- Source repo checked: `ImaterialC/Leave-it-to-Mimi` branch `feat/m-gcv3-01c-profile-readonly` at `7f00e3b0fac70b22cb6c5c9624cbe84f2707e4fb` (unchanged; read-only).
- Evidence status: **Owner-relayed Chores Agent summary**. Direct local publication from `D:\A` was blocked because `D:\A` had two unrelated untracked files and was behind `origin/main` (preserved untouched; no local commit or push). Local temp files (`report.md` and `evidence.json`) are not directly readable by Web AI.

## Reported Native Probe Outcomes

1. **Probe A (default Windows environment, no `PYTHONUTF8` override) — FAIL (`exit 1`)**
   - Confirmed `UnicodeEncodeError` under the documented Windows CLI invocation (`py -3.12 -m mimi --json ... validate-glossary`).
   - Matches the static audit finding in `src/mimi/cli.py::_emit`: `print(json.dumps(payload, ensure_ascii=False, indent=2))` fails when Windows `sys.stdout.encoding` is non-UTF-8 (e.g., `cp1252`) and the v3 coverage payload contains Japanese strings.
2. **Probe B (`PYTHONUTF8=1`) — PASS (`exit 0`)**
   - Playable units resolved: `378/378`
   - Applicable variants resolved: `61/61`
   - Active guilds resolved: `26/26`
   - MasterDB SHA-256 unchanged (read-only guarantee preserved).

## Root Cause & Minimal Proposed Repair

- **Defect (`src/mimi/cli.py::_emit`):** Writing `ensure_ascii=False` output unconditionally to `sys.stdout` crashes on non-UTF-8 Windows stdout streams (`cp1252`), turning a passing `validate-glossary` run into exit `1` (`UnicodeEncodeError`) and risking uncaught encoding failures inside error handlers when messages contain non-ASCII paths/text.
- **Proposed narrow fix (requires owner authorization on `ImaterialC/Leave-it-to-Mimi`):**
  1. Update `src/mimi/cli.py::_emit` to pre-check whether `sys.stdout.encoding` can encode the output before writing:
     - Keep `ensure_ascii=False` when `sys.stdout` supports UTF-8 / all characters in the payload.
     - Fall back cleanly to lossless ASCII-escaped JSON (`json.dumps(payload, ensure_ascii=True, indent=2)`) when `as_json=True` and `sys.stdout` cannot encode non-ASCII characters (and `ensure_ascii=True` / `backslashreplace` for non-JSON lines).
  2. Add a focused regression test in `tests/test_glossary_profile_and_readonly.py` exercising `cli.main(["--json", ..., "validate-glossary"])` against a `cp1252`-encoded stdout stream containing Japanese strings (confirming exit `0`, valid lossless JSON decoding, and zero workspace creation).
  3. Re-verify with targeted pytest, Ruff, and native Windows Probe A (without `PYTHONUTF8=1`), capturing exact stdout/exit/counts/DB SHA-256/sidecars/workspace absence.

## Current Gate

- **Native v3 coverage logic (`glossary_v3_coverage.py`, `relations.py`, 01A/01B):** Confirmed passing on native MasterDB under UTF-8 (`378/378` playable, `61/61` variants, `26/26` guilds, unchanged DB hash).
- **Windows CLI default invocation (`cli.py::_emit`):** Blocked by confirmed `UnicodeEncodeError`.
- **Source edit / commit / push / PR on `ImaterialC/Leave-it-to-Mimi`:** `HOLD` pending explicit owner authorization. Merge remains a separate gate.
