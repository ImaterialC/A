# Misora Editor `v1.6.3` — Automated GitHub Release & Lore-Accurate Misora Discord Announcer Plan (Rev 2)

- **Date:** 2026-12-29 (Asia/Jakarta)
- **Status:** GUIDING IMPLEMENTATION PLAN (Rev 2 — Owner Requirements Locked; Lore & Dialogue Authored Exclusively by Smart Agent from `D:\A\Glossary\` + `D:\CDN`)
- **Target Repo:** `ImaterialC/Misora-Editor` (`main@8b3ac73acfa8f1c2f90d2686c63a77246210ab2c`, `__version__ = "1.6.2"`, 48 registered CI suites)
- **Worktree & Branch:** `D:\Misora-Editor-v163` on branch `release/v163-auto-release-discord` off `origin/main@8b3ac73acfa8f1c2f90d2686c63a77246210ab2c`
- **Reference Architecture:** `ImaterialC/PriconneRe-TL` `.github/workflows/release.yml` + `.github/scripts/{initialize.ps1, make_changelog.ps1, make_announce.ps1, kokkoro_greetings.psd1, character_birthdays.psd1, test_changelog.ps1}`
- **Next Version (`DEC-31`):** `1.6.2` -> `1.6.3`

---

## 1. Non-Negotiable Owner Requirements (Rev 2)

1. **100% Lore-Faithful Voice Authored by Smart Agent (NOT Lead Web AI):**
   - Smart Agent MUST inspect the canonical local lore & glossary corpus at **`D:\A\Glossary\`** and extracted CDN story files in **`D:\CDN`** (read-only!) to author ALL of Misora's greeting lines, tone, honorifics/address forms, character references, and event reactions.
   - Do NOT rely on guessed or generic anime tropes. Every voice rule, nickname, and relationship must match `D:\A\Glossary\` and actual extracted CDN stories.
2. **Dedicated Catchphrase / *"Serifu"* Dictionary (`misora_serifu.json` or `Serifu` section in `misora_greetings.json`):**
   - Include a structured dictionary of Misora's canonical catchphrases (*serif* / *serifu*), such as `"dorururururu~♪"` and other verified Misora lines/verbal tics extracted from `D:\A\Glossary\` and CDN stories, woven naturally into greetings and announcements.
3. **Restricted Birthday Scope — Misora's Own Circle + Yui ONLY (Different from Kokkoro):**
   - Unlike Kokkoro (who greets the entire *Princess Connect! Re:Dive* cast), **Misora ONLY greets birthdays for her own circle + Yui**!
   - Smart Agent MUST verify exact circle members, official English spellings, and birthday dates (`MM-DD`) directly from `D:\A\Glossary\` (and cross-check dates against `PriconneRe-TL/.github/scripts/character_birthdays.psd1` if helpful) — covering Misora herself (`10-19`), her own circle (Rage Legion / verified close circle members in `D:\A\Glossary\`), and **Yui** (`04-05`), excluding unrelated cast members.
4. **Dedicated Discord Avatar (`fav_push_notif_118201.png`) & Separate Channel / Push Notification from Kokkoro:**
   - **Webhook & Channel Isolation:** Misora's release announcer posts to its **own separate Discord channel** via `ImaterialC/Misora-Editor`'s repository secret `MISORA_DISCORD_WEBHOOK` (falling back to `DISCORD_WEBHOOK` if set, and gracefully skipping without failing the GitHub Release when unset), with optional `MISORA_DISCORD_ROLE_ID` repo variable (completely independent from `PriconneRe-TL` / Kokkoro).
   - **Discord Avatar & Username:**
     - `"username": "Misora"`
     - `"avatar_url"`: points to the committed Misora push-notification icon **`assets/fav_push_notif_118201.png`** on `main` (overridable via `vars.MISORA_DISCORD_AVATAR_URL`). *(Note: User supplied `fav_push_notif_118201.png`; Smart Agent checks if it exists locally or prompts/uses the exact path placed in `assets/fav_push_notif_118201.png`.)*
5. **Exact 3-Part Discord Announcement Structure (Strict `<= 2,000` UTF-16 Budget):**
   1. **Misora's Lore Words + Serifu + Active Event:** Misora's deterministic WIB (UTC+7) lore greeting + catchphrase (*serifu*) + active calendar/holiday event or circle/Yui birthday (if applicable).
   2. **Misora Application Update Log Summary:** Concise, readable summary of what changed in `Misora: Story Editor v<version>` (extracted from `CHANGELOG.md` `## [<version>]` section, with git commit fallback).
   3. **Direct Links to the Misora-Editor GitHub Release Repo:** Release page (`releases/tag/v<version>`), direct portable ZIP download (`releases/download/v<version>/Misora-Editor_v<version>.zip`), and Git compare link (`compare/<prev>...v<version>`).

---

## 2. Automated GitHub Release Architecture (`.github/workflows/release.yml` + `tools/release/`)

Use **pure Python 3.12 stdlib** under `tools/release/` (fast on `ubuntu-latest` and Windows, Rule 22 compliant, natively unit-tested):

| Component | Responsibility |
|---|---|
| `.github/workflows/release.yml` *(NEW)* | Triggers on `push` to `main` (auto-releases ONLY when `__init__.__version__` has no existing `v<version>` GitHub Release — anti-loop guard!) AND `workflow_dispatch` (`test_mode`, `misora_message`, `small_note`, `notify_discord`, `force_update`). Runs headless CI gate first -> packages portable ZIP + `.sha256` -> generates `RELEASE_NOTE` (enforcing GitHub's 125k char cap with balanced `<details>` & full `CHANGELOG_v<ver>.md` attachment if exceeded) -> creates/updates GitHub Release -> posts Discord notification as `Misora` to Misora's dedicated webhook. |
| `tools/release/__init__.py` *(NEW)* | Package marker (pure stdlib). |
| `tools/release/release_notes.py` *(NEW)* | Reads `__init__.__version__`, resolves previous release tag via `git`, extracts `## [<version>]` from `CHANGELOG.md` (with commit fallback), generates Download + SHA-256 header table, classifies release context (`Critical` / `Major` / `UI` / `AutoStory` / `MTL` / `Bugfix` / `Maintenance`), enforces 125k cap, and outputs `RELEASE_NOTE` + `RELEASE_META.json`. |
| `tools/release/package_zip.py` *(NEW)* | Deterministic portable ZIP builder (`Misora-Editor_v<ver>.zip`) + `.sha256` generator with explicit exclude filters (never shipping `.git`, `.github`, `tests`, `__pycache__`, `*.pyc`, `misora_config.json`, `backups`, `story_work`, `Audit_*`, or local research assets `assets/AtlasAdv*`). |
| `tools/release/misora_greetings.json` *(NEW — Authored by Smart Agent)* | Smart Agent-authored Misora lore greetings, **serifu / catchphrase dictionary** (`"dorururururu~♪"`, etc.), Misora's birthday (`10-19`, H-6/H/H+1), **Misora's circle + Yui ONLY** birthdays, holidays/events, seasons, and Misora app update contexts — 100% grounded in `D:\A\Glossary\` + `D:\CDN`. |
| `tools/release/misora_announce.py` *(NEW)* | Deterministic WIB (UTC+7) greeting + serifu + event/birthday resolver with anti-repeat seeding `(tag, prev_tag)`, strict `<= 2,000` UTF-16 budget & zero lone surrogates, 3-part Discord announcement formatter, `--dry-run` preview, and stdlib `urllib.request` webhook sender (`username = "Misora"`, `avatar_url = assets/fav_push_notif_118201.png` on `main`, optional role ping, graceful skip when secret unset). |
| `tests/test_v163_release_and_discord_announcer.py` *(NEW — Suite #49, Chores Gate)* | Pure-headless tests covering CHANGELOG extraction, 125k truncation & `<details>` balancing, ZIP exclude hygiene & SHA-256, circle+Yui-only birthday gating (verifying unrelated cast members are NOT greeted!), serifu dictionary integration, 500-date fuzz (`<= 2,000` UTF-16 & `0` lone surrogates), webhook payload (`username == "Misora"`, `avatar_url`, separate channel/role env), and graceful no-secret skip. |

---

## 3. Hard Invariants & Safety

- **NEVER delete, move, or modify** any user datamine, research, or local asset files (`assets/AtlasAdv [48D3C5B6AD].png`, `D:\A\Glossary\`, `D:\CDN\`, etc.).
- Keep `tools/release/` 100% pure Python 3.12 stdlib (zero third-party deps, zero `tkinter`, zero `UnityPy`), preserve Rule 22, 9-mixin MRO, `ui/mixins/*` AST locks, `0` runtime `import misora` in `ui/**`, `PYTHONDONTWRITEBYTECODE=1`, and `0` new `.pyc`.
- **Operator Setup (1-Time in GitHub Settings after merge):**
  1. Add repository Secret **`MISORA_DISCORD_WEBHOOK`** pointing to Misora's dedicated Discord channel (separate from Kokkoro/`PriconneRe-TL`).
  2. *(Optional)* Add repository Variables **`MISORA_DISCORD_ROLE_ID`** (separate role ping if desired) and/or **`MISORA_DISCORD_AVATAR_URL`** (override if needed).
  3. Test with `Actions -> Create new release -> Run workflow` (`test_mode = true`) before live release.
