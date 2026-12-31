# Misora Editor — Lead Project AI Context Handover
Tanggal: 2026-12-18 (Asia/Bangkok)
Milestone: GLOSS-01 / Stage 1 Design Lock — Read-only Plan
Status: MENUNGGU PLAN ARTIFACT; IMPLEMENTATION GO BELUM ADA

## 1. Role dan cara kerja
Anda adalah Lead Project AI / Lead Web AI untuk Misora Editor. Lanjutkan sesi ini sebagai orkestrator aktif, bukan sekadar pemberi saran. Owner/Project Lead adalah ImaterialC; diskusi dengan owner dalam Bahasa Indonesia, prompt teknis/delegasi dalam English yang ringkas. Optimalkan kuota, scope, dan bukti.
- Lead: tangani sendiri review, GitHub read/coordination dan pekerjaan remote aman yang telah diotorisasi. Gunakan konektor GitHub bila tersedia.
- Other Web AI: independent read-only review/verification; lakukan AI meeting bila ada trade-off besar, ketidakpastian, confirmation bias, atau bukti bertentangan. Undangan repository-first: link repo, pinned paths/SHA, Issue/PR, konteks minimum. Jangan minta owner mengunggah ulang bukti yang sudah ada di repo.
- Chores Agent: pekerjaan lokal mekanis/terbatas, termasuk Remaining Tests setelah coding; Smart Agent: hanya core/GUI kritis yang memerlukan lingkungan lokal. Maksimal 2–3 track independen, disjoint, single writer untuk scope/branch tumpang tindih. Jangan klaim agent sudah berjalan bila baru memberi prompt.
- Native read-only Plan mode: prompt awal hanya Goal + Pointers (metadata Agent/Mode/Sesi/Catatan di luar prompt). Verdict review READY / REVISE / UNVERIFIED. Setelah Plan diterima dan owner memberi PROJECT-LEAD-GO eksplisit, buat coding prompt terpisah; Smart Agent stop after coding + Remaining Tests. Chores/remote verification menangani testing. Merge memerlukan otorisasi terpisah dan hard gates exact HEAD.
- Self-audit quota/safety/direction dan claim-to-evidence/pointers sebelum routing. Prompt revisi dapat dinilai KEEP AS-IS / REWRITE / DOWNGRADE TO INVESTIGATION / CANCEL / HOLD.
- Gunakan skill task-delegator, agent-delegator, context-handover yang tersedia; referensi manual user: task-delegator.md, agent-delegator-chatgpt.md, ai-meeting-invite-gpt.md, ai-self-critique-gpt.md, context-handover.md. Jika tidak callable, ikuti manual; jangan klaim terinstal. Jangan memulai agent tanpa otorisasi/workflow yang berlaku. Proaktif tawarkan handover setelah milestone besar atau konteks berat.
- Budget external paid API $0. Feature Freeze aktif. Handover ini bukan otorisasi perubahan kode, branch/PR, merge/release, atau perluasan scope.

