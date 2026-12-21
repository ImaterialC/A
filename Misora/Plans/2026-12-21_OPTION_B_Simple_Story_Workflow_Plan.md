# Option B — Simple story translation workflow

After a CDN update, open one story list in Misora or from the command line. See which stories need work, send them to a worker, then verify and install the results locally.

## In scope

- Open the same workflow from Misora’s **Tools** menu or a standalone CLI with a Windows `.bat` launcher for automation.
- On open, find local story bundles using the CDN manifest and files on disk. Compare them with translations in the game. Show **Installed** with **Global (Crunchyroll)**, **Manual** or **Misora** as the source, **Translated · Not installed**, and **Untranslated / queued**. Offer **Verify & Install** when the required files are available.
- Send selected stories through **Web via GitHub MCP**, **ZIP**, or **Local Agent**. Borrow only these three choices from [Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fd42204a1cd050272c248fc359a1a9f073b50d4f). Keep one worker format and avoid separate protocols and ledgers.
- Run **Verify & Install** once through **Local Agent**, the CLI or **Tools**. Clean results install automatically. Only exceptions need attention.

## What the story list means

**Treat each story ID as permanent.** The project assumes that published stories stay unchanged. On open, match IDs across the current manifest, local CDN files, translation index and installed files. Show the existing backlog alongside new stories. A CDN update adds IDs to consider. Skip version comparisons, stale flags and automatic retranslation. Option A keeps its normal input checks during verification and rebuild.

**An index entry means the translation is complete.** Include these IDs even if the local CDN folder lacks the source bundle. Keep them out of the translation queue. The presence of `storydata_<ID>.unity3d` in the game’s `RedirectedResources` folder tells Misora whether a translation is installed. A missing bundle changes installation status only.

**Keep Global, Manual and Misora distinct.** Always skip Global, including when an old worker result arrives. Skip Manual by default. Recognize Misora’s own translations across Tools, the CLI and all three worker routes. Repeated scans must never send completed stories back to a worker.

### Proposed scan order

Read the selected `storydata2_assetmanifest` and match `a/storydata_<ID>.unity3d` to `D:\CDN\a\storydata\assetbundle\<ID>.unity3d` and `RedirectedResources/storydata_<ID>.unity3d`. Start with seven-digit IDs. Include installed and indexed IDs even when absent from the manifest. Preserve leading zeros and leave movies and other asset types out of this list. Open Unity bundles only for selected work.

| What Misora finds | What the user sees | Default action |
| --- | --- | --- |
| An exact Global path under `##CR ignore` in `.gitignore` | Global, with installation status | Always skip |
| Installed bundle with a `(Misora)` entry | Installed · Misora | Skip |
| Other installed bundle | Installed · Manual | Skip |
| Indexed ID without an installed bundle | Translated · Not installed, with Manual or Misora label | Show missing files or offer installation when ready |
| All worker responses available locally | Ready to verify | Offer **Verify & Install** |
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

After a successful automated install, add the marked line once. Scans leave the index untouched. If the update fails, report the missing label and preserve any installed file. Installation never requires sending the story back to the worker.

### Local evidence

The local `10071810` manifest lists 9,541 seven-digit story IDs. Of these, 9,533 had a local CDN source and 7,163 had a local source without an installed file. These are candidates before checking completed and queued work. The [sample story](../sample/7023000.unity3d) matches the local CDN file byte for byte.

On 2026-12-21 the local checkout at `a0c9054` contained 2,371 top-level files matching `storydata_<seven digits>.unity3d`. Of those, 2,367 matched Global markers. The remaining four (`1419001`–`1419004`) appear in `!!Index.md`. Eight entries for event 104 (`5222000`–`5222007`) appear in both the index and CDN manifest `10071810`. The local CDN story folder and `RedirectedResources` contained none of those eight bundles. The `Event/5222-104` directory was empty. These eight belong under **Translated · Not installed · Manual**. Show which files are missing and skip dispatch.

## What Option A already provides

