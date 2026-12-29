# Misora Editor `v1.6.3` — Automated GitHub Release & Lore-Accurate Misora Discord Announcer Plan

- **Date:** 2026-12-29 (Asia/Jakarta)
- **Status:** GUIDING IMPLEMENTATION PLAN (Ready for Owner Review / Execution)
- **Target Repo:** `ImaterialC/Misora-Editor` (`main@8b3ac73acfa8f1c2f90d2686c63a77246210ab2c`, `__version__ = "1.6.2"`, 48 registered CI suites)
- **Reference Architecture:** `ImaterialC/PriconneRe-TL` `.github/workflows/release.yml` + `.github/scripts/{initialize.ps1, make_changelog.ps1, make_announce.ps1, kokkoro_greetings.psd1, character_birthdays.psd1, test_changelog.ps1}`
- **Next Version (`DEC-31`):** `1.6.2` -> `1.6.3`

---

## 1. Objective & Design Principles

Bring `PriconneRe-TL`'s battle-tested release automation and dynamic lore-greeting Discord announcer to **Misora: Story Editor**, tailored cleanly for a Python desktop application and **Misora's** authentic *Princess Connect! Re:Dive* personality:

1. **Automated GitHub Releases (`.github/workflows/release.yml`):**
   - **Auto-Trigger on `main` Version Bump:** Whenever a push/merge to `main` advances `__init__.__version__` and tag `v<version>` does not yet exist on GitHub, automatically run the release pipeline (after passing the 48+ headless CI gate first!).
   - **Manual `workflow_dispatch` Control:** Supports `test_mode` (dry-run preview uploading `RELEASE_NOTE` + `DISCORD_PREVIEW.txt` + `RELEASE_META.json` without creating a release or pinging Discord), `misora_message` (`"auto"` default or custom 1-line override), `small_note` (optional extra note above changelog), `notify_discord` (boolean, default `true`), and `force_update` (re-upload assets/notes for an existing tag).
   - **Clean Portable Release Artifact:** Packages `Misora-Editor_v<version>.zip` + `Misora-Editor_v<version>.zip.sha256` containing only clean runtime files (excluding `.git`, `.github`, `tests`, `__pycache__`, `*.pyc`, `misora_config.json`, `backups`, `story_work`, local user datamine/research files such as `assets/AtlasAdv*`, and temporary files).
   - **GitHub 125,000-Char Release Body Guard:** Enforces a `120,000`-char cap with clean `<details>` balancing and attaches full `CHANGELOG_v<version>.md` as a release asset if ever exceeded (matching `PriconneRe-TL@1ecc8397`).

