# Project Eris — Autonomous CI Artifact Discovery & Download Playbook

- **Date:** 2026-12-29 (WIB)
- **Target Repo:** `ImaterialC/Eris`
- **Audience:** Local Chores / QA Agents (Windows PowerShell 5.1/7 / Python / GitHub CLI)
- **Purpose:** Enable local agents to search, match by exact commit SHA, optionally dispatch, download, extract, and SHA-256-verify GitHub Actions artifacts autonomously—without asking the owner to manually download ZIPs via browser/IDM.

---

## 1. Workflow & Artifact Map (`ImaterialC/Eris`)

| Workflow File | Auto-Triggers | Manual Dispatch Needed When | Key Artifact Names |
| :--- | :--- | :--- | :--- |
| `.github/workflows/runtime-ci.yml` | `push` / `pull_request` on `runtime/**` | Rarely needed | `liberis-arm64-v8a`, `liberis-x86_64` |
| `.github/workflows/patcher-ci.yml` | `push` on `main` (`patcher/**`, `runtime/**`); `pull_request` on `patcher/**` | **PR branches touching only `runtime/**`** (no PR trigger on `runtime/**`) | `eris-android-app-debug` (`app-debug.apk`), `eris-android-app-agpl-free-debug`, `eris-android-app-release-unsigned` |
| `.github/workflows/pack-ci.yml` | `push` / `pull_request` on `compiler/**` (unit/contract only); `schedule` / `workflow_dispatch` (full pack build) | **Any PR/branch needing a fresh compiled pack ZIP** (`full_stories=true` for 2,367 Android bundles) | `eris-pack-en` (`eris-pack.json`, `eris-pack-en-*.zip`, `build-report.json`) |

---

## 2. Authentication Resolution (Zero Manual IDM)

GitHub Actions artifact downloads and workflow dispatches require an authenticated GitHub token. Resolve credentials strictly **in memory** in this order:

1. **GitHub CLI session (`gh`):**
   ```powershell
   gh auth status
   ```
   If exit code is `0`, run `gh` commands directly.
2. **Git Credential Manager (GCM) fallback (when `gh` is not logged in, but `git push` already works):**
   Pull the active GitHub credential from `git credential fill` into the process-local `$env:GH_TOKEN` (never echo, log, or write the token to disk):
   ```powershell
   $cred = "protocol=https`nhost=github.com`n`n" | git credential fill
   $token = ($cred | Where-Object { $_ -like 'password=*' } | Select-Object -First 1) -replace '^password=', ''
   if (-not $token) { throw "No GitHub token in gh auth or git credential manager." }
   $env:GH_TOKEN = $token
   ```
   Once `$env:GH_TOKEN` is set in the current shell session, all `gh workflow`, `gh run`, and `gh api` commands authenticate automatically without changing global machine config.
3. **Scope / failure rule:**
   - Never print `$token`, `$env:GH_TOKEN`, or raw `Authorization` headers to stdout, stderr, or `ImaterialC/A` reports.
   - If `gh run download` or `workflow_dispatch` returns HTTP `401`/`403` (missing `actions` / `workflow` scope on the GCM token), stop immediately, report the exact HTTP status and endpoint, and ask the owner to run `gh auth login` once.

---

## 3. Exact-SHA Discovery, Dispatch & Download Procedure

### A. Find a Successful Run Matching Exact `headSha` (Never Trust Stale Downloads)

```powershell
$repo = "ImaterialC/Eris"
$branch = "<target_branch>"
$targetSha = "<full_40_char_sha>"
$workflow = "patcher-ci.yml"  # or runtime-ci.yml / pack-ci.yml

$runs = gh run list --repo $repo --workflow $workflow --branch $branch --limit 20 `
    --json databaseId,headSha,status,conclusion,createdAt | ConvertFrom-Json

$match = $runs | Where-Object { $_.headSha -eq $targetSha -and $_.conclusion -eq "success" } | Select-Object -First 1
$inFlight = $runs | Where-Object { $_.headSha -eq $targetSha -and $_.status -ne "completed" } | Select-Object -First 1
```

### B. Dispatch Only If Neither Successful Nor In-Flight Run Exists

