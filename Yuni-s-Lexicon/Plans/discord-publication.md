# Yuni public catalog and Discord release plan

Proposal only. No deployment, credentials or live voting. Keep the operating budget at $0.

## First release

Use a public Yuni repository with [GitHub Pages via Actions](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). Choose GitHub Actions under Settings → Pages. Keep the current private preview offline. Build a separate public directory from approved glossary fields, Japanese names, English spellings and reviewed provenance. Exclude local paths, private notes, extracted DB content, embedded artwork, ballots and simulated votes. Retain initials until public assets are cleared. Use reviewed Yuni code to parse data without executing fetched upstream code.

## Synchronization

Run manually for initial publication and recovery. Schedule at minutes 17 and 47 UTC on the default branch. Check the latest accepted PriconneRe-TL master revision touching docs/glossary. Confirm the owner considers merged revisions approved before enabling automatic promotion. Otherwise follow approved releases only. Resolve one immutable commit for all files. Validate schema, links, public fields and output. Serialize deployments and prevent stale releases. Record source SHA and content digest in public release metadata. Keep the previous deployment on validation failure. Publish only the generated public directory, then verify its live metadata. Restrict deployment permissions to the Pages job. Monitor [scheduled workflow limitations](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

## Discord

Create a read-only announcement channel and a dedicated incoming webhook. Save its URL only in a protected GitHub environment secret. Use a trusted default-branch job after deployment verification. Create one English directory message with wait=true, save its ID in an environment variable and pin it manually. Edit the same message using the [Discord webhook API](https://docs.discord.com/developers/resources/webhook#edit-webhook-message). Disable mentions. Compare the live message revision even on unchanged builds to recover failed notifications. Never recreate a missing message automatically. Rotate leaked credentials. Roll back by pausing promotion and redeploying the last verified revision, then reconcile Discord.

## Acceptance

Check a fresh release, no changes, invalid references, a skipped schedule, failed Discord delivery, retry without duplicate messages and rollback. Slash commands and shared web voting require a later interaction service and private storage. Translation TXT and master DB refreshes are independent of glossary publication.
