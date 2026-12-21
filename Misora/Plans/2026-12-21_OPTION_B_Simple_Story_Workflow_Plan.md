# Option B — Simple story translation workflow

After a CDN update, open one story list in Misora or from the command line. See which stories need work, send them to a worker, then verify and install the results locally.

## In scope

- Open the same workflow from Misora’s **Tools** menu or a standalone CLI with a Windows `.bat` launcher for automation.
- On open, find local story bundles using the CDN manifest and files on disk. Compare them with translations in the game. Show **Installed** with **Global (Crunchyroll)**, **Manual** or **Misora** as the source, **Translated · Not installed**, and **Untranslated / queued**. Enable **Install** when the required files are available and verified.
- Send selected stories through **Web via GitHub MCP**, **ZIP**, or **Local Agent**. Borrow only these three choices from [Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fd42204a1cd050272c248fc359a1a9f073b50d4f). Keep one worker format and avoid separate protocols and ledgers.
- Return through **Local Agent** or **Tools** to verify the worker’s response, resolve review findings, install the translation and refresh the list.

## What the story list means

**Treat each story ID as permanent.** The project assumes that published stories stay unchanged. On open, match IDs across the current manifest, local CDN files, translation index and installed files. Show the existing backlog alongside new stories. A CDN update adds IDs to consider. Skip version comparisons, stale flags and automatic retranslation. Option A keeps its normal input checks during verification and rebuild.

**An index entry means the translation is complete.** Include these IDs even if the local CDN folder lacks the source bundle. Keep them out of the translation queue. The presence of `storydata_<ID>.unity3d` in the game’s `RedirectedResources` folder tells Misora whether a translation is installed. A missing bundle changes installation status only.

**Keep Global, Manual and Misora distinct.** Always skip Global, including when an old worker result arrives. Skip Manual by default. Recognize Misora’s own translations across Tools, the CLI and all three worker routes. Repeated scans must never send completed stories back to a worker.

### Proposed scan order

| What Misora finds | What the user sees | Default action |
| --- | --- | --- |
| An exact Global path under `##CR ignore` in `.gitignore` | Global, with installation status | Always skip |
| Installed bundle with a `(Misora)` entry | Installed · Misora | Skip |
| Other installed bundle | Installed · Manual | Skip |
| Indexed ID without an installed bundle | Translated · Not installed, with Manual or Misora label | Show missing files or offer installation when ready |
| A worker result waiting locally | Verify result | Check it before offering installation |
| Work already sent to a worker | Queued | Avoid duplicate dispatch |
| Other local CDN story | Untranslated | Available for selection |

On this PC the game’s `BepInEx\Translation` points to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation`. Scan its `en\RedirectedResources` folder once. Installation here means presence on disk. In-game playback remains unverified.

### One editable list of completed translations

Keep `RedirectedResources/!!Index.md` as the single list. The owner allows a rename such as `0_Index.md`. Keeping the current name avoids a migration. Preserve the existing headings, notes and leading zeros.

Proposed format, with a real manual entry followed by an illustrative Misora result.

```markdown
- storydata_1419001
- storydata_7023000 (Misora)
```

A plain entry means Manual. The suffix identifies an automated translation even after its workpack is removed. Editing the bundle later leaves the label unchanged until someone edits the line. No separate database, JSON index or hash history is needed.

Add a marked line once when Misora records a completed translation. Scans leave the index untouched. If the update fails, report the missing label and preserve any installed file. Installation never requires sending the story back to the worker.

### Local evidence

On 2026-12-21 the local checkout at `a0c9054` contained 2,371 top-level files matching `storydata_<seven digits>.unity3d`. Of those, 2,367 matched Global markers. The remaining four (`1419001`–`1419004`) appear in `!!Index.md`. Eight entries for event 104 (`5222000`–`5222007`) appear in both the index and CDN manifest `10071810`. The local CDN story folder and `RedirectedResources` contained none of those eight bundles. The `Event/5222-104` directory was empty. These eight belong under **Translated · Not installed · Manual**. Show which files are missing and skip dispatch.

## What Option A already provides

[Misora at 55c5174](https://github.com/ImaterialC/Misora-Editor/tree/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch) provides extraction, workpack export, verification and rebuild. Reuse GLOSS-02 and these operations for every route. Under [DEC-27 and DEC-29](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/docs/project/DECISIONS.md#L34-L36), the editor’s interactive glossary session stays in memory. Batch workpacks stay local and rebuilds recheck live inputs before writing a separate output. The original CDN bundle stays untouched.

## Proposed return flow

Run [Option A verification](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch/verify.py#L670-L696) on the returned parts. Show how many dialogue lines changed out of those checked. A technical pass alone cannot establish translation quality. If dialogue was requested and none changed, ask for review. Respect Option A’s review flags and allow genuine metadata-only work. Hard errors block installation.

For a clean result with changes, offer **Install** directly. On a successful install, record the Misora marker once. A verified result that has yet to be installed stays visible in the local workpack. This proposal combines acceptance and installation in one action.

## Open questions

- Should **Install** also confirm completion, or should users be able to mark a result complete and add it to the index before installing it?
- Which files may leave the machine for Web and ZIP, and where should the Web worker return its result?
