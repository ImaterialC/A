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

### Proposed detection rules

**Global takes priority.** Match the exact relative path in the `##CR ignore` section of PriconneRe-TL’s `.gitignore`. Preserve leading zeros. Git tracking alone cannot distinguish the two sources. Recheck the match before installation so a new Global file wins over an older workpack.

| Example | What the list shows | Action |
| --- | --- | --- |
| `0000011` has a file and an exact Global marker | Installed · Global | Skip |
| `1419001` has a file and a Manual index entry, with no Global marker | Installed · Manual | Skip by default |
| `7023000` after a hypothetical Misora install, with matching file contents | Installed · Misora | Skip |
| The installed `7023000` file later changes | Installed · Changed since Misora install | Keep it and flag the change |
| A recorded Misora output is missing | Not installed | Check for a valid local result before queuing |
| A Global marker exists but the file is missing | Global · File missing | Skip and show the discrepancy |

**Keep one small index of current installations.** Each entry needs only the seven-digit story ID as text and the SHA-256 fingerprint of the installed bundle. Option A already returns [`output_bundle_sha256`](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch/rebuild.py#L294-L325) after reopening the rebuilt file. Record that value only after a successful install and a match at the destination. Keep previous workpacks, timestamps, prompts and job history out of this decision.

On each scan, compare the installed file with its recorded fingerprint. A mismatch shows a change, without guessing who made it. If the index cannot be read or saved, report that problem and protect existing files. Use **Manual** for known manual entries and **Unknown** when origin is unclear. Neither case permits automatic replacement.

**Proposed location.** Keep `docs/misora/story-installs.json` in PriconneRe-TL, outside the game folder. A normal commit containing the index and its matching bundles would carry the labels to another checkout. A local index also works for repeat runs on one PC, but loses that portability. Neither option needs automatic Git operations.

### Local evidence

On 2026-12-21 the local checkout at `a0c9054` contained 2,371 top-level files matching `storydata_<seven digits>.unity3d`. Of those, 2,367 matched Global markers. The remaining four (`1419001`–`1419004`) appear in `!!Index.md`. Eight other entries in that index (`5222000`–`5222007`) had no corresponding installed file. An index entry alone cannot establish installation or readiness.

## What Option A already provides

[Misora at 55c5174](https://github.com/ImaterialC/Misora-Editor/tree/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch) provides extraction, workpack export, verification and rebuild. Reuse GLOSS-02 and these operations for every route. Under [DEC-27 and DEC-29](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/docs/project/DECISIONS.md#L34-L36), the editor’s interactive glossary session stays in memory. Batch workpacks stay local and rebuilds recheck live inputs before writing a separate output. The original CDN bundle stays untouched.

## Open questions

- Should the Misora index travel with PriconneRe-TL or stay local to one PC?
- How should Misora flag a change to an individual CDN source?
- What confirms **Ready to install** after a worker returns a translation?
- Which files may leave the machine for Web and ZIP, and where should the Web worker return its result?