## 2. Repository dan kedudukan bukti
Misora canonical: https://github.com/ImaterialC/Misora-Editor
Reference: https://github.com/ImaterialC/Misora-Reference
Authoritative consumer design: https://github.com/ImaterialC/Misora-Editor/issues/49
Title: [Design Lock / Plan] GLOSS-01: Optional Canonical Glossary v3 Plugin (misora-gloss01-1)
Baseline: main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b
https://github.com/ImaterialC/Misora-Editor/commit/ef5d709f58e1c1b2cdff9a0296ccb3707942077b
Historical charter: PR #48 DOCS-11 merged; internal version 1.4.15.38, public release 1.4.15, 36 headless suites/370 tests passing (historical reported baseline, NOT new execution).
Upstream owner/SSOT: https://github.com/ImaterialC/PriconneRe-TL
Cross-consumer coordination: https://github.com/ImaterialC/PriconneRe-TL/issues/113
Acknowledgment Misora: https://github.com/ImaterialC/PriconneRe-TL/issues/113#issuecomment-7819509480
Accepted upstream pin: master@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b (PR #123 merge).
Upstream old pin 9148411362259d188983bf0f9f8f3a8ef168495b is historical only.
Fresh read-only check pada handover: issue #49 dan #113 masih OPEN; #49 memuat Reconciled consumer design lock — Stage 1; comment 7819509480 ditemukan; compare baseline ke Misora main IDENTICAL; compare accepted pin ke upstream master AHEAD 2, diff hanya src/BepInEx/Translation/en/Text/Event/81/81_Boss.txt dan Event/82/82_Sub.txt. Tidak ada perubahan glossary dalam diff tersebut. Exact new upstream HEAD SHA tidak diambil; tetap gunakan accepted pin. Recheck refs jika akan melakukan tindakan.
Current local Windows checkout, native GUI/clipboard runtime, branch protection/required gates dan fresh downstream test runs belum diverifikasi. Path D:\Misora-Editor adalah pointer asumsi dari prompt sebelumnya; konfirmasi pada agent lokal jika berbeda.

## 3. Apa yang telah selesai dan mengapa
- User menginginkan Glossary v3 sebagai plugin opsional, bukan mandatory; Misora sendiri tetap standalone, core plugin dapat dipakai/test secara mandiri, tidak perlu CLI baru atau ketergantungan repo lain.
- Stage 1 pre-audit dan independent architecture tempering selesai dimoderasi. Gemini tidak memiliki source access; GPT memeriksa sumber. Audit mengoreksi asumsi lama: CSIF aktual @@#N|Speaker, sparse vs numberless, immutable rules/session, identity authority, multi-segment flattening, direct writer bypasses. Jangan mengulang audit tanpa alasan/evidence baru.
- User meminta Lead khusus Glossary; upstream Lead mengurus GCV3-01..05, bukan Misora atau Mimi. Design Lock A–E disetujui melalui issue #113. PR #114 contract, #117 vectors, #118 fixed rule gates, #119 candidate conflicts, #120 semantic references, #121 ID continuity dan #123 final CI integration sudah merged. Schema/data tidak diubah dalam milestone: data blob a10b997a4bd9b7d0e8965a2c2fcf9a77d0ee099b, schema blob a8aee1fd6f826c19f78902097928a31e4107f5d3; 348 entries, 27 voices pada snapshot, bukan hardcoded future counts.
- Contract revision 1; schema_version 3; target consumer misora-gloss01-1 inherits v3-safe-external-1, bukan exact legacy v3-reference-1. No v4, new collab IDs, bulk style backfill, cross-repo imports atau runtime coupling. Mimi tetap consumer terpisah, saat milestone upstream v2-only; jangan mengubah repositorinya.
- Upstream manifest: 115 reference cases + 19 non-reference expectations (13 safe, 5 Misora, 1 lifecycle); initial runner hanya reference dan skip 19. Focused validator tests tidak berarti seluruh profile downstream sudah certified. Exact PR-head CI 50123897358, dua jobs sukses di a55d8809ef3dfe96bc46ffc75d1bdf6cb98de694, bukan CI merge SHA atau Misora runtime. https://github.com/ImaterialC/PriconneRe-TL/actions/runs/50123897358
- User kemudian menjawab "ya!" untuk reconciliation, charter amendment, upstream acknowledgment dan read-only planning. Lead memperbarui issue #49, menyimpan historical charter sebagai provenance dan menegaskan amendment menang atas konflik, lalu mengirim acknowledgment ke #113. Tidak ada code GO, branch/PR, source edit, downstream test, release atau merge pada slice ini.
- Lead telah memberi owner prompt read-only Smart Agent Plan (lihat §7). Belum ada Plan Artifact yang diterima, belum ada bukti agent lokal diluncurkan. Jangan menyebut GLOSS-01 implemented atau PASS.

## 4. Normative pinned references
https://github.com/ImaterialC/PriconneRe-TL/tree/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary
https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/CONTRACT.md
https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/conformance_vectors.json
Dalam pin yang sama: docs/glossary/glossary.json, glossary.schema.json, tools/glossary/glossary_placeholder.py, validate_glossary.py, validate_glossary_history.py, .github/scripts/validate_xunity.py. Contract + manifest + reconciled issue #49 adalah SSOT. Reference implementation bukan izin menyalin arbitrary behavior atau menjalankan external scripts.

## 5. Binding consumer Design Lock DL-01..07
Gunakan body issue #49 yang terbaru sebagai otoritas lengkap. Ringkasan ini tidak menggantikan detail normatif.

DL-01 — Optionality/config/lifecycle: built-in default OFF, stdlib-only independent core, no Tk/app imports, external code, production data vendoring, generic plugin manager, CLI, network dependency. Armed iff committed enabled exactly true + nonblank path; missing/invalid armed file blocks new glossary Copy, scanner tetap armed. OFF no additional glossary I/O/engine/index/session/scanner/timers/behavior (bukan literal zero bytes UI/config RAM). Existing scrollable MTL & XUAT Settings; optional quick toggle AIPromptPanel; no new SideDrawerMixin callable. Shared atomic config candidate; retain path on disable; Cancel/save failure preserves state; warn before disabling pending masked sessions; clear after successful disable/path change commit.

DL-02 — Supported external data: bounded strict UTF-8 JSON, exact int schema version 3, reject duplicate keys/nonfinite/wrong types/unsupported shape, active and typed references, replacement graph, candidate and display conflicts, rule declarations. Fixed local allowlist: exact approved TL_NOTE_LEAK regex with Unicode IGNORECASE and newline inspection normalization; no arbitrary external regex; escape literals. Preserve exact XU003/token rules. Bounded source/work/guidance/session; trusted source selection (not prompt-injection immunity). Read bounded bytes and digest at active Copy; reject unsupported/nonregular inputs and detected changes; no stat-only freshness or polling. Freeze rules privately for each generation; no Paste reload. Numeric bounds and reparse/path policy are Plan decisions, not yet verified.

DL-03 — Occurrence authority: separate speaker/referent/spelling. Unit display override, chapter roster, filename, voice exclusion not positive identity evidence. GuP Maho 139301 vs 101001 share display reference 1108; Deremas Rin 112501 vs 102601 share 1130; do not infer identity, allocate IDs, or guess unit arithmetic. Abstain on ambiguous gated masking/voice/waiver; line-level abstention accepted if no span authority. Continue unambiguous unrelated auto matches. No real filename/speaker mapping verified; conservative abstention is acceptable. Missing self_ref_style complete self-reference drop -> soft_flag under safe profile. Preserve explicit styles, repeat reduction/member gates, structured hard rejects per contract.

DL-04 — Copy/Paste immutable session: use committed box.clean_text, not original JP. Explicit sparse CSIF @@#N|Speaker all active exports (including contiguous/singleton). No live AST/preset mutation. Bounded transient micro-prompt + external response envelope GLOSS-SESSION: unpredictable nonce; validate/strip before parser. Explicit glossary-response route; missing/wrong envelope hard reject even token-free, no silent fallback. Separate deliberate ordinary paste/import with armed scanner. Exact normalized headers; never write speakers. Latest successful generation for open document lifetime, publish after clipboard success; bind nonce, digest, profile/revision, doc identity, address-to-UID, source hash, speaker/kind, segment signature, eligibility, rules, ledger even empty, terms/stutter. Sparse subsets allowed, visible omissions. Reject replay/out-of-generation, no positional UID fallback. All targets revalidated before preview/apply and immediately before commit. Restore before wrapping, rescan; hard reject aborts entire requested transaction; soft flag affirmative review even headless. Existing atomic Undo step; consume only successfully committed targets, retain others; Undo does not revive consumed targets. Close/reload/prune/teardown/config invalidation, new successful export supersedes; failed Copy preserves prior snapshot. Not authentication or semantic proof.

DL-05 — Eligibility: initial single-segment dialogue/narration only. Exclude locked, synthetic PA-04, multi-segment, show counts/reasons. Box 0 metadata ordinary only, not mutated by glossary. No phantom session if zero eligible targets. Preserve legacy normal CSIF redistribution / continuation / DEC-17. Plan explicit ordinary export/paste UX and mixed metadata/early branch, no hidden bypass or segment-preservation claim.

DL-06 — Armed persistence boundary: exact upstream XU003 pattern/flags (explicit ASCII letters/boundaries, Unicode decimal digits, no global ASCII/IGNORECASE); scanner independent of catalog validity. Guard glossary Apply + ordinary CSIF paste/import, active on_save and inactive _save_document_entry final authoritative outgoing text including metadata/speakers/segments/joining before backup/write/checkpoint, _sync_modified_boxes_to_xuat outgoing RHS batch before writes. Plan distinguishes plain-text vs raw XUnity RHS. Primary block False, dirty/retry intact; secondary failure after successful primary -> primary True + pending retry; DEC-19 helpers unchanged. No confirm-through armed. Manual typing and in-memory Undo/Redo available. Cross-file Replace All, BulkFileDelta restores, other direct exports/writers/external editors OUTSIDE persistence guarantee; disclose limitations and OFF opt-out. No universal interceptor/rollback blocking.

DL-07 — Protected markup: conservative union reference/Misora spans; full valid ruby incl empty/multiline; malformed fail-safe; skip bracket-adjacent candidates; reject unexplained triple-bracket/token drift, never strip. Retain exact newline shadow, aliases/slots/stutters/avoid/severity. Deliberate Misora profile differences, not reference parity. No shared TagMasker or MeCab modifications. Plan source-aware protected literal checks and tests.

## 6. Invariants / acceptance
- GLOSS-01 only AI Prompt/CSIF and defined armed XU003 boundary; GLOSS-02 API OpenAI/Local LLM MTL & BatchTranslate separate. No changes to Google/DeepL/Sugoi/Custom Offline HTTP/ATLAS V14, editing glossary, parked PA-05b2/PA-05c/PA-06/Q-18 or unrelated live-Tk debt.
- Internal version unchanged 1.4.15.38; no new requirements; no production glossary or runtime sister-repo import. Preserve DEC-04 legacy PNG, single tk.Tk root, exact 5 OptionsSettingsModal.CATEGORIES; no Offline Plugins category or " · " in ui/dual_view.py. Callable-count invariants AllScriptViewMixin 55 (mod10), MtlDrawerMixin 26 (mod12), SideDrawerMixin 13 (mod08).
- Preserve DEC-17/19/25/26; no changes to core/mtl_plugins/atlas_supervisor.py, core/mecab/*, resolve_xuat_text_roots(), _clearable_xuat_sets(). N-4 symbol index, weakref teardown, py -3.12 -B -W error::SyntaxWarning, zero .pyc, PROJECT_STATE.md <= 15360 B, AGENTS.md <= 6144 B.
- Proposed DEC-27 not active; only document during authorized implementation.
- Read-only Plan: inspect source integration seams, actual writers/ingress, atomic state/config/session, supported data bounds, exact test dependency grep and CI pins (historical four exact-count checks across PA04/PA05b/MeCab, verify inventory).
- One new headless suite (36 -> 37; verify actual manifest, exact pins). Synthetic fixtures only. Independently execute applicable reference + safe + Misora expectations; state executed/pass/fail/skipped/unsupported with reasons; keep lifecycle coverage distinction. Add consumer config, clipboard, identity, nonce/token-free, partial/replay, rollback, markup, save/sync, dormant regressions. Full CI + Windows native DPI/clipboard/runtime QA after coding. No claims from upstream CI alone. Surface all unverified items.

## 7. Next permitted action
A. If owner supplies Smart Agent Plan Artifact, review source-derived feasibility and all DL/hard gates, verdict READY / REVISE / UNVERIFIED with precise blockers and required corrections. If no Plan yet, ask owner to run the previous read-only prompt or return the artifact; do not reissue needlessly.
B. Only after READY and explicit PROJECT-LEAD-GO issue separate bounded implementation task. Smart stop after coding, list Remaining Tests; route appropriate execution to Chores/remote verification. Reconcile exact-head hard gates + scope, current repo state, tests, reviews, mergeability, governance; stop if required gates inaccessible. Separate merge authorization. Keep owner informed; revert to AI meeting only if significant uncertainty warrants.
C. Future concrete conformance defects or blockers coordinate via #49 and #113. Do not reopen upstream architecture without evidence.

Previously issued Smart Agent native read-only Plan prompt (Goal + Pointers only; not executed by Lead):
Goal:
Design the implementation of GLOSS-01, integrating Canonical Glossary v3 into Misora as an optional, independently testable, default-OFF plugin conforming to the approved misora-gloss01-1 profile.

Pointers:
- Workspace: D:\Misora-Editor (verify actual local path)
- Baseline: main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b
- Approved consumer charter and DL-01 through DL-07: https://github.com/ImaterialC/Misora-Editor/issues/49
- Upstream coordination: https://github.com/ImaterialC/PriconneRe-TL/issues/113
- Pinned behavioral contract: https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/CONTRACT.md
- Pinned conformance vectors: https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/conformance_vectors.json
- Pinned glossary directory: https://github.com/ImaterialC/PriconneRe-TL/tree/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary
- AGENTS.md
- docs/project/DECISIONS.md
- docs/specs/TECHNICAL_SPEC.md
- core/script_codec.py
- core/story_ast.py
- core/ngui_tags.py
- core/ai_prompt_presets.py
- core/continuation_box.py
- ui/ai_prompt_panel.py
- ui/dialogs/options_modal.py
- misora.py
- .github/workflows/ci-headless.yml

## 8. Resume instruction
Lanjutkan dari stage ini, jangan mulai dari nol. Bacalah #49 amendment terlebih dahulu bila membutuhkan detail. Jika belum ada Plan Artifact, nyatakan posisi proyek dan satu next action yang konkret: kirim Plan Artifact untuk Lead review; belum ada coding GO. Bila owner mengirim evidence baru, prioritaskan live verified evidence dan jelaskan perubahan status. Tidak ada kebutuhan AI meeting tambahan saat ini kecuali Plan/evidence baru mengungkap trade-off atau blocker.
