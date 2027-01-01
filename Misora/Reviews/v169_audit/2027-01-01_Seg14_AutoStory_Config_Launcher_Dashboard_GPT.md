# Segment 14 — Auto Story Config / Kyouka / Launcher / Dashboard Audit

**Target:** ImaterialC/Misora-Editor main at 8ced16c5a67a0bab8b144685a136009941e8a8e9 (v1.6.9).  
**Scope:** core/story_config.py, core/story_kyouka.py, core/story_launcher.py, core/story_dashboard.py, story.bat. The core/story_workflow.py CLI parser was inspected only as the story.bat entrypoint/argument-validation integration boundary.  
**Method:** Canonical source fetched at the pinned commit; no UnityPy. Sandbox probes used isolated copies of the relevant pure-Python renderer/JSON/validation logic, Node 22 syntax and mock-DOM execution, temporary files, and a loopback HTTP harness following the pinned request-handler flow.

## 1. BUG (P0/P1/P2)

### BUG-01 — [P2] [PROVEN-IN-SANDBOX] Snapshot data can collide with the @LIVE_CONFIG@ template token

**Location:** core/story_dashboard.py:79-82 (_json_script_payload), core/story_dashboard.py:84-105 (render_unified), with the failing parse at core/story_dashboard.py:407-409.

render_unified() inserts serialized user/run data at @SNAPSHOT@ and then performs a final global .replace("@LIVE_CONFIG@", ...). _json_script_payload() escapes <, >, and &, but not the template marker itself. Consequently, any snapshot field containing the literal substring @LIVE_CONFIG@ is rewritten after it has already been JSON-encoded. For example, a title or prompt containing prefix@LIVE_CONFIG@suffix is changed into text containing the raw serialized live-config object, including unescaped quotation marks. JSON.parse(byId("snapshot").textContent) then throws before the dashboard can render.

**Reproduction:** Rendered a synthetic view with episodes[0].title = "prefix@LIVE_CONFIG@suffix". Parsing the extracted snapshot script failed with JSONDecodeError. Ordinary data and the tested </script>, quote, backtick, U+2028, and Unicode payloads parsed successfully.

**Impact:** A rare but valid title, path, reason, or copied prompt containing the marker can break the entire dashboard for that run. This is not an XSS finding; it is a serialization/template-substitution correctness defect.

**Fix:** Resolve all template placeholders before inserting serialized snapshot data, or use a one-pass template substitution that only replaces tokens present in the original template. Add a regression fixture with @LIVE_CONFIG@ embedded in multiple snapshot string fields.

### BUG-02 — [P2] [PROVEN-IN-SANDBOX] Manually collapsed nested panels reopen after redraw on small runs

**Location:** core/story_dashboard.py:417-423 (getUiState), core/story_dashboard.py:626-627 (nested segment details state).

For runs with six or fewer batches, getUiState() initializes ui.allExpanded to true. A manual close only removes that batch ID from ui.expandedBatches; it does not turn off ui.allExpanded or store a per-batch collapsed override. On the next redraw, det.open = ui.expandedBatches.has(b.id) || (ui.allExpanded && !done) therefore reopens the panel regardless of the user's close action.

**Reproduction:** Rendered a two-batch Hybrid fixture. Both nested panels initially opened. After setting one panel closed and invoking its ontoggle, changing the batch-search field redrew the cards and reopened the panel. The same redraw path is used by live health refresh.

**Impact:** Users cannot keep an individual nested segment panel collapsed across search/filter redraws or live refreshes on small runs. The larger 160-batch case does not hit the default-allExpanded branch.

**Fix:** Track explicit per-batch open/closed overrides while global expand/collapse is active, or leave global expand mode when a user manually changes one panel. Add a regression test for manual collapse followed by search redraw and health refresh.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

**No confirmed OVERENG finding.** The requested 160-parent-batch / 160-nested-segment Hybrid fixture rendered to 114,454 bytes of HTML. The snapshot contained all 160 batches; the UI rendered 25 batch cards and 50 episode rows per page, and advanced to page 2 of 7. The complete JavaScript passed node --check. Full-list filtering/materialization is O(N), but this fixture did not demonstrate pathological payload growth, unbounded DOM creation, or an impractical interaction cost. Pagination bounds the rendered batch and episode rows.

## 3. OPINI / KRITIK / SARAN (OPINION)

### OPINION-01 — [SOURCE-OBSERVED] Config JSON is materially more permissive than Kyouka JSON

**Location:** core/story_config.py:157-168 (load_misora_config); compare core/story_kyouka.py:148-166 (_decode_strict_json).

The config loader calls ordinary json.loads() and requires only a dictionary root. Unlike the Kyouka decoder, it does not reject duplicate object keys, non-standard NaN/Infinity, overflowing exponents, or escaped lone surrogates. The sandbox fixture confirmed that config loading accepts these cases (duplicate keys become last-value-wins), while the Kyouka decoder rejects them. This is local configuration, not remote Kyouka output, so it is not classified as a bug here; nevertheless, silent duplicate-key resolution can make hand-edited settings ambiguous, and non-finite values are not interoperable JSON.

**Suggestion:** Consider applying duplicate-key detection, parse_constant rejection, and UTF-8 round-trip validation to config input too. If permissive legacy compatibility is intentional, document the difference and test the save/reload behavior for those values.

### OPINION-02 — [SOURCE-OBSERVED] file:// dispatch-state storage is best-effort and not workspace-namespaced

**Location:** core/story_dashboard.py:436-440 (getSentSet).

