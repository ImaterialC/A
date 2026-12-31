# PriconneBossDescFixup v1.0.0 Rev 3.1

[HANDOFF: READY FOR TESTING & CHORES]

- **Changes** on local `priconne/sandbox` from `9bc34f3` follow the [Rev 3.1 plan](../Plans/2026-12-24_PriconneBossDescFixup_Rev3_1_LiveObserve_Fix_Plan.md). Bridge.Handle normalizes only incoming zero before filtering labels, including in Observe. Ownership.CanOverride admits 0 and 1 only for active exact matches. Only matches satisfy the watchdog. Unresolved output skips override with a trace. Layout.Tick bounds pre-ready tracking at ten frames. ProofTests adds one theory and the Rev 3 plan includes the amendment.
- **Local binary evidence** matches both pinned SHA-256 values. XUAT 5.6.1.0 leaves Behaviour at zero and advances only on 1 at IL_0041–0047. ResetBehaviour sets 1 and clears the override. An earlier callback that leaves zero can still prevent delivery to us. BepInEx renders the PriconneTLFixup version as 1.7.0. All four static void patch signatures and the owner match Plugin.cs, which remains unchanged.
- **Test focus** starts with live Step 2 using only the rebuilt plugin DLL, TakeOverVerified and tracing. Require four successful selective removals and four successful installations before testing modern and legacy bosses, full scroll, Alt+T reflow, Alt+R on reopen and unrelated Dakari hooks. On PATCH_FAILED exit, remove the new DLL and restart.
- **Remaining chores** include the xUnit run and client checks for downstream listeners, mismatch-only callbacks, inactive panels, strict partial misses and conflict refusal. No deployment or push requested.
