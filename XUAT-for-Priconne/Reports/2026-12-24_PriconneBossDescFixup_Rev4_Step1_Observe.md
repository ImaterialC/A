# PriconneBossDescFixup Rev 4 · Step 1 Observe handoff

**Release build passed. Live behavior and Step 2 remain UNVERIFIED.**

[Approved plan](https://github.com/ImaterialC/A/blob/18251af09f8993d43bad0d6f9284a0f37b6b935b/XUAT-for-Priconne/Plans/2026-12-24_PriconneBossDescFixup_Rev4_MasterDB_Redesign_Plan.md) · `ImaterialC/XUAT-for-Priconne` · `priconne/sandbox` · base `9bc34f339a8111babf8703d12d83ee6415f754d3` plus local changes. The source remains uncommitted. The build includes the existing Bridge, Layout and Ownership edits. The prior Rev 3 plan and ProofTests changes remain untouched.

## Changes

- `src/PriconneBossDescFixup/Plugin.cs` gates startup in `Load`. Disabled remains the default. Collection requires both `Mode = Observe` and `TraceMonsterDetails = true` under General. The old installer, callback registration, list replacement and layout tick are unreachable.
- `src/PriconneBossDescFixup/Observe.cs` adds `Observer.Install`, scoped entry/exit probes and event-driven geometry and scroll snapshots. It logs text fingerprints, skill order, controller rows, callback timing, plate reuse and drag targets. Repeated identical samples are throttled. Previews stop at 180 UTF-16 units and collections at 128 entries. Missing bindings or values must be treated as evidence gaps.

## Build and output

Ran once from the repository root on the current working tree.

```powershell
dotnet build src/PriconneBossDescFixup/PriconneBossDescFixup.csproj -c Release
```

**0 warnings, 0 errors.** Recursive output inspection found exactly one DLL at `src/PriconneBossDescFixup/bin/Release/net6.0/PriconneBossDescFixup.dll` (55,808 bytes). Only the PDB and deps.json accompanied it. No Core DLL. Project references remain unchanged, with no compile-time Assembly-CSharp or physics module reference.

SHA-256 `0AA03BD349F873A0AE75361987F28AE9DD6AF6692E620BBFF4C86486DC57E137`

## Test focus and remaining chores

No deployment, client run, tests, lint, source documentation or Active work performed. In a separate live pass, check probe attachment and ordering against Dakari, ref display order, native and synthetic markers, wrapping and row boundaries across boss, Shadow, guest and event panels. Compare initial binds with late scroll callbacks, pooled reuse and close/reopen. Check actual drag coverage against the recorded collider and viewport geometry. Passive snapshots alone cannot establish stacked-label behavior. Review the evidence before defining Step 2. Tests, lint and source documentation remain pending.