2. **Discord Release Announcer (Avatar: `Misora` + Authentic Lore Voice):**
   - Sends directly via Discord Webhook (`secrets.DISCORD_WEBHOOK`) using pure Python stdlib `urllib.request` (zero third-party GitHub Action dependency).
   - **Identity Payload:**
     - `"username": "Misora"`
     - `"avatar_url"`: constructed dynamically from `${{ github.repository }}` -> `assets/misora_chibi.png` on `main` (overridable via repository variable `vars.DISCORD_AVATAR_URL` without touching code).
     - Optional role ping via repository variable `vars.DISCORD_ROLE_ID` (omitted cleanly if unset; never hardcodes `PriconneRe-TL`'s role ID).
   - **Strict Discord Budget:** Enforces `<= 2,000` UTF-16 code units total (including optional role mention + greeting + body + footer links), zero lone UTF-16 surrogates, and deterministic trim order (never trimming warning banners or download/release footer links).
   - **Graceful Secret Handling:** If `secrets.DISCORD_WEBHOOK` is not yet configured in the repository, skips Discord notification with a clear warning instead of failing the GitHub Release!

---

## 2. Misora's Lore Voice & Dynamic Greeting Engine (Mirroring Kokkoro's System)

Instead of Kokkoro's humble keigo (*"Aruji-sama..."*), Misora speaks in her canonical *Princess Connect! Re:Dive* personality — **cheerful, playful, teasing, energetic, slightly mischievous/chaotic, yet weirdly enthusiastic and helpful** (`Aha~♪`, `Fufufu~`, `Ehehe~`, `Surprise~♪`, addressing the user as **`Kishi-kun`** / **`Knight-kun`**, referencing **Rage Legion**, **Landosol**, **Astraea**, **Zane**, **Ranpha**, **Kariza**, **Azold**, and **Miroku**).

### Priority & Additive Composition (WIB / UTC+7 Deterministic Seed from Release Tag)
1. **Calendar Events (Deterministic WIB date, additive short notes up to 2 secondary events):**
   - **Misora's Birthday (`10-19`, Window `H-6 / H / H+1`, Priority 100):** Celebrates her own birthday playfully (`"Aha~♪ Knight-kun, my birthday is coming up on October 19! You didn't forget, did you~? 🎂"`).
   - **Rage Legion Birthdays (Window `H-1 / H`, Priority 96):** Ranpha (`10-14`), Zane (`10-24`), Azold (`10-28`) — teasing remarks about her fellow Legion members.
   - **Major Holidays & Anniversaries (Window `H-3 / H / H+1`, Priorities 56–92):** JP Anniversary (`02-15`), New Year (`01-01`), Christmas (`12-25`), Valentine (`02-14`), White Day (`03-14`), Halloween (`10-31`), Tanabata (`07-07`), Golden Week (`05-03`), Hanami (`03-25`), Obon (`08-15`), Tsukimi (`09-15`).
2. **Release Context Detection (When no calendar event dominates, or when a breaking/critical note is present):**
   - `Critical` (breaking config/migration notice in release notes)
   - `Major` (large multi-area release or minor version bump `X.Y.0`)
   - `UI` (Desktop GUI / Dark Mode / Preview / Layout updates)
   - `AutoStory` (`story.bat` / Auto Story CLI / Kyouka / Integrity updates)
   - `MTL` (MTL Drawer / MeCab / Offline Plugins / XUAT updates)
   - `Bugfix` / `Maintenance` (focused fixes or housekeeping)
   - `Seasons` (`Spring` / `Summer` / `Autumn` / `Winter`) + `Default` Misora lore pool
3. **Character Birthdays Footnote (`character_birthdays.json`):**
   - Day-of birthday lookup for other *Princess Connect! Re:Dive* characters (reusing the verified calendar dates from `PriconneRe-TL`, excluding Misora & Rage Legion which have dedicated top-priority templates), phrased in Misora's playful style (`"Oh, by the way~ I heard today is Kokkoro-chan's birthday! 🎂"`), with compact fallback when 3+ characters share a date.
4. **Anti-Repeat Deterministic Selection:**
   - Seeded deterministically from `(release_tag, previous_tag)` so the same tag always yields the exact same greeting and consecutive releases never repeat the exact same pool index.

---

## 3. Clean Pure-Python Architecture (`tools/release/` — Rule 22, Cross-Platform, Unit-Tested)

Using **pure Python 3.12 stdlib** instead of PowerShell gives Misora fast `ubuntu-latest` execution, zero PowerShell quoting quirks, and native `unittest` coverage inside `ci-headless.yml`:

| File | Responsibility |
|---|---|
| `.github/workflows/release.yml` *(NEW)* | Triggers on `push` to `main` (paths `__init__.py` / `CHANGELOG.md` or tag `v*`) + `workflow_dispatch`; runs headless CI gate first; builds `Misora-Editor_v<ver>.zip` + `.sha256`; generates `RELEASE_NOTE` & Discord payload; creates/updates GitHub Release (`gh release create/edit/upload`); posts to `secrets.DISCORD_WEBHOOK` as `Misora`. |
| `tools/release/__init__.py` *(NEW)* | Package init (pure stdlib). |
| `tools/release/release_notes.py` *(NEW)* | Reads `__init__.__version__`, resolves `previous_tag` via `git`, extracts `## [<version>]` from `CHANGELOG.md` (with git log fallback), builds Download + SHA-256 header table, classifies release context (`UI` / `AutoStory` / `MTL` / `Major` / `Bugfix` / `Maintenance`), enforces GitHub's 125k char limit, and writes `RELEASE_NOTE` + `RELEASE_META.json`. |
| `tools/release/misora_announce.py` *(NEW)* | Loads `misora_greetings.json` & `character_birthdays.json`, resolves WIB date + deterministic anti-repeat greeting + additive notes + birthday footnote, formats Discord body within strict `<= 2,000` UTF-16 budget (surrogate-safe), writes `DISCORD_PAYLOAD.json`, and sends via `urllib.request` (supporting `--dry-run`). |
| `tools/release/package_zip.py` *(NEW)* | Deterministic portable ZIP builder (`Misora-Editor_v<ver>.zip`) + `.sha256` generator with explicit allow/exclude filter (zero `.git`, `.pyc`, `tests`, local configs, or datamine/user assets). |
| `tools/release/misora_greetings.json` *(NEW)* | Misora's lore greeting templates (Calendar, Rage Legion, Holidays, Seasons, Contexts, Default). |
| `tools/release/character_birthdays.json` *(NEW)* | *Princess Connect! Re:Dive* character birthday lookup (`MM-DD` -> names). |
| `tests/test_v163_release_and_discord_announcer.py` *(NEW, Suite #49)* | Pure-headless tests: CHANGELOG extraction, 125k truncation & `<details>` balancing, ZIP exclude hygiene & SHA-256, Misora Oct 19 H-6/H/H+1 + Rage Legion + holiday additive merge, 500-date fuzz asserting `<= 2,000` UTF-16 & 0 lone surrogates, webhook payload (`username == "Misora"`, `avatar_url`, optional role mention), and graceful skip when webhook secret is empty. |

---

## 4. Operator Setup Checklist (1-Time in GitHub Repo Settings)

After merging `v1.6.3`:
1. **`Settings -> Secrets and variables -> Actions -> Secrets`:** Add **`DISCORD_WEBHOOK`** (Discord channel webhook URL).
2. *(Optional)* **`Settings -> Secrets and variables -> Actions -> Variables`:**
   - `DISCORD_ROLE_ID`: Discord role ID if you want Misora to ping a role (`<@&ROLE_ID>`). Leave blank for no ping.
   - `DISCORD_AVATAR_URL`: Custom image URL if you want an avatar other than `assets/misora_chibi.png`.
3. **Test safely first:** Run `Actions -> Create new release -> Run workflow` with **`test_mode = true`** to inspect the generated `RELEASE_NOTE` and Misora's exact Discord message before publishing live!

---

## 5. Hard Invariants & Safety

- **NEVER delete or modify** `assets/AtlasAdv [48D3C5B6AD].png` or any user research/datamine files (and exclude `assets/AtlasAdv*` from public release ZIPs automatically).
- **Preserve all existing Misora invariants:** Rule 22, 9-mixin MRO, `ui/mixins/*` AST locks, `0` runtime `import misora` in `ui/**`, `PYTHONDONTWRITEBYTECODE=1`, `0` `.pyc`, `PROJECT_STATE.md <= 15,360 B`, `AGENTS.md <= 6,144 B`, and N-4 `CHECK PASS`.
- **Anti-Loop Release Guard:** Auto-release on `main` push checks `gh release view "v<version>"` first and exits cleanly as a no-op if `v<version>` already exists (so docs-only commits or re-pushes without a `__version__` bump never spam GitHub Releases or Discord!).
