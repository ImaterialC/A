# Misora Editor `v1.6.3` — Detailed Implementation & Lore Specification Plan

- **Date:** 2026-12-29 (WIB / UTC+7)
- **Status:** PLAN READY FOR OWNER REVIEW
- **Target Worktree / Branch:** `D:\Misora-Editor-v163` / `release/v163-auto-release-discord`
- **Observed Remote Baseline:** `ImaterialC/Misora-Editor` `origin/main@5e44aad696ccd1cc6be4abe7298c206157a9fd3c` (includes `2d4ba0fb Create fav_push_notif_118201.png` on top of `8b3ac73a` `v1.6.2`)
- **Guiding Reference:** `Misora/Plans/2026-12-29_V163_Auto_GitHub_Release_And_Misora_Discord_Announcer_Plan.md` (`4733fc6e`)

---

## 1. Key Findings & Corrections Requiring Owner Confirmation

### 1.1 Canonical Birthday Corrections (Verified Read-Only Against `D:\A\Glossary\master_cdb_derived.db` & `profile_ui.csv`)

Direct verification against official *Princess Connect! Re:Dive* `unit_profile` masterdata (cross-checked with `C:\[Gacha]\PriconneRe-TL\.github\scripts\character_birthdays.psd1`) caught fabricated dates from the earlier draft plan:

