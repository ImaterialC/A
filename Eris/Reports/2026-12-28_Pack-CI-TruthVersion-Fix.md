# Pack CI JP TruthVersion recovery

[PR #14](https://github.com/ImaterialC/Eris/pull/14) · [79611ab70bbcb289cba2b4c780dc0171bff64e4e](https://github.com/ImaterialC/Eris/commit/79611ab70bbcb289cba2b4c780dc0171bff64e4e) · `fix/pack-ci-truth-version`

[Run 52329148190](https://github.com/ImaterialC/Eris/actions/runs/52329148190/job/161844116902) on `04b64d6` passed compiler and C++ contract checks. The sole JP lookup returned HTTP 520. The curl pipeline left jq without a version and exited 4 before cache restore or compilation. The logs do not establish why the remote service failed.

## Changes

Only `.github/workflows/pack-ci.yml` changed. The resolver tries each source up to three times with a 15-second socket timeout and backoff. It prefers the compiler default and falls back to [Expugn JP.version](https://github.com/Expugn/priconne-database/blob/master/version.json), which may lag the game. Manual dispatch accepts an optional positive decimal `truth_version`. Invalid pins and exhausted sources stop the job. The same logged version drives caching, both fresh ConstText downloads and provenance validation.

## Test Focus

Dispatch the branch with automatic lookup and with a verified pin. Check HTTP 520 and malformed JSON recovery, invalid pins and dual outages. Confirm one version across Windows and Android and strict validation of the resulting pack.

## Remaining Chores

Workflow YAML and resolver Python syntax passed in one static pass. `git diff --check` passed. No manual test runs. The EN pack build requires dispatch or schedule and remains unverified, including live fallback and artifact upload.
