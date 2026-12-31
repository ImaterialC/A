# Source Map — To Be Completed in Phase 0

This is an empty evidence map. Do not invent file paths or contents. Populate it from the actual current Git trees and tested archive extraction.

| Source ID | Original path | Program/component | Version/history | Purpose | Format/data paths | Dependencies | Tests | SHA-256 | Status | Reuse hypothesis |
|---|---|---|---|---|---|---|---|---|---|---|
| SRC-001 | `Misora-Reference.rar` | Unknown until extracted | Unknown | Source package | RAR | Archive tool | Integrity test pending | Pending | NOT VERIFIED | UNKNOWN |
| SRC-IMG-001 | `references/assets/` | Supporting images | Owner-provided | UI/data reference | PNG/JPG | Image reader | Visual review pending | Pending | PRESENT | Use as visual evidence only after opening |

## Required archive catalog fields

For every extracted program/folder, record:
- Original archive path and extracted path.
- Apparent program name, actual entry point(s), and what the code really does.
- Related `.py`, `.bat`, manifests, data fixtures, README, LICENSE, requirements, tests, and configuration.
- References to external command-line tools and relative-path assumptions.
- Input/output file formats and binary schemas.
- Git/source history clues, version labels, and dependency versions.
- File count, size, SHA-256, duplicate matches, and duplicate group IDs.
- Which modules differ between apparent copies; do not label a fork duplicate from its folder name.
- Reuse decision: candidate, reference-only, obsolete, unsafe, or unknown (owner approval required for archival/removal).
