# Riri mirror cleanup for PR #203

[Run 52024197698](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52024197698) failed after merge with `GITHUB_REF does not match the validated pull request number.` Riri v4.0.74 accepts PR head and merge refs, while GitHub supplies the base branch ref after merge. [Main publication](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52024197469) succeeded.

[Recovery passed](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52091496406) using manual teardown for PR 203. Remote inspection confirmed that `pr203-ai-slices` disappeared and `ai-slices` remained.

[Draft PR #204](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/204) changes `.github/workflows/riri-ai-slices.yml` at `0319c22b` to dispatch that teardown for same-repository merges. Before promotion, synchronize the patch version against live main. Check [PR publication](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52091560967) and [quality](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/52091560321). Automatic dispatch remains unverified until merge. Confirm the separate teardown run succeeds and removes only the intended mirror. Unmerged closures retain direct cleanup.