- **Patcher CI on a branch/PR:**
  ```powershell
  if (-not $match -and -not $inFlight) {
      gh workflow run patcher-ci.yml --repo $repo --ref $branch
      Start-Sleep -Seconds 5
  }
  ```
- **Pack CI (full Android stories):**
  ```powershell
  if (-not $match -and -not $inFlight) {
      gh workflow run pack-ci.yml --repo $repo --ref $branch -f full_stories=true
      Start-Sleep -Seconds 5
  }
  ```
- **Wait for completion (compatible with Windows PowerShell 5.1 & 7):**
  ```powershell
  $targetRun = if ($match) { $match } else { $inFlight }
  $runId = if ($targetRun) { $targetRun.databaseId } else { $null }
  if (-not $runId) {
      $runs = gh run list --repo $repo --workflow $workflow --branch $branch --limit 10 `
          --json databaseId,headSha,status,conclusion | ConvertFrom-Json
      $runId = ($runs | Where-Object { $_.headSha -eq $targetSha } | Select-Object -First 1).databaseId
  }
  gh run watch $runId --repo $repo --exit-status
  ```

### C. Download & Verify Provenance Outside Any Git Repo

Always download into a dedicated non-repo scratch directory (e.g., `D:\Eris-Artifacts\<short_sha>\` or `$env:TEMP\eris-ci\<short_sha>\`). **Never download or extract binaries inside `ImaterialC/Eris` or `ImaterialC/A`.**

```powershell
$shortSha = $targetSha.Substring(0, 8)
$dest = "D:\Eris-Artifacts\$shortSha"
New-Item -ItemType Directory -Force -Path $dest | Out-Null

# List non-expired artifacts on the matched run
gh api "repos/$repo/actions/runs/$runId/artifacts" --jq '.artifacts[] | select(.expired == false) | {id, name, size_in_bytes}'

# Download exact artifact(s)
gh run download $runId --repo $repo --name "eris-android-app-debug" --dir "$dest\apk-debug"
# For Runtime CI:
# gh run download $runtimeRunId --repo $repo --name "liberis-arm64-v8a" --dir "$dest\runtime-arm64"
# For Pack CI:
# gh run download $packRunId --repo $repo --name "eris-pack-en" --dir "$dest\pack-en"
```

### D. Pure Python / REST Fallback (If `gh` Binary Is Missing)

If `gh` is unavailable on PATH, use the same in-memory GCM token against the GitHub REST API (`api.github.com`):
1. `GET /repos/ImaterialC/Eris/actions/workflows/{workflow}/runs?branch={branch}&per_page=20`
2. `GET /repos/ImaterialC/Eris/actions/runs/{run_id}/artifacts`
3. `GET /repos/ImaterialC/Eris/actions/artifacts/{artifact_id}/zip`
   - **Important:** GitHub responds with `302 Found` to a signed Azure Blob URL. Strip the `Authorization` header when following the redirect (otherwise Azure returns `400`/`401`).

---

## 4. Mandatory Provenance & Hygiene Checks

Before installing any downloaded APK/pack on MuMu `#0 Eris_Test` or writing a verification report:

1. **Exact Commit Match:** Confirm `run.headSha == <target_sha>` for every downloaded run.
2. **Hash Verification:**
   ```powershell
   Get-FileHash "$dest\apk-debug\app-debug.apk" -Algorithm SHA256
   ```
   Extract `assets/runtime/arm64-v8a/liberis.so` from `app-debug.apk` (via Python `zipfile` or `Expand-Archive`) and verify its SHA-256 matches the `liberis-arm64-v8a.so` from `Runtime CI` (or record both hashes when `Patcher CI` builds `liberis.so` internally on the same `headSha`).
3. **Report Hygiene (`ImaterialC/A`):**
   - Log `head_sha`, `run_id`, `artifact_id`, file sizes, and SHA-256 hashes in `report.md`.
   - **NEVER commit `.apk`, `.xapk`, `.zip`, `.so`, or tokens to `ImaterialC/A` or `ImaterialC/Eris`.**
4. **Clear `$env:GH_TOKEN`:**
   ```powershell
   Remove-Item Env:GH_TOKEN -ErrorAction SilentlyContinue
   ```
