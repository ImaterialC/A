# Phase 0 — Common Rules (Read by every AI)

Your task is **access and integrity verification only**. You are not being asked to solve the project yet.

Repository: https://github.com/ImaterialC/Misora-Reference  
Target: https://github.com/ImaterialC/Misora-Editor  
Current reset snapshot to check, not blindly trust: `39c8723a9baa60c927442b57db6c84b219af36c5`  
Primary source archive visible at reset: `Misora-Reference.rar`  
Supporting images: `references/assets/`

Rules:
1. First identify what access tools you actually have in this chat (GitHub browser/connector, upload, ZIP/RAR handling, shell, image reader, context limits). Do not infer capabilities from another product surface or account.
2. Read the repository tree and identify the current commit SHA. If it differs from the reference SHA above, report the actual one and use current main as the live snapshot.
3. Verify the RAR contents. Listing a file is not extraction. Opening the archive is not verifying its integrity. If you cannot test/extract RAR, say exactly so and stop pending a user-provided extracted copy or another allowed route.
4. Create a file-by-file access report. Use: `READABLE`, `PARTIALLY READABLE`, `PRESENT-BUT-UNREAD`, `UNREADABLE`, `MISSING`, `CORRUPT`, `NOT-EXTRACTED`, or `NOT-APPLICABLE`.
5. Check every required source file in the extracted tree. If the archive has many files, provide total counts and identify any not inspected due to tool/context limits. Never imply complete coverage from selected samples.
6. Open every supporting image that the platform lets you inspect. Report image paths and whether visual details are legible. If an image is not supplied or fails, say so.
7. Do not rename, move, delete, reformat, summarize source code as a research finding, diagnose bugs, propose features, or design architecture in Phase 0.
8. If critical evidence is inaccessible, list the precise path(s), reason, and the smallest thing the owner can provide to fix access. Then stop. No Phase 1 reasoning until the owner says Phase 0 is resolved.

Output in Bahasa Indonesia for the owner, with file/path statuses in a Markdown table. Do not make claims about the contents of a file you could not read. End with exactly one status: `PHASE 0 PASS`, `PHASE 0 PARTIAL — OWNER ACTION REQUIRED`, or `PHASE 0 BLOCKED`.
