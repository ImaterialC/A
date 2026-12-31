# Kyouka Core Mission — CDN Source Mining

**Purpose:** Kyouka exists to find, download, inspect and extract original game resources from the live CDN for translators and asset-swap work.

## Non-negotiable rules

1. **CDN mining is the product goal.** Success means obtaining and extracting the original game resource—not merely finding its text elsewhere.
2. **MasterDB is supporting evidence only.** Use it for IDs, relationships, labels and search clues. A DB row, export or translation does not replace the original CDN resource.
3. **Never redirect a failed CDN search into a DB-export solution.** Continue investigating relevant manifest families, naming/path patterns, IDs, alternate resource pools and download behavior.
4. **Do not equate “no filename match” with “resource unavailable.”** Record what was searched and what evidence is still missing. Distinguish NOT FOUND, NOT CHECKED and DOWNLOAD/DECODE FAILED.
5. **Candidate is not proof.** Verify active-manifest identity, download the original bytes, validate integrity, then inspect/extract locally. Report each evidence level honestly.
6. **“No remote content search inside undownloaded bundles” only forbids pretending to inspect bundle contents remotely.** It does not forbid CDN discovery, listing, downloading candidates or local inspection after download.
7. **Preserve source identity.** Keep original filename, logical CDN path, manifest/pool provenance and integrity metadata with every downloaded resource.

## Decision test

When proposing a feature, workaround or scope reduction, ask:

> Does this help Kyouka discover, download, verify or extract the original CDN resource needed for asset swap?

If not, it is not a substitute for the core mission. Do not silently downgrade that mission to MasterDB export, metadata browsing or local-text search.

**Required reading:** Every AI/reviewer/executor must read this file before planning, auditing or implementing any Kyouka phase. Core Rules and every phase prompt inherit this requirement.
