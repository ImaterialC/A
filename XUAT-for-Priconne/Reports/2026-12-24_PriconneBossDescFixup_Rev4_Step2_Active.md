# PriconneBossDescFixup Rev 4 Step 2 · Active handoff

**Build failed. The reported access error was corrected in source after the single permitted build. The corrected tree and Active behavior are UNVERIFIED. Do not deploy an existing DLL from the output directory.**

[Approved Rev 4 plan](https://github.com/ImaterialC/A/blob/18251af09f8993d43bad0d6f9284a0f37b6b935b/XUAT-for-Priconne/Plans/2026-12-24_PriconneBossDescFixup_Rev4_MasterDB_Redesign_Plan.md) · [Gate 1 evidence](https://github.com/ImaterialC/A/blob/677aca85fa7e4eff7c04d6e24d835a583b21826e/XUAT-for-Priconne/Reports/2026-12-24_PriconneBossDescFixup_Rev4_Step1_Live_Evidence.md)

## Changes

Source remains local and uncommitted on `ImaterialC/XUAT-for-Priconne` branch `priconne/sandbox`, base `9bc34f339a8111babf8703d12d83ee6415f754d3`. All coding changes are in `src/PriconneBossDescFixup/`. Existing Step 1 `Observe.cs` remains required. Prior test and source-plan edits were left alone.

- `Plugin.cs` and `Ownership.cs` restore Disabled by default, passive Observe, Standalone without Dakari and TakeOverVerified with identity and exact patch checks before four selective removals. Removed `Bridge.cs`, `Description.cs` and callback-only ownership logic. The project references are unchanged. Game, collider and public XUAT marker APIs are resolved at runtime.
- `UpstreamCapture.cs` scopes capture to the observed dialog and trial paths. It keeps the raw comment, joins direct wrapper inputs per boss append with LF, checks appended Lines and DispOrder against native emission, and removes one proven synthetic prefix per indented Shadow wrapper call. Incomplete and ambiguous captures remain native.
- `Bindings.cs` checks the big-dialog hierarchy, controller, list identity and rows before one-shot substitution. It ties the physical plate to the callback index, validates terminal TEXT, tracks resets and retires old generations. After a failure it attempts one guarded native Initialize with the original arguments on a later update. A failed rebuild is logged. Recovery has not been demonstrated live.
- `Layout.cs` and `LayoutState.cs` preserve the observed baseline, stage inactive siblings at their final paths, isolate ignored Shadow markers, measure variable-height rows, disable wrap culling while bound and update changed extents without adding colliders. Chosen values are a 24-unit hanging indent, section gaps of 1, 0.75 and 0.25 lines, and half a line of bottom padding.

## Release check

Ran once from the XUAT root.

```powershell
dotnet build src/PriconneBossDescFixup/PriconneBossDescFixup.csproj -c Release
```

**0 warnings, 1 error.** `Plugin.cs(147,25)` reported CS0122 because `FrameDriver.Update` could not access private `Plugin.Tick()`. Changed `Bindings.cs` to `internal void Tick()`. No retry under the one-build limit. No verified Step 2 artifact or hash.

## Test focus and remaining chores

1. Rebuild the corrected tree first. Verify exactly one deployable `bin/Release/net6.0/PriconneBossDescFixup.dll` and record its hash before client work. Update linked tests for the retired resolver and bridge in the verification assignment.
2. Check both Active modes, exact takeover and mismatch handling. Gate 1 ran without Dakari. Exercise native fallback and a forced post-substitution failure, including cleanup and a complete native rebuild.
3. Compare Sagittarius, Dark Gargoyle and Yui Shadow with decoded Mimi keys. Check ties, omissions, mixed cache coverage, first activation, ignored markers, the unchanged resizer path, late MTL and in-place Alt+T and Alt+R. Confirm guest and unobserved event paths stay native.
4. Check baseline and serialized text ID guards, drag coverage, last-line padding, tagged and untagged placement, variable-size callbacks, growth and shrink mid-scroll, repeated binds, release and reuse. Log any fallback or missing coverage.

No tests, lint, source documentation edits, deployment or client run. Durable source documentation and live evidence remain pending.
