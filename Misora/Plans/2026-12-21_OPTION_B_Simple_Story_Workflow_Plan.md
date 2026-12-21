# Option B — Simple story translation workflow

After a CDN update, open one story list in Misora or from the command line. See which stories need work, send them to a worker, then verify and install the results locally.

## In scope

- Open the same workflow from Misora’s **Tools** menu or a standalone CLI with a Windows `.bat` launcher for automation.
- On open, find local story bundles using the CDN manifest and files on disk. Compare them with translations in the game. Show **Installed** with **Global (Crunchyroll)** or **Manual** as the source, **Ready to install**, and **Untranslated / queued**.
- Send selected stories through **Web via GitHub MCP**, **ZIP**, or **Local Agent**. Borrow only these three choices from [Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/fd42204a1cd050272c248fc359a1a9f073b50d4f). Keep one worker format and avoid separate protocols and ledgers.
- Return through **Local Agent** or **Tools** to verify the worker’s response, resolve review findings, install the translation and refresh the list.

## What Option A already provides

[Misora at 55c5174](https://github.com/ImaterialC/Misora-Editor/tree/55c5174db5169f1f5e5d0846c23a511071d5bba8/core/story_batch) provides extraction, workpack export, verification and rebuild. Reuse GLOSS-02 and these operations for every route. Under [DEC-27 and DEC-29](https://github.com/ImaterialC/Misora-Editor/blob/55c5174db5169f1f5e5d0846c23a511071d5bba8/docs/project/DECISIONS.md#L34-L36), the editor’s interactive glossary session stays in memory. Batch workpacks stay local and rebuilds recheck live inputs before writing a separate output. The original CDN bundle stays untouched.

## Open questions

- Which folder establishes **Installed**? If a translated bundle exists in the PriconneRe-TL checkout but is missing from the active game, what should the list show?
- How should the list handle a missing or conflicting Global marker, or a story whose CDN source has changed?
- What confirms **Ready to install** after a worker returns a translation, and when may an existing translation be replaced?
- Which files may leave the machine for Web and ZIP, and where should the Web worker return its result?
