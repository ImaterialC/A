# Eris e52f811 live Android 15 QA rerun

**Overall result: FAIL.** The game exited with signal 11 during a character-detail transition after reaching Home, Menu, and Characters. The original config and all ten overlay files were restored and verified by SHA-256.

The scope was already-open MuMu #0, `Eris_Test`, Android 15, ADB serial `127.0.0.1:16384`. The same MuMu ADB executable connected and confirmed `device` within each PowerShell batch. This supersedes [the split-shell preflight failure](https://github.com/ImaterialC/A/blob/8b5fcc5a4f47f29fb9b0161688f987e13c49d289/Eris/Reports/2027-01-02_Main-e52f811-Live-Android15-QA/report.md). [Approved parity plan](https://github.com/ImaterialC/A/blob/b9e17ed8527fa5c8ca9f38cd55ff50914451fa54/Eris/Plans/2027-01-02_Universal-UI-Wrap-Sizing-And-Detail-Parity-Plan.md)

| Check | Result | Evidence |
| --- | --- | --- |
| ADB and Android 15 identity | PASS | MuMu Manager confirmed #0 was running. Scoped ADB returned `device` and Android release 15. |
| Nightly APK and runtime | PASS | Cached `e52f81144ee27ed2ca055c7baa88218314bacdb7` assets matched both pinned hashes. `adb install -r` succeeded, `dumpsys package` reported versionCode 1050, and the installed runtime matched after the in-place Android installer update. [Eris](eris-install-status.png) |
| Fresh overlay and fonts | PASS | Ten allowlisted files pushed. The ZIP had no `master/` members. Both device font digests matched and the runtime loaded Nunito-Bold and Nunito-ExtraBold. Existing nonempty `const_text.json` kept its digest. |
| Cold launch and stability | FAIL | Cold-launched with `log_level: "debug"`. An initial [Server Error 201](server-error-201.png) returned to title. The game then re-entered Home and later died while loading a character-detail screen. No matching in-window `am_anr` was observed. |
| Home and footer | PASS | [Home](home-footer.png) shows readable footer and bottom-right labels without visible collisions. The transient Connecting overlay covers part of the upper-right HUD. Raw layout lines confirm Nunito-ExtraBold in `PartsFooter/` and `BottomRightAnchor/`. |
| ViewMenu | PASS | [Menu](view-menu.png) has the complete underlined header clear of the HUD, translated Data Link, and legible aligned buttons. Settings and Performance both log final size 26 in Nunito-Bold. |
| Character element tabs | PASS | [Characters](characters-tabs.png) shows all five translated elements without clipping or collisions. Water is visibly smaller than neighboring labels and fits its tab. |
| Maho and Nea bios and multi-label rows, and optional kinsoku dialog | UNREACHED | Character-detail transition ended in the process exit. |
| Sheffy, Muimi, Djeeta, and Nea Skill Details | UNREACHED | No skill dialog opened before the crash. |
| Goblin Lancer, Weakness, second monster, and Challenge Goal | UNREACHED | Navigation stopped before Stage 8. |
| Shop Normal/Bonus and PartsCommonTab | UNREACHED | Navigation stopped before Shop. |
| Config and translation rollback | PASS | Original config and all ten backups restored and verified. The in-place APK and library updates remained installed. |

## SHA-256 evidence

```text
48d98026bd38f9eec00101ef0ddbdc2cab2edc05e5e5f81a6e89c6c980663bac  /data/app/~~59LZC4zfMFtFF-TtjJ7g-w==/jp.co.cygames.princessconnectredive-uMdMbq6JBp6IsbbxXoqa3g==/lib/arm64/liberis.so
```

| File | Verified digest |
| --- | --- |
| Cached nightly APK | `7b93e569625442ef457d70f446ea63ae491b119049d82091e3587fc3a867a8d5` |
| Overlay `font_base.unity3d` | `cfe62b249f28c598da8a7e88cf4a3a0b89980fc54d4203c5aae434249d8121f9` |
| Overlay `font_nunitoextrabold.unity3d` | `80815643f0b26f0428400dfe58f5ba7d3a4db3cfee927043c3464dba55aff68d` |
| Preserved `const_text.json` | `58d7a9ac081ef8895165e02708185a26be986f39bfd79daa04ae34c57279d4ea` |
| Restored `config.json` | `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a` |

## Crash and runtime logs

The device reported the following on January 2, 2027, UTC+07:

```text
01-02 22:29:18.325   839  1225 I am_proc_died: [0,4554,jp.co.cygames.princessconnectredive,0,2]
timestamp=2027-01-02 22:29:18.327 pid=4554 realUid=10063 packageUid=10063 definingUid=10063 user=0
process=jp.co.cygames.princessconnectredive reason=2 (SIGNALED) subreason=0 (UNKNOWN) status=11
01-02 22:29:07.680  5403  5403 F linker  : CANNOT LINK EXECUTABLE "/system/product/app/TrichromeLibrary_overseas/TrichromeLibrary_overseas.apk!/lib/x86_64/libcrashpad_handler_trampoline.so": library "libc.so" not found: needed by main executable
```

The Trichrome fatal came from a separate PID. The game exit had no trace, so its cause remains undetermined.

[Focused excerpt](eris-excerpt.log) contains 73 lines from the debug cold start, including 60 unique layout lines. Neither SkillProbe tag, Monster, nor GUIGroup_Weak appeared in the run log.
