# PriconneBossDescFixup Rev 4 TakeOverVerified baseline fix

[HANDOFF: READY FOR TESTING & CHORES]

**Changes** — Local working tree on `priconne/sandbox` at [1635427](https://github.com/ImaterialC/XUAT-for-Priconne/commit/163542757407c6fd13424123bd0817fe006b9125). The installed `bdl_partsmonsterdetailtextplate.unity3d` prefab serializes `TextPlate/DetailLabel` with `strTextId="NONE"`, empty `mText`, no children and the [observed geometry](2026-12-24_PriconneBossDescFixup_Rev4_Step1_Live_Evidence.md). The old nonempty-string guard rejects that prefab. Interop defines `Elements.eTextId.NONE = 1672466659`, which also fails the old zero-only check. The original log did not record live IDs. The prefab does not serialize `curTextId`, and the interop methods forward `CustomUILabel.Awake` and inherited `UILabel.OnEnable` to native code. Their exact live writes remain unverified.

Dakari 1.7.0's `UIFontPatch` sets the font reference. `UnclampPatch` returns for `DetailLabel` before changing pivot or overflow. The big-dialog resizer requests size 20. No change to Dakari, takeover, capture or resizers.

- `Layout.cs` resolves `NONE` from the runtime enum. `Physical`, staging and activation accept only null/empty or exact `NONE` strings paired with zero or enum `NONE`. Geometry, anchor, component and viewport guards remain. `Validate`, `Clone` and `Measure` report specific mismatches.
- `Bindings.cs` rechecks IDs on rebind and after native `SetText`, and reports callback and plate mismatches. `TraceMonsterDetails` records both IDs through activation without rewriting translated text.

**Build** — Ran `dotnet build src/PriconneBossDescFixup/PriconneBossDescFixup.csproj -c Release --nologo` once. 0 warnings, 0 errors. One DLL in `bin/Release/net6.0`, 86,528 bytes, SHA-256 `811490F1D83BC115A71F323DC67EE3F9005438BF6358C0506C9637756B00161C`.

**Test Focus** — With untouched Dakari 1.7.0 and tracing, confirm Yui's Shadow (600201, four bodies plus separate bullets) and Sagittarius (301803, six bodies) reach TEXT sizing without fallback. Check IDs before and after activation, first visible text, scrolling, repeat binds, Alt+T/R and intact Weakness / Current HP. Verify real IDs and changed geometry still restore native rows.

**Remaining Chores** — No deployment, client run, tests, lint or source documentation changes. Live rendering and lifecycle behavior remain unverified. Source edits are uncommitted.
