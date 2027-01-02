# Eris e52f811 native crash evidence

The game process on MuMu #0 (Eris_Test, Android 15, 127.0.0.1:16384) exited with signal 11 at 22:29:18 on January 2, 2027 (UTC+07). Android reported exit status 11 and no retained trace. The faulting library, symbol, module-relative PC, top frames, signal code, fault address, and registers x0–x7/lr/sp/pc could not be recovered. See the [original live QA report](report.md).

## Original exit record

The read-only exit-info capture retained the following entry for the original PID.

~~~text
timestamp=2027-01-02 22:29:18.327 pid=4554 realUid=10063 packageUid=10063 definingUid=10063 user=0
process=jp.co.cygames.princessconnectredive reason=2 (SIGNALED) subreason=0 (UNKNOWN) status=11
importance=100 pss=0.00 rss=1.1GB description=null state=empty trace=null
~~~

- DropBox data_app_native_crash returned no entries. SYSTEM_TOMBSTONE contained only older entries marked contents lost.
- The DEBUG/Eris and crash-buffer dumps contained no matching native trace. The readable text tombstone headers contained no matching game process. The newest listed tombstone was from 13:40.
- After the retained-trace check, a launcher invocation reached Eris initialization in PID 6457. The emulator launcher was visible on inspection. A second launch attempt via the game icon did not yield a verified in-game Home screen, so no character or Event tap was issued. Post-attempt DropBox, DEBUG/Eris, crash-buffer and exit-info captures yielded no new target SIGSEGV or backtrace. The original exit remained in exit-info with trace=null.
- The original and reproduction captures are under D:/Eris-Artifacts/qa-e52f811/. Device collection used C:/[Emulator]/MuMuPlayerGlobal/nx_main/adb.exe, the path recorded in the original QA script. The reproduction cleared logcat after retaining the initial dumps.

## PR #41 hook installation

- TextUtil.CorrectIllegalCharactersForUILabel installed at 0x40002a6879cc.
- PartsHeaderBackButton.SetTitleText(string) installed at 0x400027c5e1e4.
- The corresponding CustomUILabel.set_text and CustomUILabel.SetText(string,object[]) hooks installed at 0x40002a50aed8 and 0x40002a50b284.

The addresses above are runtime hook targets. The original log contains 83 Installed, 3 Skipped, and 0 Failed entries. A case-insensitive WARN/ERROR scan found 12 WARN entries and no ERROR entries.

## Verbatim hook status lines from the original eris.log

