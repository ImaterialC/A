# Kyouka Asset Explorer rebuild design

**Source:** Claude  
**Date:** 11/30/2026, 8:07:04 AM  
**Link:** [https://claude.ai/chat/614fdd2e-ea60-4226-aaa4-63f6dfeeb8f0](https://claude.ai/chat/614fdd2e-ea60-4226-aaa4-63f6dfeeb8f0)  
**Model:** claude-sonnet-5-5  
**Method:** API  

## Prompt:
You are invited to participate in rebuilding a program called Kyouka Asset Explorer (https://github.com/ImaterialC/Kyouka-Asset-Explorer). This program is designed for datamining assets from the game *Princess Connect! Re: Dive* (Priconne) and is an indirect adaptation of https://github.com/ImaterialC/PriconneAssetExtractor.

Draft designs for various approaches are currently being gathered and discussed to reach a consensus.
https://github.com/ImaterialC/Kyouka-Reference
Your role will include identifying potential gaps, as well as providing opinions and critiques regarding the proposed designs under consideration.

## Response:
I'll start by reading the three repositories.

The reference repo has drafts from ChatGPT, Claude, Gemini, and Qwen across several rounds. I'll read the two code repos first, then the drafts.

Now the original extractor and the draft designs.

I have the context for both codebases. Now the draft designs themselves, starting with the Claude and latest-round drafts.

Web fetch is rate-limited, so I'll try the GitHub connector for the draft files.

The connector's read tool is available, so I'll read the drafts through it.

That worked. Reading the remaining eight drafts in parallel.

I've reviewed this as an outside reader, with two limits. I read the three repo front pages and eight of the ten drafts in Kyouka-Reference. I did not open R1Gemini or R1Qwen, any `.py` source, or any live endpoint. Facts the drafts attribute to source code, such as the 2-hash manifest layout, UnityPy 1.25 and Unity 6, are secondhand for me.

## Where I agree (don't reopen)

I'd lock these:
- Datamine-only scope.
- Bundle-level delta with an acknowledged baseline.
- Provenance tags and "never fabricate a label".
- `master.db` opened read-only and immutable.
- Independent CDN and DB updates.
- Python + PySide6 + UnityPy, with one runtime only.
- The resolver verification gate (A1).

## Gaps

**1. The drafts overlook your own prior art.** They audit Kyouka and the `priconne-asset-extractor` fork, but barely mention PriconneAssetExtractor's `NewDataMiner`. Its README describes:
- an indexer over 49 manifests and 113,000+ assets;
- a resumable chunked downloader;
- a HEAD-based DB update checker with `quick_check` and atomic swap;
- `resource_cross_ref`, which already tags mappings as Confirmed, Possible, Unresolved or Not Present.

That is most of the Gemini R3 / KAE-REVIEW-004 resolver design, including "DB Reference Only". The drafts also call the roboninon update protocol unknown, yet this module appears to already probe it. Phase 0 should read `db_updater.py` and `resource_cross_ref.py` before building new ones.

**2. The resolver path templates conflict.** The drafts' example rule is `a/storydata_storydata_<id>.unity3d`, matching Kyouka's README. PriconneAssetExtractor's README says `a/storydata_<story_id>.unity3d`. One may be stale, or they may come from different manifests. Templates should be derived from the live manifest, not hardcoded.

**3. Cutting remote content search is too broad.** C4.5 is right for the whole CDN, but not for the text subset. A story bundle in the README is about 7 KB, so downloading all `storydata` and `movie_subtitle` bundles may be small. The most-wanted translator query is "which bundle contains this on-screen line?" and `master.db` mostly holds titles, not dialogue. I'd make a "Build text index" preset a first-class P1 job. Measure the total size in Phase 0 before deciding.

**4. Delta storage has internal inconsistencies:**
- The drafts specify both full snapshots and `first_seen`/`last_seen` columns. A single interval table `(pool, path, md5, size, first_seen, last_seen)` makes any two-version delta a plain query, and the baseline is just a version pointer.
- `first_seen` is only verifiable from the first sync onward. Everything in the initial snapshot gets that version, so label it "first observed here".
- A path-keyed raw store plus "never overwrite originals" collides when a bundle is MODIFIED. Either keep the old file by md5 or drop the rule for updates.
- A Unity or compression change can mark thousands of bundles MODIFIED at once, as plausibly happened in the Unity 6 migration. Add a "mass change" warning.
- A cheap fix for false MODIFIED: store a fingerprint of the extracted payload, so "bundle changed, text identical" can be demoted.

**5. The Misora handoff is undefined.** "Raw bundle is the handoff unit" doesn't say where files go or how they're named. PriconneAssetExtractor already had `input/<id>.unity3d` and four naming strategies. Specify the target folder and filename rule, or Kyouka's output won't line up with Misora's input.

**6. Cutting master.db export and re-inject needs an owner answer.** Kyouka's headline features today are CSV and JSON export plus re-injection, covering tables like `unit_comments` and `skill_data`. If Misora only handles bundles, someone must own `master.db` text translation. If it's another tool, say so explicitly.

**7. Concurrency is only half specified.** The drafts cover threads for downloads and a single SQLite writer. They don't say where extraction runs. Texture decoding is CPU-heavy, and a bad bundle in a native decoder can take down the GUI process. I'd run extraction in a `ProcessPoolExecutor`, but frozen Windows builds need `freeze_support` and spawn handled carefully. Gemini's note that PAE added a switch to disable multiprocessing points at the same pain.

**8. Tree and label consistency:**
- The wireframe shows Main, Bond and Event folders, but R1.6 says structure comes only from filenames. Those folders need DB-assisted classification. Either call them "smart views" or keep the tree coarse.
- The `immutable=1` setting means the DB connection must be closed before the atomic swap (Windows won't rename over an open file) and reopened afterward.
- The exit criterion should include a labeling-coverage figure per prefix, not just one search path working.

**9. Smaller items:**
- Story round-trip tests can't run in CI if no real assets may be committed. Plan local golden tests with an explicit skip report, plus synthetic fixtures.
- PySide6 is LGPL, so use onedir packaging rather than one-file.
- PriconneAssetExtractor says Python 3.15 breaks lz4 wheels, so pin the interpreter range.
- Verify in Phase 0 that the manifest hash equals the MD5 of the downloaded bytes in all three pools, since the cache and verification depend on it.
- Content-addressed cache dedup is mostly redundant with an inventory lookup, unless you keep old versions per point 4.

## Process caveat

The "consensus" is thinner than it looks. R2Qwen and R3Qwen carry ChatGPT authorship headers (KAE-SIMPLIFY-003 and KAE-REVIEW-004), so a lot of the agreement is ChatGPT reviewing ChatGPT plus Gemini. The housekeeping note in R3Qwen describes label swaps that don't match what I see now. Claude's R1 was written before the "not a translation tool" and "stack-agnostic" corrections and was rejected partly on stale scope. A fresh independent pass from Claude and Qwen against the post-pivot spec would be worth more than another round from the same voices.

Do you want me to write points 1–8 as amendments in the A/G format used in KAE-REVIEW-004, so they can go straight into the KAE-UNIFY-004 lock?

