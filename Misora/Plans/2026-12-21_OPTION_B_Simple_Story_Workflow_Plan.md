# Option B — Simple story translation workflow

After a CDN update, open one story list in Misora or from the command line. See which stories need work, send them to a worker, then verify and install the results locally.

## In scope

- Open the same workflow from Misora’s **Tools** menu or a standalone CLI with a Windows `.bat` launcher for automation.
- On open, find local story bundles using the CDN manifest and files on disk. Compare them with translations in the game. Show **Installed** with **Global (Crunchyroll)**, **Manual** or **Misora** as the source, **Ready to install**, and **Untranslated / queued**.
- Send selected stories through **Web via GitHub MCP**, **ZIP**, or **Local Agent**. Borrow only these three choices from [Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fd42204a1cd050272c248fc359a1a9f073b50d4f). Keep one worker format and avoid separate protocols and ledgers.
- Return through **Local Agent** or **Tools** to verify the worker’s response, resolve review findings, install the translation and refresh the list.

## Installed stories and repeat runs

**Index Global stories and always skip them.** Show them separately from Manual stories in the list and counts. Exclude them from the translation queue, all three dispatch routes and installation. Apply the same rule when a worker returns an older result. A Global story needs no translation, rebuild or replacement.

**Label Manual stories and skip them by default.** Keep them visible in the index. A normal run leaves existing translations alone.

**Recognize Misora’s own installations.** After installation through any worker route, reopening Tools or running the CLI again must show the same unchanged story as **Installed · Misora**. Do not queue it again. This label identifies the installation method, regardless of which worker translated the story.

On this PC the game’s `BepInEx\Translation` points to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation`. Scan its `en\RedirectedResources` folder once. **Installed** means the file is present in that game-facing folder. Playback in the client remains unverified.

### One marker in `!!Index.md`

**Use the existing `RedirectedResources/!!Index.md` as the only record of Misora installations.** Keep its story headings, notes and hand-written entries. No separate database, JSON index or file fingerprints are needed for these labels. Option A still performs its normal verification.

Proposed example using the existing list format. The first line is an existing manual entry. The second illustrates a future installation.

```markdown
- storydata_1419001
- storydata_7023000 (Misora)
```

After a successful install, append `(Misora)` to the matching entry or add one marked line if absent. Preserve leading zeros. A rescan only reads the file. Repeated runs must never duplicate entries. If the marker cannot be saved, report the installed file and the missing label so the operator can correct it without reinstalling.

### Proposed scan order

| Evidence | Display | Default action |
| --- | --- | --- |
| Exact path under `##CR ignore` in `.gitignore` | Global, with file presence shown separately | Always skip |
| Other installed bundle with `(Misora)` beside its ID | Installed · Misora | Skip |
| Other installed bundle without the marker | Installed · Manual | Skip |
| Entry in `!!Index.md` without its bundle | Listed · File missing | Show the discrepancy and check for a verified result |

Check Global first, including when a worker returns an older result. For other files, Manual is the default label. The marker records how a story was installed. Editing the bundle later leaves that label unchanged until someone edits the line. This tradeoff keeps the list easy to maintain by hand.

### Local evidence

On 2026-12-21 the local checkout at `a0c9054` contained 2,371 top-level files matching `storydata_<seven digits>.unity3d`. Of those, 2,367 matched Global markers. The remaining four (`1419001`–`1419004`) appear in `!!Index.md`. Eight entries for event 104 (`5222000`–`5222007`) appear in both the index and CDN manifest `10071810`. The local CDN story folder and `RedirectedResources` contained none of those eight bundles. The `Event/5222-104` directory was empty. The meaning of these hand-written entries is still open.

## What Option A already provides

[Misora at 55c5174](https://github.com/ImaterialC/Misora-Editor/tree/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch) provides extraction, workpack export, verification and rebuild. Reuse GLOSS-02 and these operations for every route. Under [DEC-27 and DEC-29](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/docs/project/DECISIONS.md#L34-L36), the editor’s interactive glossary session stays in memory. Batch workpacks stay local and rebuilds recheck live inputs before writing a separate output. The original CDN bundle stays untouched.

## Open questions

- What does a hand-written entry with no installed bundle mean for the queue, as in event 104?
- How should Misora flag a change to an individual CDN source?
- What confirms **Ready to install** after a worker returns a translation?
- Which files may leave the machine for Web and ZIP, and where should the Web worker return its result?
