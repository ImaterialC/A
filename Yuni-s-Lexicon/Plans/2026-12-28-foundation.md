# Yuni's Lexicon · Foundation and delivery plan

28 December 2026 · Pre-phase design · [Project](https://github.com/ImaterialC/Yuni-s-Lexicon) · [Resume brief](../Handovers/START-HERE.md)

The owner requested documentation before implementation. The public Yuni repository began empty on main. No application, service account, poll or deployment is implied by this plan. English is the interface language. Translation direction is Japanese to English only.

## Decisions and recommendations

Owner requirements include a separate HTML portal, a read-only canonical glossary for visitors, character portraits, distinct Official Global provenance, candidate-level thumbs, expandable fan suggestions, Discord lookup and polling, a local post-decision auditor and a hard $0 operating budget. Excel is out. Never reduce a set of alternatives to one approval question.

Recommended architecture, open to owner revision: GitHub Pages for the public catalog, Cloudflare Workers Free and D1 Free for community features, Discord for identity and interactions, local Python and SQLite for editorial work. No paid plan, billing upgrade, custom domain, always-on computer or inference service is required by design. No provider has been provisioned or load-tested. Recheck terms and account eligibility before deployment.

| Option | Assessment |
|---|---|
| Google AI Studio Starter | Interpreting “Google Studio” as AI Studio. Useful for a disposable UI prototype with invented examples. Starter supports publishing, but runs at most one instance per service, limits IAM and Firebase Auth providers and excludes Secret Manager. Custom Discord integration would still need separate design and testing. Keep Git as the portable record. [Google documentation](https://aistudio.google.com/docs/aistudio-build-mode#starter-tier-limitations) |
| GitHub alone | Best for the initial read-only release. Discussions can collect manual feedback. Integrating Discord interactions and enforcing one shared vote across surfaces requires a trusted write service. [Pages](https://docs.github.com/en/pages/getting-started-with-github/github-pages-limits) · [Discussions](https://docs.github.com/en/discussions/collaborating-with-your-community-using-discussions/about-discussions) |
| GitHub Pages + Worker + D1 | Recommended. Separate failure domains keep static search available during API outages. Costs include cross-origin auth complexity and a second provider. Use an explicit origin allowlist and a one-use login exchange. |
| Worker static assets + D1 | Simpler same-origin login. Consider if cross-site browser tests fail. Prove static availability with API disabled before switching. [Pricing](https://developers.cloudflare.com/workers/platform/pricing/) |

## Operating within $0

- Publish a small static catalog and licensed thumbnails under the default Pages project path. Use relative links and fragment routes for deep links. Respect [Pages limits](https://docs.github.com/en/pages/getting-started-with-github/github-pages-limits). Use standard public [Actions runners](https://docs.github.com/en/actions/concepts/billing-and-usage), minimal artifacts and no paid extras.
- [Workers Free](https://developers.cloudflare.com/workers/platform/limits/) allows 100,000 dynamic requests per day. [D1 Free](https://developers.cloudflare.com/d1/platform/pricing/) allows 5 million rows read and 100,000 rows written per day and 5 GB total. These are shared ceilings. Index writes, tally updates and retries make one vote cost more than one row. Check actual usage, including other projects.
- Search locally. Fetch counts in one bounded batch for visible entries. Cache public totals with an as-of time. Avoid per-row calls, continuous polling and public full-table scans. Throttle submissions first under pressure. On exhaustion show the last published totals with timestamps or “Unavailable”, disable writes and never claim a vote was recorded. Discord may be unavailable too. Resume after recovery. No paid fallback.
- Before launch test the disconnected experience and a private backup restore. Keep the last successful site and an offline copy of the release manifest. If the community backend must be retired, publish a final aggregate and keep the catalog online within Pages limits.

## Release sequence

Each row is a proposed separate assignment. Start only the requested scope. Record actual evidence and residual risks at each handoff.

| ID | Deliverable | Exit evidence |
|---|---|---|
| YL-01 | Local read-only HTML catalog, characters first, pinned v4 import, search, expandable rows and provenance | Reproducible source SHA, explicit field allowlist, no private data, actual JP and EN search, ambiguous aliases, accessible mobile and keyboard review, broken import preserves previous output |
| YL-02 | Public static release and reviewed portrait mapping | Default Pages URL tested, revision visible, deep link works, missing artwork fallback, rollback exercised, no account needed |
| YL-03 | Community API, Discord login, candidate reactions, submission queue and moderation | One identity per Discord account, race-safe updates, replay and spam controls, hidden entries excluded, private restore tested, outage behavior verified |
| YL-04 | Discord commands and formal ballots | Test guild proves parity both ways, stale button refusal, acknowledgement timing, round closure and one ballot per voter |
| YL-05 | Local editorial GUI, decision history and anonymized public exports | Draft diff, prior evidence retained, no public write path to source, reproducible decision receipt |
| YL-06 | Local TXT impact audit | Pinned corpus inventory, immutable keys, separate literal, whitespace, regex and excluded evidence, unchanged inputs |
| YL-07 | Local UnityFS impact audit | Story and LipSync adapters verified on authorized fixtures, missing JP and unreadable bundles reported, unchanged inputs |
| YL-08 | Approved migration handoff | Separate source approval, reviewed candidate list, consumer compatibility, validation and undo evidence before any release |

## Rollout discipline

Prototype locally with an ordinary editor or Google AI Studio using synthetic entries. Review generated dependencies and export portable files. Never paste project secrets, private votes or game dumps into a hosted prototype. For the first real pilot use a small character set spanning alternate spellings, a missing portrait and an ambiguous name. Expand after review. No need to register Discord or Cloudflare during YL-01.

For ongoing sync, fetch the latest approved source revision on demand first. Later schedule a low-frequency check for glossary tree changes. Build from one immutable source revision, validate in isolation and stage a complete replacement. Keep untrusted submissions out of privileged build workflows. A failed refresh leaves the prior release live. Publish revision, time, changes and any deferred reviews. Roll back the static release independently of vote history. Never delete live votes to fix a catalog regression.
