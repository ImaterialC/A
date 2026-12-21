# Option B — Simple story translation workflow

After a CDN update, open one story list in Misora or from the command line. See which stories need work, send them to a worker, then verify and install the results locally.

## In scope

- Open the same workflow from Misora’s **Tools** menu or a standalone CLI with a Windows `.bat` launcher for automation.
- On open, find local story bundles using the CDN manifest and files on disk. Compare them with translations in the game. Show **Installed** with **Global (Crunchyroll)** or **Manual** as the source, **Ready to install**, and **Untranslated / queued**.
- Send selected stories through **Web via GitHub MCP**, **ZIP**, or **Local Agent**. Borrow only these three choices from [Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fd42204a1cd050272c248fc359a1a9f073b50d4f). Keep one worker format and avoid separate protocols and ledgers.
- Return through **Local Agent** or **Tools** to verify the worker’s response, resolve review findings, install the translation and refresh the list.

## Installed stories and Global coverage

**Index Global stories and always skip them.** Show them separately from Manual stories in the list and counts. Exclude them from the translation queue, all three dispatch routes and installation. Apply the same rule when a worker returns an older result. A Global story needs no translation, rebuild or replacement.

On this PC the game’s `BepInEx\Translation` points to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation`. Scan its `en\RedirectedResources` folder once. **Installed** means the file is present in that game-facing folder. Playback in the client remains unverified.

**Proposed detection rule.** Match the exact relative path in the `##CR ignore` section of PriconneRe-TL’s `.gitignore`. Preserve leading zeros. Git tracking alone cannot distinguish the two sources. Recheck the match before installation so a new Global file wins over an older workpack.

| Example | What the list shows | Action |
| --- | --- | --- |
| `0000011` has a file and an exact Global marker | Installed · Global | Skip |
| `1419001` has a file and a Manual index entry, with no Global marker | Installed · Manual | Replacement policy open |
| A Global marker exists but the file is missing | Global · File missing | Skip and show the discrepancy |

On 2026-12-21 the local checkout at `a0c9054` contained 2,371 top-level files matching `storydata_<seven digits>.unity3d`. Of those, 2,367 matched Global markers. The remaining four (`1419001`–`1419004`) appear in `!!Index.md`. Eight other entries in that index (`5222000`–`5222007`) had no corresponding installed file. An index entry alone cannot establish installation or readiness.

## What Option A already provides

[Misora at 55c5174](https://github.com/ImaterialC/Misora-Editor/tree/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch) provides extraction, workpack export, verification and rebuild. Reuse GLOSS-02 and these operations for every route. Under [DEC-27 and DEC-29](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/docs/project/DECISIONS.md#L34-L36), the editor’s interactive glossary session stays in memory. Batch workpacks stay local and rebuilds recheck live inputs before writing a separate output. The original CDN bundle stays untouched.

## Open questions

- Should installed Manual stories also be skipped, or should the operator be able to select one for retranslation and replacement?
- How should Misora label an installed story with no reliable origin, or flag a change to an individual CDN source?
- What confirms **Ready to install** after a worker returns a translation?
- Which files may leave the machine for Web and ZIP, and where should the Web worker return its result?
