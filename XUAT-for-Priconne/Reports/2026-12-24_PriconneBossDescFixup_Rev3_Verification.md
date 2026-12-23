# PriconneBossDescFixup Rev 3 verification

## Result

Source published to [priconne/sandbox at 9bc34f3](https://github.com/ImaterialC/XUAT-for-Priconne/commit/9bc34f339a8111babf8703d12d83ee6415f754d3). Base was `471ed45ba9b87a0787e7923085ced18ceb293b46`. Release build and all 12 tests passed. The game client was not run. PriconneRe-TL reference files remained read-only.

## Verification

`dotnet build PriconneBossDescFixup.sln -c Release --nologo` ran before inspection and again after adding tests. Both runs reported **0 Warning(s), 0 Error(s)**.

`dotnet test PriconneBossDescFixup.sln -c Release --no-build --nologo` reported **Passed 12, Failed 0, Skipped 0, Total 12**.

The net6.0 xUnit project links Description.cs, LayoutState.cs and Ownership.cs directly. Coverage includes whole-block and strict plate resolution, partial and total misses, single plates, invalid input, LF and whitespace retention, duplicate reuse, layout timing and coordinates, and identity and hook predicates.

## Static inspection

- Plugin reads BepInEx metadata Version via reflection and compares its string to `1.7.0`. The reference DLL assembly version is `1.7.0.0` and its BepInPlugin attribute specifies `1.7.0`. GUID is `PriconneTLFixup`. Reference SHA-256 matches `81935febcf3682ac580504cbf95a96319a1420723c684f626115c1b3b53ff1c6`.
- Takeover checks the legacy owner and exact static patch method on each of four targets before any unpatch. Standalone requires no legacy plugin and no target patches. Observe skips removal.
- FrameDriver is added via BepInEx BasePlugin.AddComponent. The bundled BepInEx XML documents automatic IL2CPP registration and the global manager component path. Layout.Tick runs from Update, with panel state removed on destruction or inactivity.
- Bridge binds Current and TextCache during installation, then reads the active cache during callbacks. Installation runs on the first driver Update, after plugin Load. The sandbox initializes Current in XUAT initialization and constructs TextCache during that initialization. A delayed or failed XUAT initialization at that frame would produce CONFLICT.
- Cecil inspection of shipped XUAT 5.6.1.0 (SHA-256 `f64f0d2d1708faa2426201d1c7e894f484922ea0ede61d10a88441fb06d7dcb6`) and sandbox source confirms the six-argument UntranslatedText constructor and five-argument TryGetTranslation with an out string. Lookup disables regex and token flags.
- Mode defaults to Disabled. Observe records panel and callback information without changing the list, label, scroll state or callback behavior and returns before cache lookup.

## Release output

Exact files in `src/PriconneBossDescFixup/bin/Release/net6.0/` after build

| File | Bytes |
| --- | ---: |
| PriconneBossDescFixup.deps.json | 455 |
| PriconneBossDescFixup.dll | 32768 |
| PriconneBossDescFixup.pdb | 17664 |

Only one plugin DLL was produced. No host, BepInEx, Unity or companion Core DLL was present.

## Remaining client checks

Observe a boss to confirm label identity and callback ordering. In active modes verify takeover and conflict behavior in the client, Alt+T in both directions, height changes, scrolling, repeated panels, reload and translation parity for templates and whitespace. Corpus coverage and removal of regex files remain separate work.
