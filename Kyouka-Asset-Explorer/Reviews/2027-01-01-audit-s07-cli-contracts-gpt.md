# S07 Audit — CLI Contracts, JSON Reports & Entrypoints

**Project:** ImaterialC/Kyouka-Asset-Explorer  
**Target:** v1.1.6, pinned at \`81fcce33c4fa2f508e6f746d76a61c97ddfa2016\`  
**Audit date:** 2027-01-01  
**Scope:** \`src/cli.py\`, \`src/cli_json_reports.py\`, \`kyouka_asset_explorer.py\`, \`priconne_asset_extractor.py\`, \`pae_gui.py\`, \`example.py\`  
**Review stance:** independent adversarial review; findings are limited to observable source behavior and the sandbox checks described below.

## Executive verdict

The CLI has a stronger machine-output foundation than its size suggests: the list, sync, and Master DB JSON paths explicitly keep worker/log output off stdout, and the normal download/list/update paths mostly distinguish success (0), operational failure (1), usage error (2), and cancellation (130). The main issues are at the boundaries between the launcher and parser, plus a few contract inconsistencies.

**Finding count:** 4 Medium, 3 Low. No Critical or High finding identified in this scoped review.

The most actionable defects are:

1. The requests preflight hand-parses argv before argparse and can turn invalid modifier-only invocations into misleading JSON “command failed” reports rather than usage errors.
2. The interactive CLI prints characters that CP932 cannot encode; the frozen entrypoint only switches to UTF-8 for redirected, non-TTY streams.
3. Atlas cancellation is serialized as cancelled but exits 1 rather than 130.
4. Non-frozen headless commands can silently inherit a configuration file from their current working directory.

The Unit CG preset did not regress between 1.1.5 and 1.1.6. The frozen \`--cli\` route is statically coherent, but I did not run a built Windows executable.

## 1. Evidence and test boundaries

### Pinned-source verification

The review used the requested commit, not the repository’s moving branch. The pinned \`src/cli.py\` blob is \`55a97e7322365169976bab15dcfdd5e298870f3e\` (103,282 bytes; 2,456 lines). The immediate parent is v1.1.5, and its \`src/cli.py\` has the same blob SHA. The pinned \`src/cli_json_reports.py\` is 15,872 bytes / 464 lines.

The six requested files were inspected at the pinned ref. Related source was consulted only to resolve scoped behavior, including \`src/config.py\`, \`src/gui.py\`, \`src/atlas_utility.py\`, \`src/bundle_renamer.py\`, and the release build script.

### Sandbox checks actually run

The sandbox reports **UnityPy unavailable**. I therefore did not invoke Unity extraction and do not claim runtime validation of UnityPy-dependent behavior.

The container could not clone the full GitHub repository because it had no working DNS/network route to GitHub. I consequently ran subprocess checks against a local harness reproducing the pinned \`priconne_asset_extractor.py\` preflight helpers and their JSON fallback branches, with \`python -S\` to force the missing-requests condition. I also ran isolated argparse/exit-expression checks and a CP932 encoding check. This is useful evidence for the reproduced branches, but it is **not** a full-project subprocess run of \`src.cli\`; the repository’s own test suite was inspected, not executed.

| Check | Result |
|---|---|
| Missing-requests \`--update-master-db --json\`, \`--list-bundles --manifest … --json\`, and \`--manifest=… --no-convert --json\` | Each subprocess emitted one parseable JSON line, exit 1, empty stderr. |
| Missing-requests \`--json --apply\` | Incorrectly emitted a \`normalize_bundle_names\` error payload, exit 1. |
| Missing-requests \`--json --db other.sqlite\` | Incorrectly emitted an \`export_unit_jsonl\` error payload, exit 1. |
| Missing-requests \`--help\` | No help output; dependency error on stderr, exit 1. |
| Default argparse abbreviation behavior | \`allow_abbrev\` is true; isolated parse accepted \`--updat\` as \`--update-master-db\`. |
| Exit-expression checks | Standard summary mapping produced 0 / 1 / 130; the atlas cancellation expression produced 1. Invalid argparse input produced 2. |
| CP932 output check | Printing the exact interactive title failed with \`UnicodeEncodeError\` under CP932. |
| Launcher import-isolation check | Importing the launcher alone loaded none of \`tkinter\`, \`src.gui\`, \`UnityPy\`, \`PIL\`, or \`pystray\`. |

### Extraction status

- \`--manifest … --convert\` and \`example.py\` calls that request Unity image/text conversion: **[STATIC-VERIFIED] route only / [UNVERIFIED-RUNTIME] extraction**.
- \`--export-unity-text\`: **[STATIC-VERIFIED] dispatch only / [UNVERIFIED-RUNTIME] Unity parsing**.
- No UnityPy extraction subprocess was run. No Windows CP932 console or frozen EXE was available for an end-to-end run.

## 2. Real bugs and contract risks

### F-01 — Missing-requests preflight mistakes modifier flags for command selectors

**Severity: Medium**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Locations:** [priconne_asset_extractor.py:52–61](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/priconne_asset_extractor.py#L52-L61), [priconne_asset_extractor.py:64–205](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/priconne_asset_extractor.py#L64-L205), [priconne_asset_extractor.py:217–230](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/priconne_asset_extractor.py#L217-L230).

The launcher calls \`_ensure_requests(args)\` before the CLI parser. Its command detectors include options that are modifiers, not operations: \`_has_bundle_name_option\` treats \`--apply\`, \`--bundle-family\`, and \`--batch-id\` as sufficient to select bundle naming; \`_has_unit_export_option\` treats \`--db\` and \`--overwrite\` as sufficient to select unit export. If requests is unavailable, the preflight emits a fabricated command-shaped JSON failure without ever asking argparse whether the invocation is valid.

**Reproduced:**
- \`--json --apply\` became a \`normalize_bundle_names\` error report.
- \`--json --db other.sqlite\` became an \`export_unit_jsonl\` error report.

With requests installed, the pinned CLI’s early command routes parse these arguments and reject them because the required operation (\`--normalize-bundle-names DIR\` or \`--export-unit-jsonl UNIT_ID\`) is absent. Those are usage errors and should be exit 2, not an operation-shaped error report with exit 1. This means invalid invocations behave differently depending on whether requests happens to be installed.

The scanner also recognizes only exact tokens for several operations. An abbreviated option accepted later by argparse can miss the preflight’s JSON fallback and instead produce a plain dependency error.

**Recommendation:** parse argv once before dependency checks. Keep dependency availability as a post-parse validation of the selected command, and build the missing-dependency response through the same command report serializer used by the real command. Do not maintain a second ad-hoc command recognizer in the launcher.

### F-02 — Interactive CLI crashes on CP932 consoles

**Severity: Medium**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Locations:** [src/cli.py:1864–1867](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L1864-L1867), [src/cli.py:42–110](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L42-L110), [kyouka_asset_explorer.py:39–45](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/kyouka_asset_explorer.py#L39-L45).

\`run_interactive()\` prints an em dash (U+2014) and a middle dot (U+00B7) immediately on startup. The preset list also contains em dashes. CP932 cannot encode these characters. A sandbox process with CP932 stdout reproduced \`UnicodeEncodeError\` on the exact title string.

The frozen wrapper only reconfigures stdout/stderr when the stream is **not** a TTY. A normal Windows console is a TTY, so the path used by \`--cli\` (and GUI-to-CLI fallback) does not get UTF-8 protection before \`run_interactive()\` prints its title. The normal script launcher has no equivalent stream reconfiguration.

**Impact:** on a Windows installation whose console encoding is CP932, the interactive CLI can terminate before displaying its menu. This is not a UnityPy issue.

**Recommendation:** establish a console encoding policy in the common entrypoint for both stdout and stderr, including TTY streams. UTF-8 with \`errors="replace"\` is preferable to an uncaught encoding exception. Alternatively, ensure all interactive strings are representable on legacy Windows code pages, but that is harder to keep true as labels evolve.

### F-03 — Atlas cancellation returns 1 instead of 130

**Severity: Medium**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Location:** [src/cli.py:1945–2011, _run_atlas](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L1945-L2011).

\`_run_atlas\` catches \`KeyboardInterrupt\` and \`AtlasCancelled\`, and correctly labels the payload \`outcome="cancelled"\`. Its final return expression, however, is 0 only for \`outcome=="ok"\` and 1 for every other outcome. Therefore atlas cancellation exits 1, not 130.

The other major command paths explicitly return 130 for cancellation: \`_summary_exit_code\`, Master DB update, bundle inventory, sync, unit JSONL export, and bundle-name normalization/revert. The sandbox check of the atlas return expression reproduced 1.

**Impact:** shell scripts and orchestrators cannot distinguish an atlas user cancellation from an ordinary failure using the process status, even though the JSON payload says cancelled.

**Recommendation:** return 130 when the atlas outcome is cancelled; preserve 1 for operation errors. Add a per-command exit-code contract test rather than testing only the generic download summary helper.

### F-04 — Headless commands can inherit a config from the caller’s working directory

**Severity: Medium**  
**Evidence: [STATIC-VERIFIED]**  
**Locations:** [src/config.py:486–506, RuntimeSettings.load](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/config.py#L486-L506), [src/cli.py:2054–2072, _run_export_unit_jsonl](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L2054-L2072), [src/cli.py:2429–2455, main](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L2429-L2455).

When no explicit path is supplied and the process is not frozen, \`RuntimeSettings.load()\` checks the application config, then legacy config, then the current working directory’s \`kyouka_config.json\` and \`pae_config.json\`. The source comment identifies this as backward-compatibility behavior for older direct launches.

The headless paths for \`--update-master-db\` and \`--list-bundles\` load these settings; the \`--manifest\` path also loads them; \`--export-unit-jsonl\` does so when \`--db\` is omitted. Consequently, running automation from a directory containing an old or unrelated Kyouka config can silently select its provider, output directory, version, timeouts, conversion preferences, or file mode. This is a **read** inheritance issue, not a finding that these commands write \`kyouka_config.json\`.

The leak does **not** apply to the current atlas or bundle-name utility routes: those return through their dedicated handlers before the central \`RuntimeSettings.load()\` branches. Frozen mode also disables the CWD candidate search.

**Recommendation:** make config provenance explicit for automation: support an explicit \`--config PATH\` and a documented \`--no-config\`/hermetic mode, or stop consulting CWD by default outside a deliberate legacy mode. Include the selected config source in JSON effective settings. Keep provider selection for Master DB operations explicit rather than implicit in the process working directory.

### F-05 — Global argparse abbreviation is still enabled for most commands

**Severity: Low**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Locations:** [src/cli.py:718–725, _build_arg_parser](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L718-L725), [src/cli.py:2202–2225, main](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L2202-L2225).

The parser is created without \`allow_abbrev=False\`. The main function disables abbreviation only for bundle naming, unit JSONL export, and atlas branches. The general command surface—including \`--update-master-db\`, \`--list-bundles\`, and download flags—retains argparse’s default abbreviation behavior.

A sandbox argparse check confirmed that \`--updat\` is accepted as \`--update-master-db\`. This matters because the Master DB command can update local state, and because adding a future option can change which prefix is considered unique. It is also undesirable in scripts that should fail closed on typos.

**Recommendation:** set \`allow_abbrev=False\` globally. Where short forms genuinely help humans, declare them as explicit aliases so their meaning is stable.

### F-06 — Help and version actions are blocked by the requests preflight

**Severity: Low**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Locations:** [priconne_asset_extractor.py:64–85](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/priconne_asset_extractor.py#L64-L85), [priconne_asset_extractor.py:217–230](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/priconne_asset_extractor.py#L217-L230), [src/cli.py:721–730](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L721-L730).

The launcher checks for requests before delegating to argparse. With requests absent, \`--help\` and \`--app-version\` cannot reach argparse’s built-in help/version actions. The sandbox reproduced \`--help\` returning 1 with no help text. This unnecessarily prevents users and support scripts from discovering valid options or the installed version while diagnosing a missing dependency.

**Recommendation:** handle help/version before runtime dependency checks, or parse once and skip command dependency validation for parser actions that do not execute a command.

### F-07 — Missing-requests update report hardcodes the provider

**Severity: Low**  
**Evidence: [STATIC-VERIFIED]**  
**Location:** [priconne_asset_extractor.py:134–153, _ensure_requests fallback](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/priconne_asset_extractor.py#L134-L153).

The synthetic \`--update-master-db --json\` fallback always reports \`provider="official_cdb"\` and an empty DB path. Since this preflight runs before \`RuntimeSettings.load()\`, it cannot know whether the user has configured Robo Ninon or Custom as the provider. A missing dependency can therefore produce a formally valid but factually misleading error report about which backend was selected.

**Recommendation:** either emit an explicit unknown/unresolved provider in preflight errors, or defer the report to a shared serializer after configuration resolution. Do not assert a provider that has not been read.

## 3. Checks that passed or did not produce a finding

### JSON stdout purity

**[STATIC-VERIFIED]** The principal report-producing paths are structured to keep incidental output away from JSON stdout:

- Master DB update and bundle inventory redirect backend stdout to stderr while JSON mode is active, then print the report after leaving the redirect context ([src/cli.py:1084–1093](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L1084-L1093), [src/cli.py:1220–1234](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L1220-L1234)).
- Sync JSON keeps its work inside stdout-to-stderr redirection and emits the final report afterward ([src/cli.py:1330–1355](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L1330-L1355)).
- Unit JSONL export uses the same redirect pattern ([src/cli.py:2054–2064](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L2054-L2064)).

The scoped source does not show direct printing in the atlas utility or bundle-renamer implementation. The repository’s existing tests also contain explicit stdout-purity assertions for update/list/sync workflows (\`tests/test_cli_update_master_db.py\` and \`tests/test_cli_bundle_json.py\`). Those tests were inspected, not executed in this environment. No full-project runtime guarantee is claimed here.

### Exit codes outside atlas

**[STATIC-VERIFIED]** The common download summary maps success/failure/cancellation to 0/1/130. List and sync have corresponding status mappings; update and unit-export/rename paths explicitly distinguish cancellation. Argparse’s normal usage-error path remains 2. Atlas is the outlier described in F-03. The repository has unit tests for the summary path in \`tests/test_cli_exit_codes.py\`, but I did not run them.

### Unit CG preset consistency

**[STATIC-VERIFIED]** No v1.1.5 → v1.1.6 preset regression was found. The immediate parent of the pinned release has version 1.1.5, and its \`src/cli.py\` blob SHA is identical to the v1.1.6 blob. The Unit CG entry in \`PRESETS\` remains the \`bg2_assetmanifest\` / \`^bg_still_unit_[0-9]+\\.unity3d$\` / \`a/\` target with image conversion guidance ([src/cli.py:42–110](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/cli.py#L42-L110)). The GUI imports this same \`PRESETS\` object rather than maintaining a second copy ([src/gui.py:49](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/src/gui.py#L49)).

\`example.py\` demonstrates a narrower older-style sample query (\`bg\` plus a \`still_unit_1001..\` name filter); it is not the source of the GUI preset and does not indicate preset drift.

### Frozen EXE and --cli routing

**[STATIC-VERIFIED]** The PyInstaller entrypoint is \`kyouka_asset_explorer.py\`; in frozen mode it prepares \`KyoukaData\`, calls the legacy-compatible \`priconne_asset_extractor.main\`, and reconfigures redirected streams. That launcher strips a standalone \`--cli\` before forwarding to \`src.cli.main\`, allowing the empty-argument route to enter \`run_interactive()\`. I found no static routing regression for standalone \`--cli\` ([kyouka_asset_explorer.py:33–45](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/kyouka_asset_explorer.py#L33-L45), [priconne_asset_extractor.py:217–269](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/priconne_asset_extractor.py#L217-L269)).

The release build script packages this entrypoint and smoke-tests \`--app-version\` and \`--help\` from a temporary working directory ([.github/release/build.py:12–31](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/81fcce33c4fa2f508e6f746d76a61c97ddfa2016/.github/release/build.py#L12-L31)). It does not appear to smoke-test standalone \`--cli\` on the built EXE. Actual frozen-binary routing therefore remains **[UNVERIFIED-RUNTIME]**, despite the coherent static path.

## 4. Overengineered / impractical design observations

### 103 KB CLI module is carrying too many roles

**[STATIC-VERIFIED]** The 2,456-line \`src/cli.py\` currently owns interactive menus and presets, parser construction, command validation/dispatch, bundle sync/list reports, Master DB update, atlas operations, unit JSONL export, bundle normalization/revert, parser lab, CDB/Unity text export, alias resolution, glossary output, and download/retry flows.

The biggest concern is not line count by itself: it is that unrelated command families share one hand-maintained parser and a long sequence of operation-selection branches. A small change to a new operation can affect help, option conflicts, JSON eligibility, dispatch order, and launcher heuristics. The strict-option handling for only three families is a symptom of the resulting complexity.

**Practical split:**
- Keep a thin CLI entrypoint and parser registry.
- Move operations to modules such as \`cli/bundles.py\`, \`cli/master_db.py\`, \`cli/atlas.py\`, \`cli/unit_export.py\`, \`cli/bundle_names.py\`, and \`cli/diagnostics.py\`.
- Move \`PRESETS\` to a small shared preset module so the GUI does not import a large CLI module simply to obtain constants.
- Use argparse subcommands for new surfaces while retaining old flags as compatibility aliases for at least one transition period.

### Three entrypoints plus one example, not four equivalent launchers

**[STATIC-VERIFIED]** The three actual launch/entrypoint scripts in scope have distinct but overlapping duties:
- \`kyouka_asset_explorer.py\`: primary/frozen wrapper and portable-data setup.
- \`priconne_asset_extractor.py\`: legacy-compatible general dispatcher, dependency preflight, GUI fallback, and CLI dispatch.
- \`pae_gui.py\`: dedicated GUI-only dependency check and launch path.

\`example.py\` is not a launcher; it is a direct \`Dataminer\` API usage sample. The duplication worth reducing is the startup/dependency/error policy across the three entrypoints, not counting the example as a fourth launcher. Keep the compatibility filenames, but delegate them to one shared bootstrap with explicit modes: GUI, interactive CLI, and command.

### JSON contracts are only partially centralized

**[STATIC-VERIFIED]** \`src/cli_json_reports.py\` centralizes the list and sync bundle schemas and shared \`CliJsonError\` classification. Other command families use their own serializers or hand-built dictionaries: Master DB result, atlas result, unit JSONL result, bundle rename report, and alias resolution. The missing-requests launcher then duplicates several of those payload shapes again.

The external differences are visible: list/sync use an object-valued error with stage/cause/retryability/message, while some other command reports use a string error or a diagnostics array. Different command data shapes are reasonable; inconsistent envelope semantics are not.

**Practical contract proposal:** standardize the outer envelope across JSON commands:

- \`schema_version\`, \`application_version\`, \`command\`
- \`status\` (\`ok\`, \`partial\`, \`error\`, \`cancelled\`, \`no_matches\`, as applicable)
- \`complete\`, \`warnings\`, \`error\` (nullable structured object)
- command-specific payload under \`data\`

Keep each command’s own typed data model. Do not force unrelated data into one giant schema. Centralize error shape, versioning, serialization, and exit-code mapping instead. Generate dependency-failure reports from the same contract definitions.

### Flag ergonomics and downstream automation

For humans, the flat flag surface makes related jobs discoverable in \`--help\`, but there are too many overlapping names: \`--output\`, \`--export-dir\`, \`--report-json\`/ \`--report\`, \`--overwrite\`, \`--unity-overwrite\`, \`--cdb-overwrite\`, \`--inspect-cdb\`/ \`--extract-cdb\`, and atlas operation flags. Some aliases are justified for compatibility, but the current surface is harder to memorize than a small command tree.

For downstream clients such as Mimi, Quria, and Misora, predictable behavior matters more than saving a few keystrokes. I would prioritize:
1. Strict long-option parsing; no implicit abbreviations.
2. One JSON stdout document, with every human diagnostic on stderr.
3. A stable error object and documented 0/1/2/130 exit semantics across commands.
4. Explicit config selection/no-config behavior and effective-config provenance.
5. A capability/dependency check that distinguishes network commands from local-only commands and reports UnityPy absence before extraction begins.
6. Integration tests that run each command through its actual entrypoint in a temporary working directory, with a deliberately conflicting CWD config and separate stdout/stderr capture.

## 5. Recommended remediation order

| Priority | Work |
|---|---|
| P1 | Fix missing-requests command detection by parsing once; add regression tests for modifier-only flags and abbreviated flags. |
| P1 | Make interactive stdout/stderr safe on CP932 Windows consoles, including TTYs. |
| P1 | Return 130 for atlas cancellation and test all command cancellation paths. |
| P2 | Add an explicit hermetic/config-selection mode for automation; make CWD config inheritance opt-in. |
| P2 | Disable argparse abbreviations globally. |
| P2 | Standardize the JSON envelope/error object and reuse serializers in missing-dependency paths. |
| P3 | Split the CLI module and consolidate launch bootstrap logic without removing compatibility entrypoints. |
| P3 | Add a built-Windows-EXE smoke test for standalone \`--cli\`, CP932 output, and non-ASCII paths. |

## 6. Final assessment

S07 is not fundamentally broken: the list/sync/update JSON design has real care behind it, import isolation is intentional, the Unit CG preset is consistent, and the standalone frozen \`--cli\` route is statically sound. However, the launcher’s pre-parser dependency scanner, Windows console encoding, atlas exit semantics, and implicit CWD settings source are genuine edge cases for anyone treating the CLI as an automation interface.

For Mimi/Quria/Misora, I would not expand the current flat flag surface until the command/JSON/config contracts above are stabilized. The most valuable next step is a small, executable contract suite that invokes the actual entrypoint in subprocesses and asserts stdout, stderr, schema, exit code, config provenance, and import isolation for every JSON-capable command.

---

*Evidence-tag key:* **[SANDBOX-PROVEN]** reproduced in the local sandbox harness; **[STATIC-VERIFIED]** established from the pinned source or repository metadata; **[UNVERIFIED-RUNTIME]** requires a full project runtime, Windows executable, UnityPy, or environment not available in this audit.
