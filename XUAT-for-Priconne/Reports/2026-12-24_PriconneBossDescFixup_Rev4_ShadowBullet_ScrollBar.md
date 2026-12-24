# PriconneBossDescFixup Rev 4 Shadow marker and scrollbar

[HANDOFF: READY FOR TESTING & CHORES]

**Changes** — Local `priconne/sandbox` working tree at [1635427](https://github.com/ImaterialC/XUAT-for-Priconne/commit/163542757407c6fd13424123bd0817fe006b9125), retaining the [live-verified NONE fix](2026-12-24_PriconneBossDescFixup_Rev4_TakeOver_Baseline.md). Source remains uncommitted.

- `Plugin.cs` binds `[General] ShadowBulletSymbol` in `PriconneBossDescFixup.cfg` on startup. Default and blank fallback are `►`. Restart after changing. `Layout.cs` uses it only for XUAT-ignored `ShadowBullet` clones. MasterDB keys and synthetic `・` stripping are unchanged.
- The prefab wires `verticalScrollBar` to `curUIScrollBar` with `OnlyIfNeeded`. Its blue foreground and track are siblings of the viewport under the separate bar object. `curUIScrollBarWidget` is inside the viewport. The prior code resized TEXT and refreshed bounds without restoring bar visibility after single-row initialization. The log shows Yui growing from 302 to 440 px against a 304 px viewport. It does not identify which native flag hid the bar.
- `ScrollBar.cs`, `Layout.Refresh` and `Bindings.Retire` use native vertical overflow with measured TEXT plus preceding plate sizes as a fallback. During overflow they restore the native link if absent, select `Always`, and show the bar and its sprites. Fit or retirement restores prior state. NGUI retains thumb sizing, position, input and deferred clamping. No changes to Dakari or drag colliders.

**Build** — Ran `dotnet build src/PriconneBossDescFixup/PriconneBossDescFixup.csproj -c Release --nologo` once. 0 warnings, 0 errors. One DLL, 91,648 bytes, SHA-256 `1F6695639F848EF1CB2067DF48A790F36770E5CA1EE68D89C0751256DA464378`.

**Test Focus** — With Dakari 1.7.0 and tracing, compare bar wiring, activation, alpha and thumb size before sizing and after refresh. Check Yui's marker variants and exact keys, Dark Gargoyle's three preceding plates, Sagittarius thumb tracking, drag during translation shrink, short content and reopen.

**Remaining Chores** — Live visibility and marker glyph support are unverified. No deployment, client run, tests, lint or source-doc edits.
