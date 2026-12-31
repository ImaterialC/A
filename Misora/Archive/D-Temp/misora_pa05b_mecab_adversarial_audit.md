# Independent Adversarial Audit — Misora-Editor PA-05b and MeCab

**Repository:** `ImaterialC/Misora-Editor`  
**Pinned baseline:** `main@7572f21a7c2e6e1e599c4758aa8d975ca673b574`  
**Decision / contract:** Issue #40, comment [#issuecomment-7710610334](https://github.com/ImaterialC/Misora-Editor/issues/40#issuecomment-7710610334)  
**Audit mode:** Read-only. No repository files, Git state, branches, or PR status were changed.

## 1. Executive verdict

| Decision under review | Verdict | Reason |
|---|---|---|
| Keep PA-05b limited to offline MTL plugins and split MeCab out | **ACCEPT** | MeCab is an existing render-only Raw Text transform, not an MTL provider. It has a different data/UI contract and is not included in the PA-05b GO. |
| Previous PA-05b planning prompt and file list | **REVISE BEFORE SMART-AGENT PLANNING** | The listed production files are directionally correct, but the plan needs verified test, docs, dependency, config-migration, process-lifecycle and exact-function anchors. It should front-load ATLAS feasibility scouting. |
| Previous MeCab stub assessment | **MOSTLY CORRECT, INCOMPLETE** | The 9-line `_mecab_transform()` is indeed a minimal `MeCab.Tagger("-Owakati")` fallback. The previous response missed existing UI integration, a whitespace-loss hazard, NGUI/ruby interactions, and the formal Q-18 stop gate. |
| M1 / M2 / M3 choices | **NARROW TO A SMALL M1; DEFER M2; REJECT M3 FOR NOW** | M1 can use the existing transform hook. M2 is additional UI scope. M3 conflicts with the formal Q-18 deferral. |

**Bottom line:** the scope split was the right governance decision. However, PA-05b should not be handed to a coding agent until several design traps are resolved. The most important are (1) `localhost` compatibility, (2) persistence of new MTL config fields, (3) ownership of the persistent ATLAS process, (4) actual availability/API of `AtleCont.dll`, and (5) distinguishing S8 from the narrower existing AUDIT-002 LLM rule.

The exact Gemini planning prompt was not supplied verbatim. Prompt comments below therefore audit the described file list and delegation intent, plus the authoritative Issue #40 contract; they cannot grade every sentence or identify literal duplicated wording in the unseen prompt.

## 2. What the pinned source actually contains

### 2.1 MeCab: the stub claim is factually right

At the pinned SHA, `core/raw_text_snapshot.py::_mecab_transform()`:

- imports the module named `MeCab` dynamically;
- creates a new `MeCab.Tagger("-Owakati")` on every call;
- parses the complete input string in one call;
- returns `parsed.strip()`;
- catches every exception and silently returns the original text.

There is no Tagger cache, no dictionary/package status, no NGUI token shielding, no explicit newline/segment preservation, and no reading/furigana extraction. `context` is not used. The function is a render-only hook and `transform_raw_text()` also falls back silently when a transform is missing or fails.