| Character | JP Name | Guild (`unit_profile`) | Official Birthday | Misora's Address Form | Plan Action |
|---|---|---|---|---|---|
| **Misora** | ミソラ | `レイジ・レギオン` (Rage Legion) | **`07-02` (July 2)** (`118201`, `131201`, `136301`) | Self (`わたし`) | **Correct `10-19` -> `07-02`** (`H-6..H+1`, Priority `100`) |
| **Ranpha** | ランファ | `レイジ・レギオン` (Rage Legion) | **`12-28` (December 28)** | **`Ranpha-san`** (`ランファさん`) | **Correct `10-14` -> `12-28`** (`H-1..H`, Priority `96`) |
| **Nea** | ネア | `レイジ・レギオン` (Rage Legion) | **`06-13` (June 13)** | **`Nea-san`** (`ネアさん`) | **Include** — verified Rage Legion & Good Deeds Club member (`H-1..H`, Priority `96`) |
| **Yui** | ユイ | `トゥインクルウィッシュ` | **`04-05` (April 5)** | **`Yui-san`** (`ユイさん`) | **Include** — explicitly requested & canonical rival (`H-1..H`, Priority `96`) |
| **Eris** *(proposed)* | エリス | `？？？` (Rage Legion's Arc 2 patron) | **`02-15` (February 15)** | **`Eris-sama`** (`エリスさま`) | **Proposed inclusion** (`H-1..H`, Priority `94`; co-exists with `JPAnniv` `02-15` via additive note; appears with Misora in `BondStory_1350`) |
| **Zane / Kariza / Azold / Miroku** | ゼーン / カリザ / アゾールド / ミロク | Rage Legion NPCs | **No published birthday** (`0` rows; `10-24` is Shizuru) | `Zane-san` / `Kariza-kun` / `Azold-san` | **No birthday entries**; referenced organically in general/seasonal lore |

Unrelated cast birthdays are strictly excluded (no whole-cast `character_birthdays.json`).

### 1.2 Worktree Baseline & `fav_push_notif_118201.png`

- `origin/main` is now `5e44aad696ccd1cc6be4abe7298c206157a9fd3c` (2 commits ahead of `8b3ac73a`, adding `fav_push_notif_118201.png` at repo root in `2d4ba0fb`).
- `D:\Misora-Editor` already has an uncommitted local move (`D fav_push_notif_118201.png`, `?? assets/fav_push_notif_118201.png`).
- **Recommendation:** Base `D:\Misora-Editor-v163` on `origin/main` (`5e44aad6`) and run `git mv fav_push_notif_118201.png assets/fav_push_notif_118201.png` inside the worktree so the PR merges cleanly with zero duplicate root PNG. `D:\Misora-Editor` stays untouched.

### 1.3 Canonical Misora Speech Profile & Honorifics

Verified across `BondStory_1182/1312/1363`, `MainStory_2104..2109`, `EventStory_5130/5148`, `MisoraBDay.txt`, and `Misora_{118201,131201,136301}.txt`:
- **Address form:** **`Kishi-san`** (`騎士さん` / playful `Kishi-saaan★`) — not `Kishi-kun`/`Knight-kun`.
- **Voice:** Upbeat polite-teasing cadence (`desu/masu`), signature `★` and `♪` markers, fake-out punchlines (`...Just kidding★`), Good Deeds Club (`イイコトクラブ`), Penpokorin, Gatling gun (`どるるるる～んっ♪`), Love & Teleportation (`ラブ＆テレポーテーション★`), and playful chaos softened with a wink.

---

## 2. File-by-File Implementation Plan

### 2.1 Version & Avatar
- `__init__.py`: `"1.6.2"` -> `"1.6.3"` (`DEC-31`).
- `assets/fav_push_notif_118201.png`: moved from root `fav_push_notif_118201.png` via `git mv` inside worktree.

### 2.2 `tools/release/misora_greetings.json`
Pure JSON dataset with:
- **`serifu`:** Dedicated canonical catchphrase dictionary (`dorurururu`, `dorururuun_star`, `penpokorin_gogo`, `love_teleport`, `aha_star`, `ufufu_star`, `nante_star`, `iikoto`, `kyun_star`, `dokaahn`, `ei_ei_oh`, `dare_da`, `charming_sky`, `pachipachi`, `kishi_saaan`), each with `id`, `jp`, `en`, `contexts`, and `kind`.
- **`misora_birthday`:** `07-02` (`H-6..H+1`, Priority `100`).
- **`circle_birthdays`:** `RanphaBDay` (`12-28`), `NeaBDay` (`06-13`), `YuiBDay` (`04-05`), and (pending confirmation) `ErisBDay` (`02-15`).
- **`calendar`:** WIB holidays & Priconne anniversaries (`NewYear`, `AnimeS2`, `Valentine`, `JPAnniv`, `WhiteDay`, `Hanami`, `AprilFool`, `GoldenWeek`, `Tanabata`, `Obon`, `Tsukimi`, `Halloween`, `Christmas`), each with `lines_before`, `lines`, `lines_after`, and concise `note_*` fields for up to 2 additive secondary notes.
- **`seasons`:** `Spring`, `Summer`, `Autumn`, `Winter`.
- **`contexts`:** `Critical`, `Major`, `UI`, `AutoStory`, `MTL`, `Bugfix`, `Maintenance`, `Default`.

### 2.3 Pure-Python 3.12 Stdlib Tooling (`tools/release/`)
Zero third-party packages; zero `tkinter`, `UnityPy`, `misora`, `core.*`, or `ui.*` imports (Rule 22).

1. **`tools/release/__init__.py`**: Package marker + AST/regex `read_repo_version()`.
2. **`tools/release/package_zip.py`**:
   - Builds deterministic portable `Misora-Editor_v<version>.zip` + `Misora-Editor_v<version>.zip.sha256`.
   - Wraps contents under `Misora-Editor_v<version>/` (configurable `--flat`).
   - Excludes `.git`, `.github`, `.agents`, `.pytest_cache`, `tests`, `docs`, `tools`, `__pycache__`, `*.pyc`, `*.pyo`, `misora_config.json`, `backups`, `story_work`, `Audit_*`, `assets/AtlasAdv*`, root `fav_push_notif_118201.png`, temp/log/release artifacts.
3. **`tools/release/release_notes.py`**:
   - Reads `__init__.__version__`, resolves `previous_tag` via `git describe` / `git for-each-ref`.
   - Extracts `## [<version>]` from `CHANGELOG.md` (with `git log <prev>..HEAD` fallback).
   - Emits Download + SHA-256 Markdown table (consuming ZIP size & SHA-256 directly).
   - Classifies release context (`Critical` / `Major` / `UI` / `AutoStory` / `MTL` / `Bugfix` / `Maintenance` / `Default`) and extracts concise `highlights`.
   - Enforces GitHub's 125,000-char body cap (`120,000` safe target), writing full `CHANGELOG_v<version>.md`, balancing `<details>` tags, and linking to full changelog + compare URL when truncated.
   - Outputs `RELEASE_NOTE` and `RELEASE_META.json`.
4. **`tools/release/misora_announce.py`**:
   - Deterministic WIB (`UTC+7`) resolver + SHA-256 anti-repeat seed from `(tag, prev_tag)`.
   - Integrates Misora's greeting + deduplicated context-matched *serifu* + active event / circle+Yui birthday + concise update highlights + direct `ImaterialC/Misora-Editor` Release / Download / Compare links.
   - Enforces `<= 2,000` UTF-16 code units (`len(s.encode("utf-16-le")) // 2`) with zero lone surrogates and priority-preserving trimming (never dropping critical notices or footer links).
   - Sends via `urllib.request` with explicit `User-Agent: Misora-Editor-Release/<version>` (avoiding Cloudflare 403 `1010`), `"username": "Misora"`, `"avatar_url"` defaulting to `assets/fav_push_notif_118201.png` on `main` (overridable via `MISORA_DISCORD_AVATAR_URL`), webhook `MISORA_DISCORD_WEBHOOK` (fallback `DISCORD_WEBHOOK`, graceful skip if empty), optional role ping `MISORA_DISCORD_ROLE_ID`, and `--dry-run` preview.

### 2.4 `.github/workflows/release.yml`
- Auto-triggers on `push` to `main` (guarded by `check_release` job calling `gh release view "v<version>"` so docs-only commits and re-pushes exit cleanly as a no-op).
- Supports `workflow_dispatch` (`test_mode`, `misora_message`, `small_note`, `notify_discord`, `force_update`).
- Runs headless CI verification before packaging/publishing (dynamically syncing Step D suite list from `.github/workflows/ci-headless.yml` so suites never drift).
- Packages ZIP + `.sha256`, builds `RELEASE_NOTE` + `RELEASE_META.json`, creates/updates GitHub Release, and sends the Misora Discord announcement (or uploads dry-run artifacts in `test_mode`).

---

## 3. Scoped Verification & Checkpoint Delivery

Upon approval, execute inside `D:\Misora-Editor-v163` and run ONLY:
1. BOM-safe UTF-8-SIG in-memory compile across `__init__.py` and all added `tools/release/*.py`.
2. JSON schema & integrity validation on `tools/release/misora_greetings.json`.
3. Fresh-process Rule 22 check (`tkinter`, `UnityPy`, `misora` absent from `sys.modules`).
4. Zero-`.pyc` assertion (`0` `.pyc` files in worktree).
5. `--dry-run` preview of `misora_announce.py` across representative dates (current WIB date, Misora `07-02`, Ranpha `12-28`, Nea `06-13`, Yui `04-05`, Eris+JPAnniv `02-15`, Christmas `12-25`).
6. Create ONE local checkpoint commit on `release/v163-auto-release-discord` (`feat(v1.6.3): automated GitHub release workflow & lore-accurate Misora Discord announcer`) without pushing, and hand off remaining chores (Suite #49 tests, N-4 symbol index refresh for `__init__.py`, `CHANGELOG.md` `## [1.6.3]` entry, GitHub secret setup).
