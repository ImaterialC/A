# Antigravity Prompt — Initialize the Fresh Misora-Reference Workspace

**Mode:** Plan first, then execute only the approved Reference-repository setup.  
**Target:** `D:\Reference\Misora-Reference` (verify actual path; do not assume).  
**Do not touch:** `D:\Misora-Editor` source files.

## Mission

Initialize this clean research/council workspace from the checked-out scaffold. Preserve the owner's existing `Misora-Reference.rar` and all files under `references/assets/`. Do not implement the Datamine plugin.

## Preflight

1. Print Git root, branch, HEAD SHA, `git status --short`, and top-level tree.
2. Confirm the workspace is `Misora-Reference`, not `Misora-Editor`.
3. Stop on unexplained local modifications; do not overwrite them.
4. List available archive tools (`7z`, WinRAR, `unrar`, or equivalent) without installing anything.
5. Test/list `Misora-Reference.rar`. If no compatible tool exists or the archive fails integrity checks, stop and tell the owner precisely. Do not claim Phase 0 passed.

## Safe inventory

If an archive tool is available and the archive passes its test:

1. Extract to a new staging folder such as `references/extracted/2026-11-23/` only if that path does not already exist. If it exists, choose a new timestamped sibling; never overwrite.
2. Preserve the archive's internal paths and names exactly.
3. Produce a path-sorted inventory with file count, total bytes, extension, SHA-256, and file type.
4. Detect byte-identical files by SHA-256. Report duplicate groups, but do not delete, rename, merge, or move them.
5. Record likely Python entry points, BAT launchers, requirements, manifests, config, README/docs, tests, and external tools. Do not yet decide what to archive.
6. Open/check the six existing images and make a short factual description of visible content without guessing unseen details.
7. Update `REFERENCE_INVENTORY.md` and `active_sessions/datamine_text_mv/01_SOURCE_MAP.md` with verified facts only. Save detailed inventory under `references/`.

## Workspace setup

Create only missing folders listed in `README.md` (for example `active_sessions/datamine_text_mv/outputs/`, `archives/debates/`, `archives/source_packages/`). Do not move the original RAR. Do not reorganize source files until the source catalog and an owner-approved archive map exist.

## Forbidden actions

- No `git clean`, `git reset --hard`, broad `git checkout` or destructive restore.
- No source file renaming, source folder renaming, archive deletion, de-duplication deletion, or permanent archival moves.
- No `master.db`, raw game payload, decrypted bundle, or secret copied into the repository.
- No changes to Misora Editor.
- No commit or push unless the owner explicitly requests it.

## Verification and stop

Run `git diff --check`; show status, changed-file list, and exact archive test output. Report which requirements were blocked. Stop before Phase 1. Return in Bahasa Indonesia. Do not invent test results or claim all files are accessible if any are not.