[Misora at 55c5174](https://github.com/ImaterialC/Misora-Editor/tree/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch) provides extraction, workpack export, verification and rebuild. Reuse GLOSS-02 and these operations for every route. Under [DEC-27 and DEC-29](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/docs/project/DECISIONS.md#L34-L36), the editor’s interactive glossary session stays in memory. Batch workpacks stay local and rebuilds recheck live inputs before writing a separate output. The original CDN bundle stays untouched.

## One worker format, three ways to send it

[Option A’s exporter](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch/workpack.py#L613-L716) already places the selected text, formatting instructions and relevant GLOSS-02 terms in each `part_NNN.prompt.md`. The worker returns `responses/part_NNN.response.txt` under the matching bundle folder. Keep the original workpack, complete glossary snapshot and Unity bundles local.

**Proposed handoff.** Borrow the [three choices in Mimi’s wizard](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/ops/wizard.py#L399). Transfer the same prompt files and a short instruction for returning the output. No worker writes into the game.

| Choice | Operator action | Where the answer goes |
| --- | --- | --- |
| Web via GitHub MCP | Publish selected prompts under `ImaterialC/Mimi` → `Misora/` and copy the worker instructions | The worker commits responses in the same story folder. **Verify & Install** fetches those answers. |
| ZIP | Send the generated ZIP and select the returned ZIP | Misora reads the expected response files into the local workpack. |
| Local Agent | Copy the instructions with the local workpack path | The agent writes responses directly in that folder. |

### Web via GitHub MCP

**Use the private [ImaterialC/Mimi](https://github.com/ImaterialC/Mimi) repository, under `Misora/` only.** This folder holds the Web exchange. Misora uses its own Option A files independently of the Mimi application.

For example, the first part of story `7023000` would use these paths on `main`.

```text
Misora/7023000/part_001.prompt.md
Misora/7023000/responses/part_001.response.txt
```

One folder per story keeps the instructions short. Each extra part uses Option A’s existing numbering. Reopening an outstanding assignment reuses its prompt. Avoid replacing pending work. Copy only expected response files into the matching local workpack. Use direct commits if permitted, without per-worker branches, PRs or a separate task ledger.

The private repository’s `main` at `cc12f96` had no tracked `Misora/` folder. Direct write access for the local publisher and the Web worker remains unverified. Check both with a small sample before sending real work. A failed transfer leaves the local package available for ZIP or Local Agent.

## Verify & Install

**One action per selection.** For example, select story `7023000` and run **Verify & Install**. Misora checks that the story is still eligible, verifies every returned part and rebuilds the bundle. On success it writes `RedirectedResources/storydata_7023000.unity3d`, adds `- storydata_7023000 (Misora)` to the index once and refreshes the row to **Installed · Misora**. Running the action again skips it.

Use [Option A’s rebuild operation](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch/rebuild.py#L339-L461) with the explicit destination filename for each story and overwrite disabled. It rechecks the inputs internally. Keep the result for each story separate so a problem with one story leaves other successful installs intact.

**Only exceptions need review.** Missing answers or hard errors block that story. Keep Option A’s explicit review of flagged results. A [technical pass](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch/verify.py#L670-L696) alone cannot establish translation quality. A proposed preflight check holds a story for review if dialogue was requested and none changed. Genuine metadata-only work remains eligible.

## Proposed entry points

Add **Tools → Story Translation…** beside the [existing batch command](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/ui/mixins/chrome.py#L372-L379). The existing [Batch Translate Story](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/misora.py#L13430-L13435) requires an open document. The new list opens independently. One shared Python workflow supplies scan, dispatch and **Verify & Install** to the dialog and CLI. The Windows launcher simply forwards CLI arguments.

## How to check the workflow

For a first walkthrough, use a copy of `7023000` and a temporary translation folder. Follow a clean result through **Verify & Install** and reopen the list from the other entry point. Expect one installed bundle, one marked entry and no repeat dispatch. Each route should accept the same answer for the same exported prompt.

Check that a Global story stays untouched, an indexed Manual story with no bundle stays out of the queue and an incomplete answer produces no installation or index entry. A scan alone must leave all inputs unchanged.