Evidence: [`core/raw_text_snapshot.py` lines 47–61 and 99–122](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/raw_text_snapshot.py#L47-L122).

### 2.2 The previous response overlooked that MeCab is already integrated

MeCab is not a new UI surface waiting to be designed:

- `BottomDockMixin` already owns `var_raw_text_transform`, the compact `MeCab` toggle button, its tooltip, active styling and refresh path.
- The same control is aliased into `DualViewController`; Dual View does not create a duplicate selector.
- Both `BottomDockMixin._refresh_raw_text_panel()` and `DualViewController._format_original()` call the same `transform_raw_text()` hook.
- The button currently toggles between `Original` and `MeCab`; it does not check whether MeCab is installed before showing the active state.

Evidence: [`bottom_dock.py` lines 299–370 and 675–742](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/mixins/bottom_dock.py#L299-L370), [`dual_view.py` lines 68–72 and 591–609](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/dual_view.py#L68-L72).

This supports the split decision: MeCab belongs to the existing Raw Text display-transform subsystem, not `core/mtl_plugins/`, the MTL engine selector, or the XUAT translation-provider pipeline.

### 2.3 A concrete MeCab data-preservation hazard was missed

`format_snapshot_clean_text()` deliberately concatenates non-empty source segments without inserting artificial newlines between inline-pause segments. It then calls `game_to_xuat()`, which converts game break markers to physical newlines and normalizes `{0}` to `{playername}`. Its docstring explicitly preserves single-space DEC-07 empty-argument sentinels.

The current MeCab adapter then applies `.strip()` to the parser output. That can remove meaningful leading/trailing whitespace and can collapse a space-only sentinel to an empty display string. The document/snapshot remains unmodified, but the Raw Text/Dual source presentation can cease matching the original source. The existing tests verify the sentinel and source/target parity in Original mode, but do not assert parity while MeCab is enabled.

Evidence: [`raw_text_snapshot.py` lines 47–61 and 99–107](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/raw_text_snapshot.py#L47-L107), [`story_ast.py` lines 111–120](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/story_ast.py#L111-L120), [`test_pa02b_headless_contract.py` source/sentinel assertions](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/tests/test_pa02b_headless_contract.py#L130-L225).

**Required MeCab regression cases:** `" "`, `"  "`, leading/trailing spaces around Japanese text, empty text, CRLF and LF, escaped game breaks, adjacent inline-pause segments, and Box 0 metadata. The transform must not use a blanket `.strip()` as a cleanup shortcut.

### 2.4 NGUI and existing ruby markup are not protected in the transform

`game_to_xuat()` only normalizes line breaks and the player placeholder. The Raw Text formatter does not call `TagMasker`. The NGUI implementation separately defines ruby (`[rub:reading]base[/rub]`), style, size, color, URL and placeholder tokens, and `TagMasker.TOKEN_REGEX` also recognizes line breaks. The MeCab transform currently passes all of this markup directly to the tokenizer.

A tokenizer can therefore add spaces inside or around markup, tokenize placeholders, or produce annotations inside already-rubified text. The actual behavior needs regression tests rather than assumptions about MeCab's unknown-word handling.

Evidence: [`core/ngui_tags.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/ngui_tags.py), [`raw_text_snapshot.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/raw_text_snapshot.py).

A safe render-only implementation should tokenize only plain-text spans and reinsert protected NGUI tokens byte-for-byte. It should preserve each physical newline and existing `[rub:...]...[/rub]` region exactly, and must not add a second reading to text that already has a ruby annotation.

### 2.5 MeCab has no declared dependency or meaningful live-path test

The pinned `requirements.txt` contains only `UnityPy>=1.20.0` and `Pillow>=10.0.0`; MeCab/fugashi and a dictionary are not installed by the base requirements. `tests/test_pa02a_headless_contract.py` checks the missing-plugin fallback (`transform_raw_text("日本語", transform="MeCab") == "日本語"`), but does not validate a real tokenizer or dictionary.

Evidence: [`requirements.txt`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/requirements.txt), [`test_pa02a_headless_contract.py` lines 222–237](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/tests/test_pa02a_headless_contract.py#L222-L237).

## 3. MeCab strategy: package and UX critique

### 3.1 Do not install both `fugashi` and a second MeCab wrapper by default

The existing code imports the module named `MeCab`, which is the API used by wrappers such as `mecab-python3`. `fugashi` is a separate wrapper with a different import API (`from fugashi import Tagger`). Installing `fugashi` alone will not make the current `importlib.import_module("MeCab")` path work. The implementation must deliberately select one wrapper and adapt the code accordingly; it should not blindly add both wrappers to requirements.

The current PyPI `fugashi` page lists a CPython 3.12 Windows x86-64 wheel (for example, `fugashi 1.5.2`), so the application's 64-bit Python 3.12 environment is a plausible target. Fugashi's project documentation lists Windows 32-bit among platforms without wheels. This does not block the main 64-bit app; it does mean fugashi should not be assumed to work inside the separate 32-bit ATLAS helper.

Sources: [fugashi on PyPI](https://pypi.org/project/fugashi/), [fugashi README](https://github.com/polm/fugashi/blob/main/README.md).

### 3.2 `unidic-lite` is convenient but not free in size or quality

Fugashi requires a dictionary. `unidic-lite` is a pip-installable UniDic 2.1.2-derived dictionary from 2013 and its PyPI documentation reports roughly **250 MB installed**. The full `unidic` package is substantially larger (the fugashi documentation reports roughly 770 MB on disk). That is too large and too old to add silently to the application's mandatory requirements for a feature that currently has a safe fallback.

This matters for a game-localization editor: character names, fictional names, coined terms and modern vocabulary may be unknown or misread by a general 2013 dictionary. If readings are shown, they must be presented as machine-estimated, not authoritative. A user dictionary or curated overrides may eventually be needed.

Sources: [unidic-lite on PyPI](https://pypi.org/project/unidic-lite/), [fugashi dictionary guidance](https://pypi.org/project/fugashi/).

**Recommendation:** keep the base requirements unchanged. If fugashi is selected, provide an explicit optional install path (for example, a dedicated optional requirements file or documented extra for `fugashi[unidic-lite]`), a startup capability check, and a truthful unavailable state. Do not download dictionaries at runtime. If offline deployment is a requirement, document how the optional wheel and dictionary are installed without network access.

### 3.3 `-Owakati` is not furigana

`Tagger("-Owakati")` produces word segmentation with spaces. It does not provide readings. Inline `漢字(かんじ)` requires morphological token features and a dictionary reading field; it is a different rendering mode with additional unknown-word and reading-selection behavior.

The proposal's wording “inline furigana or wakati” leaves the product behavior undecided. Also note that the shared transform is invoked synchronously from the Raw Text/Dual View refresh paths on the Tk UI thread. A cached Tagger removes repeated initialization, but it does not prove large-text parsing is cheap; profile long dialogues and All Script visible-card refreshes before adding asynchronous rendering. If async rendering is ever needed, it requires generation tokens and queue-only UI delivery so stale text cannot overwrite a newer box. Choose one acceptance target:

- **Smallest safe M1:** improve the existing word-segmentation transform only, using a cached tagger and protected text spans.
- **Reading annotation follow-up:** explicitly add parenthetical readings from dictionary features, skip unknown/unreliable readings and already-ruby-tagged text, and label them as estimates.

`漢字(かんじ)` is parenthetical text, not actual above-base ruby. It increases line length and visual noise. That is especially relevant because the Dual View source text uses a non-wrapping layout for dialogue with horizontal scrolling, while Raw Text uses word wrapping. The same transform is shared by both views.

### 3.4 M1/M2/M3 verdict

- **M1 — ACCEPT IN NARROWED FORM:** use the existing hook and button. Add a lazily initialized/cached tokenizer, bounded output cache if profiling supports it, protected NGUI/newline handling, whitespace preservation, and a truthful unavailable/error state. Do not change snapshot or StoryDocument data.
- **M2 — DEFER:** click-to-inspect tokens is a new interaction feature, not required to repair or improve the existing transform. It adds token selection, disabled-Text widget interaction, tooltip/panel state and Dual View synchronization. No evidence shows it is needed for the current goal.
- **M3 — REJECT FOR THIS SLICE:** `Q-18` Ruby Preview formally hit STOP Gate B and was deferred to post-v1.5.0; the changelog explicitly records that proper above-base ruby requires a custom Canvas text-layout engine and that Q-18 is a prerequisite to BIG-02 MeCab. Reintroducing a Canvas floating-ruby implementation now contradicts that decision. A parenthetical reading mode is not a way to silently reopen Q-18.

Evidence: [`CHANGELOG.md` lines 780–785](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/CHANGELOG.md#L780-L785).

**Best simpler alternative:** a separately authorized, render-only MeCab maintenance slice that fixes the existing adapter and tests it in the existing Raw Text/Dual View surfaces. No new Canvas, token inspector, MTL engine, or XUAT integration.

## 4. PA-05b contract and implementation traps

### 4.1 P1 — `localhost` rejection conflicts with config backward compatibility

The current default `MTLConfig.local_mtl_url` is `http://127.0.0.1:14366`, but `local_mtl_url` is persisted and loaded as an arbitrary string. `MTLSettingsDialog` exposes a free-form Server URL entry. `_translate_local()` passes the configured URL directly to `urllib.request.urlopen()` and currently supports both the Sugoi payload shape and a LibreTranslate-style payload shape.

DEC-25 S8 requires offline HTTP adapters to reject DNS hostnames, **including `localhost`**. Therefore, any existing user who saved `http://localhost:14366` (or `http://localhost:5000/translate`) will lose service after the refactor unless the migration behavior is specified. Preserving the engine name and default URL is not the same as preserving saved endpoint behavior.

Evidence: [`MTLConfig` and serialization, `mtl_engine.py` lines 104–168](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/mtl_engine.py#L104-L168), [`_translate_local()` lines 294–337](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/mtl_engine.py#L294-L337), [`MTLSettingsDialog` local URL field](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/dialogs/mtl.py#L180-L230).

**Required decision before coding:** define an explicit one-time migration for exact legacy loopback hostnames (for example, string-level rewrite of `localhost` to `127.0.0.1`, preserving port/path/query and performing no DNS lookup), or show a clear migration error and require the user to edit the URL. Do not claim backward compatibility while silently rejecting saved values. Test old Sugoi and LibreTranslate configurations.

### 4.2 P1 — AUDIT-002 is not the S8 offline HTTP validator

The existing `_validate_llm_endpoint_url()` is specifically an LLM credential-transport rule. It rejects plaintext HTTP to non-loopback hosts only when a non-empty API key is present. It explicitly allows `localhost`, `*.localhost`, loopback IPs, and keyless HTTP to non-loopback hosts. The `BUGFIX-W3B` tests assert those semantics.

By contrast, DEC-25 S8 is stricter for offline adapters: loopback IP literals only, no DNS names, no proxy routing and no redirects. The current `_translate_local()` does not call `_validate_llm_endpoint_url()` and uses the default urllib opener, so it does not currently enforce S8.

Evidence: [`_validate_llm_endpoint_url()` lines 61–95](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/mtl_engine.py#L61-L95), [`test_bugfix_w3b_audit_hardening.py` lines 72–128](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/tests/test_bugfix_w3b_audit_hardening.py#L72-L128).

**Recommendation:** implement a separate, stricter offline-loopback URL policy and opener for Sugoi/Custom Offline HTTP. Keep AUDIT-002's LLM behavior and tests unchanged. `ProxyHandler({})` and a redirect handler that refuses redirects are implementation details serving S8; test them at the request boundary, including environment proxy variables and a redirect from loopback to a non-loopback URL.

### 4.3 P1 — adding MTL config fields can silently erase them on Save

`MTLConfig.to_dict()` and `from_dict()` enumerate known fields. More importantly, `MTLSettingsDialog._get_draft_config()` constructs a fresh `MTLConfig(...)` from the current dialog variables. If PA-05b adds fields such as provider opt-ins, ATLAS helper path, Custom Offline URL, token or provider-specific settings but does not preserve them in this constructor, saving an unrelated MTL setting will reset those new values to defaults. If the fields are omitted from `to_dict()` / `from_dict()`, they will not round-trip through `misora_config.json` at all.

Evidence: [`MTLConfig` serialization lines 104–168](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/mtl_engine.py#L104-L168), [`_get_draft_config()` and `_on_save()` lines 313–408](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/dialogs/mtl.py#L313-L408).

**Required tests:** round-trip every new field through `to_dict(secure=True)` / `from_dict()`, save an unrelated setting and assert provider fields remain unchanged, test missing legacy keys, and test secret-preservation when the user does not edit the token field. New secret fields must be included in the secure serialization path and never appear in logs/errors.

### 4.4 P1 — persistent ATLAS worker ownership is underspecified

`translate_async()` currently creates a new `MTLEngine(config)` inside each daemon worker thread. F8 uses this path; the MTL settings dialog also creates a separate worker for `[ Test Connection ]`. A persistent ATLAS worker cannot be made persistent merely by storing a supervisor on each short-lived `MTLEngine` instance. A module-global singleton is also risky because of multiple app instances, test isolation and shutdown ownership.

`MisoraApp._teardown_app_resources()` currently cancels MTL batch work and sweeps Tk `after` jobs, but there is no ATLAS supervisor to close. The PA-05b plan must specify a single app-owned runtime/supervisor (or another explicitly justified owner), how it is passed into translation dispatch, how requests are serialized/correlated, and exactly when it is shut down before Tk teardown.

Evidence: [`translate_async()` lines 434–469](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/mtl_engine.py#L434-L469), [`MisoraApp._teardown_app_resources()` lines 1104–1205](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/misora.py#L1104-L1205), [`on_translate_current_box()` / `_poll_mtl_queue()`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/misora.py#L12608-L12765).

The plan also needs to distinguish “stale result rejected by UI sequence guards” from “worker actually cancelled.” F8 currently uses request sequencing and queue delivery; the ordinary F8 dispatch does not pass a cancellation event to `translate_async()`. A stale ATLAS response can be ignored while its child process continues running unless the process supervisor receives an explicit cancellation/timeout/close signal. `MTLSettingsDialog._on_test_connection()` also starts a daemon thread; `_cleanup_and_close()` cancels its Tk polling job but does not signal that worker to stop. The shared ATLAS runtime therefore needs a cancellation-aware test-connection path too. The MTL Drawer can refresh multiple enabled engine cards, so concurrent requests to one persistent ATLAS worker must either be serialized with bounded queuing or explicitly supported by the bridge protocol.

### 4.5 P1 — ATLAS feasibility is not established by the repository

At the pinned baseline, repository search for `AtleCont` finds documentation references, not an ATLAS helper implementation, DLL, API binding or runnable bridge source. The issue contract explicitly prohibits committing the proprietary DLL or licensed binary and describes `bridge/atlas32_helper.exe` as user-configured.

That leaves an unresolved delivery question: who supplies/builds the x86 helper, what source/API calls it uses, how it locates and initializes the licensed `AtleCont.dll`, what additional runtime/registration files are required, and what license permits the bridge source to be distributed? A protocol specification alone does not make the adapter operational.

There is also real Windows implementation complexity in S3. The required “create suspended → assign Job Object → resume” sequence is not a normal `subprocess.Popen()` recipe: the implementation needs access to the primary thread handle and must prove assignment occurs before the helper executes. It likely requires a carefully scoped Win32 `CreateProcess` path or an equivalent supported mechanism. Job assignment can also fail in nested-job environments; S10 acknowledges CI runner limitations, but local Windows 11 behavior still has to be verified.

The 300-second idle shutdown is a performance/lifecycle policy, not an inherent security requirement. It can be justified if ATLAS initialization is expensive, but the plan contains no measured startup/reinitialization latency. Persistent process state also adds races between idle shutdown, queued requests, cancellation, process crash and app exit.

**Required pre-coding spike:** obtain a user-provided, licensed ATLAS V14 installation and its supported API documentation; verify the DLL's x86 PE machine type, exports/COM interface and dependent runtime; establish whether a minimal x86 helper can be built and launched on the target Windows 11 environment; then benchmark cold-start and repeated translation. If this evidence is unavailable, report ATLAS as blocked rather than shipping a fake “working” adapter or silently substituting another translator.

### 4.6 P1 — “Enabled MTL Engines” is not S1 trusted-provider opt-in

The existing `OptionsSettingsModal` engine checkboxes call `_on_mtl_drawer_engine_toggled()`, which updates `_mtl_drawer_enabled_engines`, rebuilds cards and saves preferences. The MTL drawer source describes these as the enabled engine cards. They control which cards are shown; they are not a trust/authorization boundary for executing a local process or contacting a local service.

S1 requires a separate explicit per-provider trust/enable state for Sugoi, ATLAS and Custom Offline HTTP. Do not reuse a UI-visibility checkbox as security consent. The trust state must be persisted, default safely disabled where required, and checked again at dispatch time—not merely hidden in the UI.

Evidence: [`options_modal.py` MTL page lines 916–987](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/dialogs/options_modal.py#L916-L987), [`mtl_drawer.py` engine toggle implementation lines 389–404](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/mixins/mtl_drawer.py#L389-L404).

### 4.7 P1 — Options layout needs a deliberate design, not more packed controls

`OptionsSettingsModal` starts at 900×650 and has a minimum size of 760×520. The MTL category is a normal packed frame: XUAT source controls, a two-column tool grid, enabled-engine checkboxes and the safety-backup checkbox. It has no scrollable canvas/container. Adding several provider sections with enable flags, paths, browse/test buttons, statuses and security disclosures directly into that page risks clipping at the minimum size.

The existing `MTLSettingsDialog` is also a compact fixed-size dialog (640×600, minimum 580×520) with no scrolling container; simply moving all provider controls there does not automatically solve the problem. The live Tk tests verify the five categories and grid layout, but do not exercise the MTL page at the modal's minimum size under 125% DPI.

Evidence: [`options_modal.py` lines 32–80 and 916–987](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/dialogs/options_modal.py#L32-L80), [`MTLSettingsDialog` geometry and controls](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/dialogs/mtl.py#L131-L300), [`test_pa02b_live_tk.py` Options tests](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/tests/test_pa02b_live_tk.py#L475-L560).

**Recommendation:** keep the five canonical categories. Put a compact provider summary/entry point in `Options → MTL & XUAT Settings`, and use a deliberately scrollable provider-settings surface or a dedicated subdialog for the detailed fields. Add a live Tk layout test at the actual minimum geometry and 125% DPI before accepting the UI.

### 4.8 P2 — DPAPI “fail-closed” needs a platform qualifier

`core/security.py::protect_secret()` fails closed on Windows when DPAPI encryption fails, but on non-Windows it returns the plaintext secret. The PA-05b S7 wording (“DPAPI … fail-closed”) is accurate for Windows DPAPI failure, not as a cross-platform guarantee. The project runs Ubuntu and Windows CI.

Evidence: [`core/security.py` lines 33–78 and 80–141](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/security.py#L33-L141).

Either document that secret persistence is Windows-DPAPI-only and never claim encryption on non-Windows, or refuse to persist the optional token on platforms without a secure storage mechanism. CI must use dummy credentials and assert the platform behavior honestly.

### 4.9 P2 — preserve existing Sugoi/LibreTranslate wire compatibility

The current Local/Sugoi adapter chooses a LibreTranslate payload if the URL contains `"translate"` or `":5000"`; otherwise it uses the Sugoi Toolkit payload. It parses several Sugoi response shapes. A refactor must not accidentally collapse these into one assumed schema or silently change the existing engine identifier/config key. Replace the brittle URL heuristic only with an explicit migration/config mode that preserves existing users' behavior.

Evidence: [`_translate_local()`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/mtl_engine.py#L294-L337).

## 5. Test and CI traps the planning prompt should name explicitly

1. **`tests/test_mod_04_ui_dialogs_mtl_extract.py`:** preserve standalone import behavior, zero module-scope `import misora`, object-identity re-exports and runtime-patchable legacy seams (`translate_async`, `MTLEngine`, helper functions). Do not casually move or replace the `ui.dialogs.mtl` facade.
2. **`tests/test_mod_12_ui_mixins_mtl_drawer_extract.py`:** `MtlDrawerMixin` is structurally pinned to exactly 26 callables, one `tk.StringVar`, explicit teardown parity and no `destroy()` / `after_idle()` / `after_cancel()` calls inside the mixin. Adding provider lifecycle methods or Tk variables there will fail the structural gate unless the change is explicitly authorized and the test contract is updated. Prefer a core runtime manager plus app-owned lifecycle wiring.
3. **`tests/test_pa05a_headless_contract.py`:** keep PA-05a's XUAT provenance, conflict, freshness, cancellation, external-result invalidation and F8 monotonic-sequence gates intact. In particular, tests cover no external dispatch on hit/failed/superseded discovery, stale external results across apply paths, and pre-toggle F8 results rejected after XUAT is enabled/saved. All new providers must remain behind the same `MTLEngine.translate()`/XUAT gate; no UI route may bypass it.
4. **`tests/test_bugfix_w3b_audit_hardening.py`:** preserve AUDIT-002's existing LLM semantics. Add separate S8 tests; do not mutate LLM validation to make it serve the offline adapter.
5. **`tests/test_pa02a_headless_contract.py`:** its current missing-MeCab fallback assertion will need a deliberate update if the implementation changes the import from `MeCab` to `fugashi`. Add mocked real-path tests rather than making base CI depend on a 250 MB dictionary.
6. **`tests/test_pa02b_headless_contract.py` / `test_pa02b_live_tk.py`:** preserve the five canonical Options categories, single shared MeCab/Restore controls, Raw Text snapshot parity, Dual View source behavior, and 125%/minimum-size layout contracts. Add a MeCab-on sentinel test and an Options MTL-page DPI test.
7. **CI suite count:** the pinned `.github/workflows/ci-headless.yml` Step D has **34** suite entries. A new `tests.test_pa05b_headless_contract` is the 35th suite, as the issue comment states. Keep `permissions: contents: read` and both Ubuntu/Windows jobs. Add the new suite exactly once.

Evidence: [`test_mod_04`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/tests/test_mod_04_ui_dialogs_mtl_extract.py), [`test_mod_12` lines 130–200 and 455–490](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/tests/test_mod_12_ui_mixins_mtl_drawer_extract.py#L130-L200), [`test_pa05a` gates](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/tests/test_pa05a_headless_contract.py#L671-L700), [`#L915–L1008`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/tests/test_pa05a_headless_contract.py#L915-L1008), [`#L1150–L1232`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/tests/test_pa05a_headless_contract.py#L1150-L1232), [`CI Step D`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/.github/workflows/ci-headless.yml#L115-L156).

## 6. Audit of the PA-05b Smart-Agent planning prompt

### What it got right

- It stayed within the PA-05b offline translator-plugin scope and did not fold MeCab into the provider registry.
- The listed production anchors are relevant: `core/mtl_engine.py`, `core/security.py`, `ui/xuat_cache.py`, `ui/dialogs/options_modal.py`, `ui/dialogs/mtl.py`, `ui/mixins/mtl_drawer.py`, `misora.py` and the headless CI workflow.
- Asking Smart Agent to plan before coding is preferable to immediately asking it to implement a multi-process Windows bridge.
- Splitting implementation planning from test-contract work can be useful, provided the test constraints are surfaced before architecture is finalized.

### What needs correction

The described file list is not sufficient for a reliable plan. Add these verified anchors:

- `requirements.txt` — decide optional versus mandatory dependencies and package footprint.
- `tests/test_bugfix_w3b_audit_hardening.py` — AUDIT-002 semantics that must remain unchanged.
- `tests/test_mod_04_ui_dialogs_mtl_extract.py` and `tests/test_mod_12_ui_mixins_mtl_drawer_extract.py` — extraction/legacy-seam and structural-count traps.
- `tests/test_pa05a_headless_contract.py` — XUAT gates and F8 stale-result contracts.
- `docs/project/DECISIONS.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/project/FEATURES.md` and `docs/specs/PACKAGE_A_PROPOSAL.md` — current governance, process model and PA-05b status.
- Exact `misora.py` functions, not just the 14,000-line file: app initialization, `_teardown_app_resources()`, `on_translate_current_box()`, `_poll_mtl_queue()` and `on_open_mtl_settings()`.
- Exact `ui/dialogs/mtl.py` functions: `MTLSettingsDialog._get_draft_config()`, `_on_test_connection()`, `_poll_worker_queue()` and `_on_save()`.

Keep `core/raw_text_snapshot.py`, `ui/mixins/bottom_dock.py`, `ui/dual_view.py` and `tests/test_pa02a_headless_contract.py` in the **separate MeCab scouting prompt**, not the PA-05b coding scope.

The prompt should also force explicit answers to the following before implementation:

1. What is the app-owned lifetime of the persistent ATLAS supervisor, and how is it injected into the current per-request `translate_async()` architecture?
2. What exactly migrates a legacy `localhost` Sugoi URL under S8?
3. Which fields are added to `MTLConfig`, `to_dict()`, `from_dict()`, secure serialization and `_get_draft_config()`?
4. Which state represents trusted-provider consent, distinct from the existing “show this MTL drawer card” toggle?
5. What evidence proves a usable x86 helper can call the user's licensed `AtleCont.dll`?
6. What is the MTL settings UI plan at 760×520 and 125% DPI?
7. How will plugin adapters receive already-masked text and avoid double-masking/unmasking NGUI tags?

### HOW versus WHAT/WHY

The S1–S10 requirements are binding Project Lead contract, not optional implementation suggestions. The prompt should preserve them as acceptance criteria. However, it should not confuse those guarantees with a fully proven implementation design. In particular, the suspended-start/Job Object sequence, persistent worker protocol, idle timer and helper build strategy need a feasibility/design explanation before the agent is told to implement them.

A good planning prompt asks Smart Agent to produce: (a) verified current call graph and file/function map, (b) proposed architecture satisfying S1–S10, (c) explicit blockers/assumptions, (d) config migration plan, (e) test matrix and ownership split, and (f) a bounded implementation order. It should not ask Smart Agent to rediscover every repository rule from scratch or rewrite the locked contract.

### Better delegation order

1. **Web AI / research scout — read-only:** verify fugashi/UniDic packaging, Python 3.12 Windows x64 wheel availability, dictionary footprint/licensing, and what is actually known about ATLAS V14 / `AtleCont.dll`. Do not fetch or redistribute proprietary binaries.
2. **Chores Agent — read-only test inventory:** map the 34 current CI suites, structural test assertions, XUAT gates, MTL settings persistence, and proposed 35th suite. Return exact test names/anchors and required additions; do not start coding before the plugin API and runtime ownership are agreed.
3. **Smart Agent — architecture plan:** use the verified evidence to design the core plugin manager, app-owned process supervisor, adapters, settings and teardown. Require it to identify any contract item that cannot be proven feasible.
4. **Implementation agent:** only after the plan is accepted, implement core adapters/runtime and UI integration with the new tests running alongside the existing 34 suites.
5. **Local Windows 11 QA:** mandatory real Sugoi smoke test, real licensed ATLAS test if available, Job Object grandchild termination, cancellation/timeout/app-exit tests, zero-orphan check and 125% DPI UI verification.

## 7. Recommended corrected scope and acceptance gates

### PA-05b — keep the authorized scope, but stage risk explicitly

- Implement `core/mtl_plugins/` with a clearly defined synchronous adapter contract and a single owner for long-lived resources.
- Keep XUAT completeness/conflict/provenance gating in the existing `MTLEngine.translate()` path. Define that plugins receive the already-`TagMasker`-masked text and return the text for the one existing unmask step; do not double-mask.
- Keep `Local / Sugoi` identifier and wire formats. Add a dedicated offline URL validator/opener with no proxy and no redirects. Resolve the saved-`localhost` migration before shipping.
- Add independent trust flags for each local provider. Do not equate trust with drawer-card visibility.
- Make every new config field round-trip and survive unrelated saves. Secure optional credentials with accurate platform behavior and redaction.
- Define the app-owned ATLAS supervisor lifetime, serialized request handling, request correlation, cancellation, timeout, bounded stderr draining, crash recovery and bounded shutdown. Verify the low-level Win32 suspended-start/Job assignment implementation before claiming S3.
- Treat the real ATLAS adapter as blocked until a licensed DLL/API and a buildable x86 helper path are demonstrated. Do not commit proprietary binaries.
- Keep the five Options categories. Use a scrollable detail surface or a compact entry point; test min geometry and 125% DPI.
- Add `tests.test_pa05b_headless_contract` as suite 35. Cover URL parsing, legacy migration, proxy/redirect refusal, config round-trip, trust gating, XUAT no-bypass, fake worker protocol, timeout/cancel/crash/close, Windows Job Object behavior and honest nested-job limitations.
- Update `DECISIONS.md`, narrowly amend `TECHNICAL_SPEC.md`'s no-secondary-process rule, and update `FEATURES.md` from its pinned-baseline “frozen/unauthorized” wording to the authorized PA-05b status in the same PR. Preserve PA-05a and do not implement PA-05c or arbitrary CLI execution.

### Separate MeCab slice — narrow M1 only

- Reuse the existing Raw Text transform hook and MeCab button.
- Pick one output behavior for the first slice (word spacing is the smallest). If readings are desired, specify a separate parenthetical-reading mode and its quality limitations.
- Select either `fugashi` or the `MeCab` wrapper, not both by accident. Keep it optional; do not expand base `requirements.txt` by 250 MB without explicit approval.
- Cache the Tagger lazily; use a bounded result cache if profiling supports it. Do not share one Tagger concurrently across threads unless thread safety is verified.
- Preserve NGUI tags, existing ruby, placeholders, line breaks, inline-pause concatenation and leading/trailing/space-only content. Never mutate the snapshot or StoryDocument.
- Surface unavailable dependency state honestly; do not show an apparently successful active state while silently rendering unchanged text.
- Add mocked tokenizer tests plus optional real Windows smoke coverage. Keep Q-18 Canvas ruby and M2 token inspection deferred.
- Obtain a separate Project Lead GO for this MeCab slice; the Issue #40 comment authorizes PA-05b only.

## 8. Final decision

The previous Gemini Lead made the correct high-level scope split, and the factual statement that `_mecab_transform()` is a tiny uncached `-Owakati` stub is correct. The main deficiency is not the split; it is the lack of adversarial pre-coding checks around the PA-05b contract and the incomplete account of the already-existing MeCab UI/data path.

**Do not discard the PA-05b GO. Do not start coding from the described prompt unchanged.** First resolve the legacy URL migration, config preservation, process-supervisor ownership, ATLAS feasibility and settings layout. Then let Smart Agent plan against the exact test/docs anchors. Keep MeCab separate, and if it proceeds, start with a small render-only fix—not a new token inspector or Canvas ruby system.

## 9. Primary source index

- [Issue #40 — PA-05b / DEC-25 Project Lead GO](https://github.com/ImaterialC/Misora-Editor/issues/40#issuecomment-7710610334)
- [Baseline `core/raw_text_snapshot.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/raw_text_snapshot.py)
- [Baseline `ui/mixins/bottom_dock.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/mixins/bottom_dock.py)
- [Baseline `ui/dual_view.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/dual_view.py)
- [Baseline `core/mtl_engine.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/mtl_engine.py)
- [Baseline `core/security.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/core/security.py)
- [Baseline `ui/dialogs/options_modal.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/dialogs/options_modal.py)
- [Baseline `ui/dialogs/mtl.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/dialogs/mtl.py)
- [Baseline `ui/mixins/mtl_drawer.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/ui/mixins/mtl_drawer.py)
- [Baseline `misora.py`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/misora.py)
- [Baseline `requirements.txt`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/requirements.txt)
- [Baseline headless CI workflow](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/.github/workflows/ci-headless.yml)
- [Baseline `TECHNICAL_SPEC.md`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/docs/specs/TECHNICAL_SPEC.md)
- [Baseline `FEATURES.md`](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/docs/project/FEATURES.md)
- [Baseline `CHANGELOG.md` — Q-18 STOP Gate](https://github.com/ImaterialC/Misora-Editor/blob/7572f21a7c2e6e1e599c4758aa8d975ca673b574/CHANGELOG.md#L780-L785)
- [fugashi PyPI](https://pypi.org/project/fugashi/)
- [unidic-lite PyPI](https://pypi.org/project/unidic-lite/)
- [fugashi upstream README](https://github.com/polm/fugashi/blob/main/README.md)
