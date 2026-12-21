# Option B — Simple story translation workflow

After a CDN update, open **Tools → Story Translation…** or run `story.bat scan`. Select untranslated stories, choose a worker route and return for **Verify & Install**. The same commands let a local agent run the workflow without opening the editor.

## In scope

- Open the same workflow from Misora’s **Tools** menu or a standalone CLI with a Windows `.bat` launcher for automation.
- On open, find local story bundles using the CDN manifest and files on disk. Compare them with translations in the game. Show **Installed** with **Global (Crunchyroll)**, **Manual** or **Misora** as the source, **Translated · Not installed**, and **Untranslated / queued**. Offer **Verify & Install** when the required files are available.
- Send selected stories through **Web via GitHub MCP**, **ZIP**, or **Local Agent**. Borrow only these three choices from [Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fd42204a1cd050272c248fc359a1a9f073b50d4f). Keep one worker format and avoid separate protocols and ledgers.
- Run **Verify & Install** once through **Local Agent**, the CLI or **Tools**. Clean results install automatically. Only exceptions need attention.

## What the story list means

**Treat each story ID as permanent.** A CDN update adds stories to the existing backlog. Skip version comparisons and automatic retranslation. Option A keeps its normal input checks during verification and rebuild.

**An index entry means the translation is complete.** Only a file in `RedirectedResources` counts as installed. A missing bundle never sends an indexed story back to the queue.

**Always skip Global**, including when an old worker result arrives. Skip Manual and previously installed Misora translations by default.

### Proposed scan order

Apply the first matching row. Show the source and missing files separately from the default action.

Read the selected `storydata2_assetmanifest` and match `a/storydata_<ID>.unity3d` to `D:\CDN\a\storydata\assetbundle\<ID>.unity3d` and `RedirectedResources/storydata_<ID>.unity3d`. Start with seven-digit IDs. Include installed and indexed IDs even when absent from the manifest. Preserve leading zeros and leave movies and other asset types out of this list. Open Unity bundles only for selected work.

| What Misora finds | What the user sees | Default action |
| --- | --- | --- |
| Exact path in the `##CR ignore` section of `.gitignore` | Global, with installation status | Always skip |
| Installed bundle with a `(Misora)` entry | Installed · Misora | Skip |
| Other installed bundle | Installed · Manual | Skip |
| Indexed ID without an installed bundle | Translated · Not installed, with Manual or Misora label | Show missing files. Only offer to restore a ready Misora result. |
| All worker responses available locally | Ready to verify | Offer **Verify & Install** |
| Local workpack awaiting answers | Queued · received / expected parts | Reuse the existing prompt |
| Other local CDN story | Untranslated | Available for selection |
| Manifest ID alone | Source missing | Show the expected path and skip |

On this PC the game’s `BepInEx\Translation` points to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation`. Scan its `en\RedirectedResources` folder once. Installation here means presence on disk. In-game playback remains unverified.

### One editable list of completed translations

Keep `RedirectedResources/!!Index.md` to avoid a rename. Preserve headings, notes and leading zeros. Global already has an index in `.gitignore`. Show those IDs in the list without copying thousands of lines into Markdown.

Proposed format, with a real manual entry followed by an illustrative Misora result.

```markdown
- storydata_1419001
- storydata_7023000 (Misora)
```

A plain entry means Manual. The suffix identifies an automated translation even after its workpack is removed. Editing the bundle later leaves the label unchanged until someone edits the line. No separate database, JSON index or hash history is needed.

After a successful automated install, add the line once under `## Misora` to avoid grouping it with a manual event. Never record pending work. If the index write fails, show the exact line to add. The installed file stays protected, appearing as Manual until the line is repaired.

### Local evidence

The local `10071810` manifest lists 9,541 seven-digit story IDs. Of these, 9,533 had a local CDN source and 7,163 had a local source without an installed file. These are candidates before checking completed and queued work. The [sample story](../sample/7023000.unity3d) matches the local CDN file byte for byte.

On 2026-12-21 the local checkout at `a0c9054` contained 2,371 top-level files matching `storydata_<seven digits>.unity3d`. Of those, 2,367 matched Global markers. The remaining four (`1419001`–`1419004`) appear in `!!Index.md`. Eight entries for event 104 (`5222000`–`5222007`) appear in both the index and CDN manifest `10071810`. The local CDN story folder and `RedirectedResources` contained none of those eight bundles. The `Event/5222-104` directory was empty. These eight belong under **Translated · Not installed · Manual**. Show which files are missing and skip dispatch.

## What Option A already provides