The storage key is only misora_sent_ plus the run ID. Both reads and writes correctly catch storage exceptions, so a browser that denies localStorage does not crash dashboard rendering; however, dispatch marks will not persist in that case. The key also does not include a dashboard/workspace identity. Since file:// storage behavior varies by browser, separate local dashboards may not receive the isolation a user expects if they share a storage area and have colliding run IDs.

**Suggestion:** Namespace the key with a stable dashboard identity in addition to the run ID, and make the non-persistent fallback visible (rather than silently presenting a mark that disappears on reload). The sandbox simulated localStorage throwing a SecurityError and confirmed rendering continued; native browser-specific file:// origin sharing was not tested.

### OPINION-03 — [SOURCE-OBSERVED] “Check Batch Health” is a dashboard control, not a CLI action

**Location:** core/story_dashboard.py:365 (button label); core/story_launcher.py:856-858 (main-menu integrity item); core/story_workflow.py:1592-1596 (CLI action choices).

The browser button is labeled “Check Batch Health.” The CLI action choices instead expose check-integrity and inspect-translations; the launcher menu labels option 7 “Check Installed Integrity.” There is no check-health CLI action in the parser. The distinction is defensible—the dashboard button refreshes live run health, while the installed-integrity workflow audits installed bundles—but the similar health/integrity language can make the invocation path unclear.

**Suggestion:** Document the dashboard-only nature of “Check Batch Health” and consistently distinguish live run refresh from installed bundle integrity checks in help text and menu copy.

### OPINION-04 — [SOURCE-OBSERVED] UTF-8 handling is explicit; legacy CP1252 config recovery could be clearer

**Location:** story.bat:3-8; core/story_config.py:157-168; core/story_launcher.py:1658-1664.

story.bat switches the console to code page 65001 and sets PYTHONUTF8=1. Config and Kyouka JSON parsing still explicitly require UTF-8 (the config reader accepts a UTF-8 BOM; Kyouka stdout parsing does not). A CP1252 byte fixture therefore fails cleanly with a Unicode decode error rather than being silently reinterpreted. In the launcher, the resulting config-read failure is routed to the “corrupt config” recovery prompt, including the backup-and-reset option. That protects the original file, but the wording may mislead users whose JSON is valid CP1252 rather than structurally corrupt.

**Suggestion:** Keep strict UTF-8 as the write format, but distinguish “invalid UTF-8 encoding” from malformed JSON in the recovery prompt and explain that the original is backed up before reset. The available sandbox was Linux; story.bat, Windows drive/UNC normalization, native folder pickers, and clip.exe were not executed on Windows.

### Probe evidence and limits

- **[PROVEN-IN-SANDBOX]** Config/Kyouka pure-function fixtures: missing config returns {}; empty/truncated/non-object inputs fail; CP1252 bytes are rejected as non-UTF-8; config accepts a UTF-8 BOM while Kyouka stdout rejects it; Kyouka rejects duplicate keys, escaped lone surrogates, NaN, and overflow-to-infinity. The config parser's permissive cases are recorded in OPINION-01.
- **[PROVEN-IN-SANDBOX]** ADV manifest fixtures: valid storydata rows are filtered and hashes normalized to lowercase; duplicate IDs, bad MD5 values, and an empty/nonmatching manifest fail. A syntactically recognized LipSync-only manifest is accepted with no translatable rows, matching the saw_lipsync branch in core/story_config.py:692-709.
- **[PROVEN-IN-SANDBOX]** Token boundary fixtures accepted 4,000 and 500,000 batch tokens and 25,000 and 2,000,000 agent-parent tokens; rejected adjacent out-of-range values and booleans. The defaults read from story_config.py were Hybrid agent 400,000, Hybrid agent segment 120,000, Hybrid batch 18,000, ZIP batch 25,000, and Web batch 18,000.
- **[PROVEN-IN-SANDBOX]** Dashboard HTML had exactly three script elements; the snapshot JSON parsed for normal and hostile script/quote/backtick/Unicode cases; CSP nonce values matched the script and style nonce attributes; executable JavaScript passed Node syntax checking. The marker collision in BUG-01 was the failing adversarial case.
- **[PROVEN-IN-SANDBOX]** Node mock-DOM execution confirmed 25 visible parent cards, 50 visible episode rows, and seven batch pages for the 160-batch fixture. A simulated localStorage SecurityError did not prevent rendering. A rejected clipboard write exposed a selectable textarea fallback and did not mark the prompt as dispatched.
- **[PROVEN-IN-SANDBOX]** The isolated loopback handler harness returned 401 for missing, wrong, and duplicate token headers; 403 for cross-site fetch metadata and a mismatched Host; 200 for a valid token; and 404 for an unknown path. The dashboard root HTML route returned 200 without the API token, consistent with the source design (the API endpoint itself remains token-gated).
- **[SOURCE-OBSERVED]** Path precedence is CLI → environment → saved config → auto-discovery → defaults in core/story_config.py:336-415; output subfolder validation normalizes backslashes and rejects traversal/dot-prefixed/ignored segments in core/story_config.py:110-155. Kyouka inventory caches reject invalid schema/paths in core/story_config.py:818-878; Kyouka manifest enumeration and chunked sync validate manifest membership, result completeness, and bundle-relative paths in core/story_kyouka.py:373-489.
- **Environment limitation:** no Chromium executable or Windows runtime was available. Browser behavior was exercised through a Node mock DOM, not a native browser; file:// storage isolation, Windows path semantics, and clip.exe behavior remain unverified. No UnityPy was imported.