~~~text
[2027-01-02 22:27:47] [INFO] [Hook] Installed 'il2cpp_init' @ 0x40002712a848.
[2027-01-02 22:27:47] [INFO] [Hook] Installed 'il2cpp_init_utf16' @ 0x40002712a874.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'display' @ 0x4000275a0018.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'stringToLineStringList' @ 0x4000275a0514.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Initialize' @ 0x4000275db988.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Initialize' @ 0x4000275dbc9c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'createDetailStringList' @ 0x4000274e19d4.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'createShadowSkillDescription' @ 0x4000274e2f24.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'noColorStringToLineStringList' @ 0x4000274e351c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Initialize' @ 0x4000275b712c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'SetText' @ 0x4000275b79f0.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'colorStringToLineStringList' @ 0x4000274e4c50.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.Query._Setup' @ 0x40002c2ed36c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.Query..ctor' @ 0x40002c2ed284.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.PreparedQuery..ctor' @ 0x40002c2ed334.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.Connection.Query' @ 0x40002c2ed20c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.Connection.PreparedQuery' @ 0x40002c2ed2bc.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.PreparedQuery.BindInt' @ 0x40002c2ed9e8.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.PreparedQuery.Reset' @ 0x40002c2edc44.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.Query.Step' @ 0x40002c2ed4f4.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.Query.Dispose' @ 0x40002c2ed46c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.Connection.Open' @ 0x40002c2ec5b8.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Sqlite3Plugin.Query.GetText' @ 0x40002c2ed5d8.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UILabel.ProcessText(bool,bool)' @ 0x400029ae316c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UILabel.set_text' @ 0x400029ae1fd4.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UILabel.OnDisable' @ 0x400029ae2aa4.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UIPanel.LateUpdate' @ 0x400029aea70c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UILabel.OnFill' @ 0x400029ae60b4.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UIWidget.UpdateGeometry' @ 0x4000285b7d28.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UILabel.OnFontChanged' @ 0x400029ae2b3c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'CustomUILabel.set_text' @ 0x40002a50aed8.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UnityEngine.UI.Text.set_text' @ 0x40002c9c0d58.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'ConstText.Name' @ 0x400028397f88.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'ConstText.Format' @ 0x400028398130.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'CustomUILabel.SetText(string,object[])' @ 0x40002a50b284.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'TextUtil.CorrectIllegalCharactersForUILabel' @ 0x40002a6879cc.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'PartsHeaderBackButton.SetTitleText(string)' @ 0x400027c5e1e4.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'ExtensionMethods.SetActiveWithCheck(GO)' @ 0x40002a46af8c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'ExtensionMethods.SetActiveWithCheck(Mono)' @ 0x40002a46b04c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'PartsEquipmentDetail.setInfoStatusAndUI' @ 0x400027bc57d4.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'PartsEquipmentDetail.setAlert' @ 0x400027bc73a8.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'loadStoryAndLipsyncDataMain' @ 0x40002b3bf194.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'loadStoryDataImmidately' @ 0x40002b3bf2f8.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'ExitStory' @ 0x400027ab47d8.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'StartStory' @ 0x400027ab3330.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'ExitStory' @ 0x400027baee30.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'StartStory' @ 0x400027badd20.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'SetCommandParam' @ 0x4000279cd09c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'ExecCommand' @ 0x4000279cd25c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'TutorialExecCommand' @ 0x4000279ce0b8.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'setPrintText' @ 0x4000279cd3e0.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'OpenChoiceButton' @ 0x4000278039a0.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'updateAutoPlayStory' @ 0x400027bb7950.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'onClickNextCommand' @ 0x400027bb9720.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'FinishTypeWrite' @ 0x4000279cdde8.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'SkipStory' @ 0x400027ab48bc.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'StartShow' @ 0x400027574a18.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'StartHide' @ 0x400027574c7c.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Update' @ 0x400027bb7918.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'OnCompleteTypewrite' @ 0x4000279cd750.
[2027-01-02 22:27:48] [WARN] [Hook] Skipped 'Material.SetTexture(int)' @ 0x40002c6f7328: function too short (4 < 16 bytes).
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Material.SetTexture(string)' @ 0x40002c6f8cfc.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UISprite.set_atlas' @ 0x40002a2741c0.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UISprite.get_material' @ 0x40002a274138.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UITexture.set_mainTexture' @ 0x40002a277e24.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'UITexture.get_mainTexture' @ 0x40002a277d68.
[2027-01-02 22:27:48] [INFO] [Hook] Installed 'Material.set_mainTexture' @ 0x40002c6f72ac.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'DeleteFile' @ 0x40002a11bbf4.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'DeleteFileByAssetName' @ 0x40002a11bbd4.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'DeleteFileByAssetNameByList' @ 0x40002a11ba5c.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'BuildCache/4' @ 0x40002a117df0.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'BuildCache/5' @ 0x40002a117f4c.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'Prein/1' @ 0x40002a117ddc.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'Prein/2' @ 0x40002a117f34.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'AssetNameToCryptAtRelease' @ 0x40002a118098.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'AssetFileExists' @ 0x40002a117fb4.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'Parser.ConvertBinaryToCommandList' @ 0x400027aae374.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'Request.get_assetBundle' @ 0x40002c6dd5c8.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'LoadAssetWithSubAssets_Internal' @ 0x40002c6dd244.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'LoadAllAssets' @ 0x40002c6dd180.
[2027-01-02 22:27:50] [WARN] [Hook] Skipped 'Request.asset' @ 0x40002c6dd6a8: function too short (12 < 16 bytes).
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'Request.allAssets' @ 0x40002c6dd6b4.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'LoadFromFile_Internal' @ 0x40002c6dcd20.
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'CriWare.CriManaMovieMaterial.set_moviePath' @ 0x40002a2207a0.
[2027-01-02 22:27:50] [WARN] [Hook] Skipped 'CriMana.Player.SetFile': null address (target=0x0, detour=0x4000208e1304).
[2027-01-02 22:27:50] [INFO] [Hook] Installed 'ViewManager.ChangeView' @ 0x40002a234ca8.
~~~

## Final 40 lines from the original eris.log

The file ends at 22:29:00, approximately 18 seconds before the recorded process exit. The final entries are character-list layout diagnostics.