[Misora at 55c5174](https://github.com/ImaterialC/Misora-Editor/tree/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch) provides extraction, workpack export, verification and rebuild. Reuse GLOSS-02 and these operations for every route. Under [DEC-27 and DEC-29](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/docs/project/DECISIONS.md#L34-L36), the editor’s interactive glossary session stays in memory. Batch workpacks stay local and rebuilds recheck live inputs before writing a separate output. The original CDN bundle stays untouched.

## One worker format, three ways to send it

[Option A’s exporter](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch/workpack.py#L613-L716) already places the selected text, formatting instructions and relevant GLOSS-02 terms in each `part_NNN.prompt.md`. The worker returns `responses/part_NNN.response.txt` under the matching bundle folder. Keep the original workpack, complete glossary snapshot and Unity bundles local. Only prompts and short return instructions go to the worker.

Use the [three choices in Mimi’s wizard](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/fd42204a1cd050272c248fc359a1a9f073b50d4f/src/mimi/ops/wizard.py#L399). No translation worker writes into the game.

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

Keep Option A’s part numbering. Use direct commits if permitted, without per-worker branches, PRs or a separate task ledger. Leave existing prompts and answers intact.

The private repository’s `main` at `cc12f96` had no tracked `Misora/` folder. Direct write access for the local publisher and the Web worker remains unverified. Check both with a small sample before sending real work. A failed transfer leaves the local package available for ZIP or Local Agent.

## Verify & Install

**One action per selection.** For example, select story `7023000` and run **Verify & Install**. Misora checks that the story is still eligible, verifies every returned part and rebuilds the bundle. On success it writes `RedirectedResources/storydata_7023000.unity3d`, adds `- storydata_7023000 (Misora)` to the index once and refreshes the row to **Installed · Misora**. Running the action again skips it.

Use [Option A’s rebuild operation](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch/rebuild.py#L339-L461) with the explicit destination filename for each story and overwrite disabled. It rechecks the inputs internally. Process stories independently.

**Only exceptions need review.** Missing answers or hard errors block that story. Keep Option A’s explicit review of flagged results. A [technical pass](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch/verify.py#L670-L696) alone cannot establish translation quality. The proposed `verify_workpacks` preflight flags `verified_dialogue_count > 0` with `changed_dialogue_count == 0` for review. Metadata-only work remains eligible. This extra check costs a second verification on install. Soft flags still require reviewed codes and the matching `review_sha256` for one story. Hard errors have no override.

## Proposed implementation order

Build the complete local path first. Once one story survives a second run, ZIP and Web only have to move files. The dialog can then use the same operations as automation. Names and commands below are proposals.

### 1. Read-only list and launcher

Start with `scan` in `core/story_workflow.py`. Keep it independent of Tk. Let `story.bat` forward arguments and the exit code of `python -m core.story_workflow` from the project directory. Opening the launcher without arguments runs a scan. A CDN updater can call it after downloads finish.

Use the newest numeric folder containing `storydata2_assetmanifest` under `D:\CDN\manifests`. Show the selected path and allow overrides for the manifest, CDN, translation repo and local work folder. Derive the glossary at `docs/glossary/glossary.json` from that repo. Report missing inventory paths explicitly. If the translation folder, index or Global rules cannot be read, disable dispatch and installation to prevent duplicate work.

**Done when** a scan reads filenames and text only, writes nothing and distinguishes Global `0000011`, Manual `1419001`, completed but absent `5222000` and available `7023000` on the reference snapshot. A later scan picks up new IDs without resetting existing work.

### 2. Complete one story with Local Agent

```bat
story.bat scan
story.bat send 7023000 --via local
story.bat install 7023000
```

The operator runs the last command after the agent returns the answers. Accept multiple explicit IDs and process them serially. Use one local `<work>/<ID>/` per story, shared by CLI and Tools. Call `export_workpacks` on the selected source only. Follow [the exported manifests](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch/workpack.py#L790-L820) to find each bundle, prompt and expected response. The internal bundle ID can differ from the story ID.

Derive progress from those files on every scan. Keep the work folder outside the CDN and translation repo. Queued means prepared locally. It cannot prove delivery. Reopen the same instructions on repeat send. Report a broken pack separately. Recheck installed files, Global rules and the index before sending or installing. Only a `rebuilt` result may update the index. Return a per-story outcome and a nonzero exit code for failures or unresolved review.

**Done when** a temporary copy of the sample installs once into a scratch translation folder. Removing the test workpack and rescanning still shows Misora. Repeat install skips it. A missing part, invalid response or newly installed Manual or Global file prevents that story from writing anything. Other valid stories still finish.

### 3. Add ZIP and Web to the same commands

Use `send <ID> --via zip` with `install <ID> --zip result.zip`, or `send <ID> --via web` with `install <ID> --via web`. Import only expected story and part paths from the selected return. Reject duplicates and unexpected paths. Never unpack an archive directly into the game. Web fetches on demand, so offline scans show local progress only. A queued Web story can still run **Verify & Install** to collect its answer.

**Done when** the same sample answer works by all three routes in separate scratch destinations. An incomplete ZIP or unavailable Web repository leaves the pack reusable. Verify actual GitHub MCP access with a harmless sample before declaring Web ready.

### 4. Connect the Tools menu

Add **Story Translation…** beside [Batch Translate Story](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/ui/mixins/chrome.py#L372-L379). Keep the [existing document command](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/misora.py#L13430-L13435) intact. Open a parented `Toplevel` in `ui/dialogs/story_workflow.py` through `MisoraApp`. Run slow work off the Tk thread with captured selections. Update widgets on the UI thread.

Show counts and status filters above a single table with ID, status, origin and parts or missing file. Use **Refresh**, **Send** with the three choices, and **Verify & Install** with local, ZIP or Web input. Refresh affected rows and show problems next to their IDs.

**Done when** Tools opens without a document, a CLI assignment can finish in Tools and vice versa, and both views agree after restarting. Confirm playback separately using a known translated story before claiming in-game success.

**Rollback** can remove the menu and launcher independently. Reverting workflow code leaves the CDN, installed translations, index and local workpacks in place.
