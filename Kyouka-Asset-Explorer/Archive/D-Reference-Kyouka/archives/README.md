# Archives and Historical Records

## Source packages

Preserve original archives unchanged under `archives/source_packages/` only after the owner chooses to move/copy them there. Do not delete the existing root-level RAR as part of initial setup. Record hash and integrity results before moving or creating another copy.

## Debate archives

Closed raw transcripts and completed session bundles belong under `archives/debates/<session>/`. Preserve raw transcripts byte-for-byte. Add an index with date, participants, phase, source snapshot, and SHA-256 checksums.

## Safety

- Never archive `master.db`, raw copyrighted game asset bundles, decrypted game payloads, passwords, API keys, runtime configs, or personal data.
- Do not delete the only copy of any owner-supplied reference.
- Verify ZIP/7z/RAR integrity after creation and before removing any duplicate working copy.
- A hash proves byte identity, not license or correctness.