Original eris.log SHA-256 is 8e2f5466b0e67f57e5b6490101d4b4324bec2cd9e1e9eacca03cbaf87aa9e519.

~~~text
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/SDCardSaveSetting/State_Normal/Label key=global source=path id=0 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=180 containerW=0 containerDx=0.0
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/SDCardSaveSetting/State_Normal/Label key=global source=SetText id=1656981757 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=180 containerW=0 containerDx=0.0
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/OfficialSite/State_Normal/Label key=global source=path id=0 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=2 spacingX=0 width=138 containerW=0 containerDx=0.0
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/BottomButtonGroup/BackTitle/State_Normal/Label key=global source=path id=0 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=252 containerW=252 containerDx=-31.4
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/Friend/State_Normal/Label key=global source=SetText id=1900281136 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=170 containerW=170 containerDx=11.1
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/BottomButtonGroup/BackTitle/State_Normal/Label key=global source=SetText id=1764702287 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=252 containerW=252 containerDx=-31.4
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/Cartoon/State_Normal/Label key=global source=SetText id=1836874476 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=176 containerW=176 containerDx=7.1
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/AccountTransfer/State_Normal/Label key=global source=SetText id=2019027670 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=170 containerW=0 containerDx=0.0
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/SerialCode/State_Normal/Label key=global source=SetText id=1618052497 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=180 containerW=0 containerDx=0.0
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/Emblem/State_Normal/Label key=global source=SetText id=1777814618 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=176 containerW=176 containerDx=7.1
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/ShioriEvent/State_Normal/Label key=global source=SetText id=1490195479 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=180 containerW=0 containerDx=0.0
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/TrialBattle/State_Normal/Label key=global source=SetText id=1132476716 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=180 containerW=0 containerDx=0.0
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/SystemSetting/State_Normal/Label key=global source=SetText id=1648850641 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=175 containerW=175 containerDx=14.1
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/Help/State_Normal/Label key=global source=SetText id=2005372903 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=173 containerW=173 containerDx=10.9
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/OfficialSite/State_Normal/Label key=global source=SetText id=1930796782 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=2 spacingX=0 width=138 containerW=0 containerDx=0.0
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/Support/State_Normal/Label key=global source=SetText id=2042819275 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=170 containerW=170 containerDx=11.1
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/Profile/State_Normal/Label key=global source=SetText id=2137492362 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=175 containerW=175 containerDx=7.4
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/MiddleButtonGroup/Achievement/State_Normal/Label key=global source=SetText id=1731406107 original=26 requested=-1 entry=26 pre=26 post=26 final=26 mFinalFontSize=26 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=181 containerW=181 containerDx=11.8
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/TopButtonGroup/Album/State_Normal/Label key=global source=SetText id=1102080402 original=27 requested=-1 entry=27 pre=27 post=27 final=27 mFinalFontSize=27 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=114 containerW=0 containerDx=0.0
[2027-01-02 22:28:54] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewMenuTop/MenuContents/WidgetOff/TopButtonGroup/Item/State_Normal/Label key=global source=SetText id=1095462375 original=27 requested=-1 entry=27 pre=27 post=27 final=27 mFinalFontSize=27 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=112 containerW=0 containerDx=0.0
[2027-01-02 22:28:59] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/PartsFooter/SlideBottom/ButtonUnit/Selected/Label key=_Game/UI Root/ViewsArea/PartsFooter/SlideBottom/ButtonUnit/**/Label source=path id=0 original=21 requested=-1 entry=21 pre=21 post=21 final=21 mFinalFontSize=21 font=FOT-HummingStd-E custom=0 overflow=0 spacingX=0 width=140 containerW=140 containerDx=0.0
[2027-01-02 22:28:59] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/PartsFooter/SlideBottom/ButtonUnit/Selected/Label key=_Game/UI Root/ViewsArea/PartsFooter/SlideBottom/ButtonUnit/**/Label source=path id=0 original=21 requested=-1 entry=21 pre=21 post=21 final=21 mFinalFontSize=21 font=Nunito-ExtraBold custom=1 overflow=0 spacingX=0 width=140 containerW=140 containerDx=0.0
[2027-01-02 22:28:59] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/PartsFooter/SlideBottom/ButtonUnit/Selected/Label key=_Game/UI Root/ViewsArea/PartsFooter/SlideBottom/ButtonUnit/**/Label source=SetText id=2071607613 original=21 requested=-1 entry=21 pre=21 post=21 final=21 mFinalFontSize=21 font=Nunito-ExtraBold custom=1 overflow=0 spacingX=0 width=140 containerW=140 containerDx=0.0
[2027-01-02 22:28:59] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_All/Label key=global source=path id=0 original=22 requested=-1 entry=22 pre=22 post=22 final=22 mFinalFontSize=22 font=FOT-HummingStd-E custom=0 overflow=0 spacingX=0 width=77 containerW=77 containerDx=0.0
[2027-01-02 22:28:59] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_All/Label key=global source=path id=0 original=22 requested=-1 entry=22 pre=22 post=22 final=22 mFinalFontSize=22 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=77 containerW=77 containerDx=0.0
[2027-01-02 22:28:59] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_All/Label key=global source=SetText id=1162645163 original=22 requested=-1 entry=22 pre=22 post=22 final=22 mFinalFontSize=22 font=Nunito-Bold custom=1 overflow=0 spacingX=0 width=77 containerW=77 containerDx=0.0
[2027-01-02 22:28:59] [DEBUG] [Texture] Loaded custom Texture2D 'AtlasUnitCommonTalent' (300441 bytes).
[2027-01-02 22:28:59] [DEBUG] [Texture] Applied UV overrides for atlas 'AtlasUnitCommonTalent'.
[2027-01-02 22:28:59] [DEBUG] [Texture] Loaded custom Texture2D 'AtlasUnitCommon' (123845 bytes).
[2027-01-02 22:28:59] [DEBUG] [Texture] Applied UV overrides for atlas 'AtlasUnitCommon'.
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_1/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_1/Label source=SetText id=0 original=22 requested=16 entry=16 pre=16 post=16 final=16 mFinalFontSize=16 font=FOT-HummingStd-E custom=0 overflow=0 spacingX=-1 width=28 containerW=0 containerDx=0.0
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_2/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_2/Label source=SetText id=0 original=22 requested=14 entry=14 pre=14 post=14 final=14 mFinalFontSize=14 font=FOT-HummingStd-E custom=0 overflow=0 spacingX=-1 width=28 containerW=0 containerDx=0.0
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_3/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_3/Label source=SetText id=0 original=22 requested=16 entry=16 pre=16 post=16 final=16 mFinalFontSize=16 font=FOT-HummingStd-E custom=0 overflow=0 spacingX=-1 width=28 containerW=0 containerDx=0.0
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_4/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_4/Label source=SetText id=0 original=22 requested=16 entry=16 pre=16 post=16 final=16 mFinalFontSize=16 font=FOT-HummingStd-E custom=0 overflow=0 spacingX=-1 width=28 containerW=0 containerDx=0.0
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_5/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_5/Label source=SetText id=0 original=22 requested=16 entry=16 pre=16 post=16 final=16 mFinalFontSize=16 font=FOT-HummingStd-E custom=0 overflow=0 spacingX=-1 width=37 containerW=37 containerDx=4.5
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_1/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_1/Label source=SetText id=0 original=22 requested=16 entry=16 pre=16 post=16 final=16 mFinalFontSize=16 font=Nunito-Bold custom=1 overflow=0 spacingX=-1 width=28 containerW=0 containerDx=0.0
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_2/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_2/Label source=SetText id=0 original=22 requested=14 entry=14 pre=14 post=14 final=14 mFinalFontSize=14 font=Nunito-Bold custom=1 overflow=0 spacingX=-1 width=28 containerW=0 containerDx=0.0
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_3/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_3/Label source=SetText id=0 original=22 requested=16 entry=16 pre=16 post=16 final=16 mFinalFontSize=16 font=Nunito-Bold custom=1 overflow=0 spacingX=-1 width=28 containerW=0 containerDx=0.0
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_4/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_4/Label source=SetText id=0 original=22 requested=16 entry=16 pre=16 post=16 final=16 mFinalFontSize=16 font=Nunito-Bold custom=1 overflow=0 spacingX=-1 width=28 containerW=0 containerDx=0.0
[2027-01-02 22:29:00] [DEBUG] [Layout] path=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_5/Label key=_Game/UI Root/ViewsArea/View/ViewUnitTop/WidgetOff/contents/FilterTab/TabButton_Talent_5/Label source=SetText id=0 original=22 requested=16 entry=16 pre=16 post=16 final=16 mFinalFontSize=16 font=Nunito-Bold custom=1 overflow=0 spacingX=-1 width=37 containerW=37 containerDx=4.5
~~~
