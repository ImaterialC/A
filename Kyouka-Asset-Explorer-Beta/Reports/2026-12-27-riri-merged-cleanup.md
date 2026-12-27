# Riri mirror cleanup for PR #203

[Run 52024197698](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52024197698) failed after merge with `GITHUB_REF does not match the validated pull request number.` Riri v4.0.74 accepts PR head and merge refs, while GitHub supplies the base branch ref after merge. [Main publication](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52024197469) succeeded.

[Recovery passed](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52091496406) using manual teardown for PR 203. Remote inspection confirmed that `pr203-ai-slices` disappeared and `ai-slices` remained.

[Draft PR #204](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/204) changes `.github/workflows/riri-ai-slices.yml` at `0319c22b` to dispatch that teardown for same-repository merges. Before promotion, synchronize the patch version against live main. Check [PR publication](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52091560967) and [quality](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52091560321). Automatic dispatch remains unverified until merge. Confirm the separate teardown run succeeds and removes only the intended mirror. Unmerged closures retain direct cleanup.

## PR #204 closeout

Completed 2026-12-27 UTC. Version-sync commit `809645b6049281cec6bd865c1721084c77637781` set the application and ledger revision to 1.0.151; PR #204 was squash-merged as `b675ad007ebdabd4d91d559647261c91936d10e9`.

Local Python 3.12 compile/import gates and `git diff --check` passed; all 1,161 unit tests passed (exit 0). The updated version files contain no raw Japanese/CJK characters.

On PR head `809645b6049281cec6bd865c1721084c77637781`, [Windows and Ubuntu quality](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52175504512) and [publish](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52175504980) passed. On merged main `b675ad007ebdabd4d91d559647261c91936d10e9`, [Windows and Ubuntu quality](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52175980757) and [main mirror publication](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52175981065) passed.

The [merged-PR cleanup dispatch](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52175980995) succeeded. Its [default-branch teardown run](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52176003074) succeeded with `Action: deleted` for `pr204-ai-slices` (`mirror_sha=ff7f13f19f8b92b120d8be635cc2bd5387c5b4ff`). Post-run branch inspection confirmed `pr204-ai-slices` is absent and shared `ai-slices` remains at `b249435c069c859dfdd171cd0ee52f1f8cc3d63f`.
