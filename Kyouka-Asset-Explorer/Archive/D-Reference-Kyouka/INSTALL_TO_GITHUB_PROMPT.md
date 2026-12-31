# Antigravity Prompt — Install the New Misora-Reference Workspace

**Use Plan mode first.** The user wants the cleaned Misora-Reference workspace scaffold copied into their existing local Git checkout. This task is limited to repository documentation, folder creation, and inventory setup. Do not implement Misora Editor or Datamine code.

## Inputs

The user has extracted `Misora-Reference-Starter-Kit.zip`. Its root contains `README.md`, `PROJECT_MANDATE.md`, `WORKFLOW_PHASES.md`, `AGENTS.md`, and the rest of the new scaffold. The current repository also contains owner-provided assets, including `Misora-Reference.rar` and `references/assets/` images.

## Preflight

1. Verify the Git root is the local `Misora-Reference` checkout, not `Misora-Editor`.
2. Report branch, HEAD SHA, `git status --short`, and the current top-level tree.
3. Confirm the user-provided starter-kit folder path. Do not assume it.
4. If unexplained working-tree changes exist, stop and show them. Do not overwrite them.
5. Never run `git clean`, `git reset --hard`, destructive checkout/restore, or broad deletion.

## Install

1. Copy the entire contents of `Misora-Reference-Starter-Kit/` into the root of the existing `Misora-Reference` checkout, preserving all relative paths.
2. Create folders as needed. If a target path already exists, do not replace it automatically: compare it, preserve the existing copy, and report the conflict for owner review.
3. Do not copy `PACK_MANIFEST.json` into a user data folder; it may be kept at repository root as kit integrity evidence.
4. Preserve `.gitignore`, `.gitattributes`, `Misora-Reference.rar`, and every existing image exactly as they are. Do not move or rename the RAR or images.
5. Do not create a guessed inventory of archive contents. The RAR must be tested and extracted into a new staging folder only during the separate Phase 0 inventory task.
6. Do not add `master.db`, raw Unity bundles, decrypted game data, secrets, or personal files.

## Verification

- Run `git diff --check`.
- Confirm all expected scaffold files exist.
- Confirm original RAR and image paths still exist and their sizes/hashes have not changed.
- Show `git status --short`, `git diff --stat`, and a list of added files.
- Do not commit or push unless the owner separately authorizes it.
- Stop after installation. Do not begin Phase 0 archive extraction automatically; first present the installation report to the owner.

## Completion report

Respond in Bahasa Indonesia. Identify any conflicts or missing files. State clearly that the original archive contents remain unverified until Phase 0 is completed.
