# Kyouka Asset Explorer Refactoring

**Source:** Qwen  
**Date:** 11/30/2026, 6:13:07 AM  
**Link:** [https://chat.qwen.ai/c/7adb825b-0857-4861-afab-1f8f50282961](https://chat.qwen.ai/c/7adb825b-0857-4861-afab-1f8f50282961)  
**Method:** API  

Let me first examine the repositories to understand the current state of Kyouka and PAE before creating the draft schema.


Berdasarkan analisis saya terhadap kedua repository, saya memahami situasi ini. Izinkan saya menyajikan **draft proposal arsitektur** yang akan menjadi blueprint untuk implementasi oleh Antigravity dan direview oleh tim AI lainnya.

---

# Kyouka Asset Explorer v2.0 - Architecture Proposal

## Executive Summary

Kyouka Asset Explorer is being reimagined as a **clean, modular datamining suite** specifically designed for game localization workflows. The new architecture eliminates redundancy between Kyouka and PAE (Princess Connect Asset Extractor) while introducing **delta updates**, **version-aware DB integration**, and a **tree-based UI** for intuitive folder browsing.

---

## 1. Core Design Principles

### 1.1 Zero Redundancy
- **Single Responsibility Principle**: Each module owns one domain
- **Dependency Injection**: Shared services (DB, CDN, Logger) passed via constructor
- **Plugin Architecture**: Optional features (movie extraction, .skel reconstruction) as pluggable modules

### 1.2 Extract vs Convert Strategy

```
┌─────────────────────────────────────────────────────────┐
│                  Extraction Pipeline                      │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌──────────────┐    ┌──────────────┐    ┌────────────┐ │
│  │   CDN/Local  │ -> │   Extractor  │ -> │  Converter │ │
│  │    Source    │    │ (Raw Assets) │    │ (Optional) │ │
│  └──────────────┘    └──────────────┘    └────────────┘ │
│         │                     │                   │      │
│         v                     v                   v      │
│    .unity3d bundles      .bytes/.png         .txt/.json  │
│    .awb/.acb             .wav/.mp4           .csv/.xlsx  │
│    .usm videos           Raw textures        Localized   │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

**Two-Mode Operation:**
1. **Extract-Only Mode**: Fast raw asset extraction without format conversion
   - Use case: Quick inspection, archival
   - Output: Raw binary/text files
   
2. **Extract-and-Convert Mode**: Full pipeline with intelligent conversion
   - Use case: Translation workflow preparation
   - Output: Localization-ready formats (CSV, JSON, TXT)

---

## 2. Database Integration & Versioning

### 2.1 DB Lifecycle Management

```
┌─────────────────────────────────────────────────────────┐
│              DB Version Control System                    │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  1. CHECK CURRENT DB                                      │
│     └─> Query local master.db version                    │
│     └─> Compare with remote manifest (roboninon.win)     │
│                                                           │
│  2. DETECT DELTA                                          │
│     └─> Fetch delta manifest (changed tables/rows)       │
│     └─> Calculate affected asset bundles                 │
│                                                           │
│  3. UPDATE OPTIONS                                        │
│     ├─> Full DB replacement                              │
│     └─> Incremental patch (if available)                 │
│                                                           │
│  4. POST-UPDATE ANALYSIS                                  │
│     ├─> New entries detected                             │
│     ├─> Modified entries flagged                         │
│     └─> Suggest asset re-download                        │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

### 2.2 Update Source Integration

```python
# Pseudo-code: DB Version Manager
class DBVersionManager:
    def __init__(self, remote_url="https://roboninon.win/db/download"):
        self.remote_url = remote_url
        self.local_db_path = Path("master.db")
        
    def check_updates(self) -> UpdateReport:
        """Compare local DB with remote, return delta info"""
        remote_manifest = self._fetch_manifest()
        local_version = self._get_local_version()
        
        delta = self._calculate_delta(local_version, remote_manifest)
        return UpdateReport(
            current_version=local_version,
            latest_version=remote_manifest.version,
            new_tables=delta.new_tables,
            modified_tables=delta.modified_tables,
            affected_bundles=delta.affected_asset_bundles
        )
    
    def apply_update(self, mode="full" | "delta") -> bool:
        """Download and apply DB update"""
        pass
```

---

## 3. Delta Update Feature

### 3.1 Problem Statement

Current workflow requires manual inspection of all folders after game updates. Users don't know:
- Which asset bundles changed
- What new text/textures were added
- Whether re-downloading is necessary

### 3.2 Delta Detection Mechanism

```
┌─────────────────────────────────────────────────────────┐
│                 Delta Update Workflow                     │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  STEP 1: DB Version Check                                 │
│  └─> Compare master.db version with remote              │
│  └─> If updated, fetch change manifest                  │
│                                                           │
│  STEP 2: Asset Manifest Diffing                           │
│  ├─> Compare local manifest.json with CDN manifest      │
│  ├─> Hash comparison for .unity3d bundles               │
│  └─> Identify new/modified bundles                      │
│                                                           │
│  STEP 3: Delta Report Generation                          │
│  ├─> New stories (storydata_*)                          │
│  ├─> New units (character_*)                            │
│  ├─> New events (event_*, hatsune_*)                    │
│  ├─> Modified textures (bg_*, card_*, item_*)           │
│  └─> Updated movies (movie_*, pv_*)                     │
│                                                           │
│  STEP 4: Selective Download                               │
│  └─> User confirms which categories to download         │
│  └─> Only delta bundles are fetched                     │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

### 3.3 Delta Output Format

```json
{
  "update_date": "2026-11-30",
  "db_version": {
    "old": "2.3.1",
    "new": "2.3.2"
  },
  "new_items": {
    "stories": [
      {
        "id": 20114501,
        "title": "Winter Event Chapter 5",
        "codename": "hatsune_145",
        "bundles": ["storydata_20114501.unity3d"],
        "priority": "high"
      }
    ],
    "units": [
      {
        "id": 107501,
        "name": "New Character",
        "codename": "chara_107501",
        "bundles": ["card_107501.unity3d", "sd_107501.unity3d"],
        "priority": "medium"
      }
    ],
    "textures": [
      {
        "category": "backgrounds",
        "count": 3,
        "bundles": ["bg2_new1.unity3d", "bg2_new2.unity3d", "bg2_new3.unity3d"]
      }
    ]
  },
  "modified_items": {
    "stories": [...],
    "units": [...]
  }
}
```

---

## 4. User Interface Architecture

### 4.1 UI Technology Decision

**Recommendation: Hybrid GUI + CLI**

| Approach | Pros | Cons |
|----------|------|------|
| **Windowed Tree View (PySide6/PyQt6)** | ✓ Intuitive folder navigation<br>✓ Visual delta highlighting<br>✓ Drag-and-drop export<br>✓ Real-time search | Heavier dependency, slower startup |
| **Terminal UI (Textual/Rich)** | ✓ Lightweight<br>✓ Keyboard-driven<br>✓ Fast | Limited visual hierarchy |
| **CLI-Only (argparse/click)** | ✓ Scriptable<br>✓ Zero dependencies<br>✓ Fastest | Steep learning curve for non-tech users |

**Proposed Solution:**
- **Primary Interface**: Qt6-based GUI with tree view (default for translation team)
- **Fallback Interface**: Full-featured CLI for automation and headless environments
- **Shared Core**: Business logic in `core/` modules, independent of UI layer

### 4.2 Tree View Structure

```
Kyouka Asset Explorer
├── 📁 CDN Assets (Remote)
│   ├── 📁 story_data
│   │   ├── 📄 storydata_1058001.unity3d [NEW] 🆕
│   │   ├── 📄 storydata_1058002.unity3d [MODIFIED] 🔄
│   │   └── 📄 storydata_1058003.unity3d
│   ├── 📁 character_assets
│   │   ├── 📁 card
│   │   ├── 📁 sd_sprites
│   │   └── 📁 live2d
│   ├── 📁 backgrounds
│   └── 📁 ui_textures
├── 📁 Local Database
│   ├── 📁 Story Text (exported)
│   ├── 📁 Unit Profiles
│   └── 📁 System Messages
└── 📁 Export Queue
    └── (drag items here for batch processing)
```

**Visual Indicators:**
- 🆕 **NEW**: Items detected in delta update
- 🔄 **MODIFIED**: Existing items with changes
- ✅ **EXTRACTED**: Already downloaded/processed
- ⚠️ **MISSING**: Referenced in DB but not found

---

## 5. Module Architecture (Clean Code)

### 5.1 Repository Structure

```
kyouka-asset-explorer/
├── kyouka/
│   ├── __init__.py
│   ├── core/                    # Business logic (UI-agnostic)
│   │   ├── db_manager.py        # SQLite operations, version control
│   │   ├── cdn_client.py        # Asset downloading, manifest parsing
│   │   ├── extractor.py         # Raw asset extraction
│   │   ├── converter.py         # Format conversion pipeline
│   │   ├── delta_tracker.py     # Change detection & reporting
│   │   └── config.py            # Settings management
│   │
│   ├── modules/                 # Feature modules
│   │   ├── story_codec.py       # ADV script extraction/repacking
│   │   ├── texture_handler.py   # PNG/texture processing
│   │   ├── audio_handler.py     # AWB/ACB audio extraction
│   │   ├── video_handler.py     # USM movie handling (optional)
│   │   └── glossary.py          # Developer codename decoder
│   │
│   ├── ui/                      # User interfaces
│   │   ├── gui/                 # Qt6 GUI
│   │   │   ├── main_window.py
│   │   │   ├── tree_view.py
│   │   │   └── widgets/
│   │   └── cli/                 # Command-line interface
│   │       ├── main.py
│   │       └── commands/
│   │
│   └── utils/                   # Shared utilities
│       ├── logger.py
│       ├── file_utils.py
│       └── hash_utils.py
│
├── data/                        # Runtime data (gitignored)
│   ├── master.db               # Current database
│   ├── manifests/              # CDN manifests
│   └── cache/                  # Download cache
│
├── output/                      # Extraction output (gitignored)
│   ├── raw/                    # Extract-only mode output
│   ├── converted/              # Extract-and-convert output
│   └── reports/                # Delta reports
│
├── tests/                       # Unit tests
├── docs/                        # Documentation
├── requirements.txt
├── requirements-gui.txt        # Optional GUI dependencies
└── README.md
```

### 5.2 Key Interfaces

```python
# Core abstractions

class AssetExtractor(ABC):
    @abstractmethod
    def extract(self, source: Path, output_dir: Path) -> List[Path]:
        """Extract raw assets from source"""
        pass
    
    @abstractmethod
    def convert(self, raw_files: List[Path], output_dir: Path) -> List[Path]:
        """Convert raw assets to target formats"""
        pass

class DeltaTracker(ABC):
    @abstractmethod
    def detect_changes(self) -> DeltaReport:
        """Detect new/modified items since last run"""
        pass
    
    @abstractmethod
    def generate_report(self, output_path: Path) -> None:
        """Generate human-readable delta report"""
        pass

class DBVersionManager(ABC):
    @abstractmethod
    def check_updates(self) -> Optional[DBUpdate]:
        """Check for available database updates"""
        pass
    
    @abstractmethod
    def apply_update(self, update: DBUpdate) -> bool:
        """Apply database update"""
        pass
```

---

## 6. Migration Strategy

### 6.1 From Old Kyouka/PAE

**Phase 1: Analysis & Planning (Current)**
- Document existing functionality
- Identify overlapping code
- Define clean module boundaries

**Phase 2: Core Implementation**
- Implement `core/` modules from scratch
- Port business logic (not UI code)
- Write comprehensive tests

**Phase 3: UI Development**
- Build Qt6 tree view interface
- Implement CLI with same feature set
- Ensure feature parity

**Phase 4: Validation & Archive**
- Test against real game updates
- Performance benchmarking
- Archive old Kyouka as `kyouka-v1-archive`

### 6.2 Feature Parity Checklist

- [ ] CDN asset downloading (with manifest parsing)
- [ ] Database search & export
- [ ] Story script extraction
- [ ] Texture extraction
- [ ] Audio extraction (AWB/ACB)
- [ ] Video extraction (USM) - optional
- [ ] Developer glossary/decoder
- [ ] Translation file injection
- [ ] Delta update detection ✨ NEW
- [ ] Tree view UI ✨ NEW
- [ ] DB version checking ✨ NEW

---

## 7. Technical Decisions

### 7.1 Language & Runtime
- **Python 3.11+** (for performance and modern features)
- **Standard Library First**: Minimize dependencies
- **Optional Extras**: Qt6 for GUI, UnityPy for complex assets

### 7.2 Database Strategy
- **SQLite**: Lightweight, zero-config, perfect for local use
- **Version Tracking**: Store version in `db_metadata` table
- **Backup System**: Auto-backup before updates

### 7.3 CDN Interaction
- **Direct Akamai CDN**: `prd-priconne-redive.akamaized.net`
- **MD5 Verification**: Ensure download integrity
- **Rate Limiting**: Respect server resources
- **Resume Support**: Handle interrupted downloads

### 7.4 Delta Detection Implementation

```python
class CDNManifestDiffer:
    def __init__(self, local_manifest: Path, remote_manifest: Path):
        self.local = self._load_manifest(local_manifest)
        self.remote = self._load_manifest(remote_manifest)
    
    def compute_delta(self) -> DeltaReport:
        new_bundles = self._find_new_bundles()
        modified_bundles = self._find_modified_bundles()
        
        # Correlate with database changes
        db_changes = self._analyze_db_impact(new_bundles, modified_bundles)
        
        return DeltaReport(
            new_items=self._categorize_by_type(db_changes.new),
            modified_items=self._categorize_by_type(db_changes.modified),
            affected_bundles=new_bundles + modified_bundles
        )
```

---

## 8. Questions for Review

1. **UI Framework Preference**: PySide6 (LGPL) vs PyQt6 (GPL/commercial) vs Tkinter (built-in but limited)?
2. **Movie Extraction Priority**: Should USM video handling be core or optional plugin?
3. **Delta Update Frequency**: Should auto-check happen on every launch or only on user request?
4. **Backup Strategy**: Keep last N versions or timestamp-based backups?
5. **Export Formats**: Need additional formats beyond CSV/JSON (e.g., XLSX, PO files)?

---

## 9. Next Steps

1. **Review this proposal** with Gemini and Antigravity
2. **Refine requirements** based on feedback
3. **Create implementation tasks** (GitHub issues)
4. **Begin Phase 2**: Core module development
5. **Iterative testing** with real game data

---

**Status**: Draft v1.0 - Ready for review  
**Author**: Technical Reviewer AI (ChatGPT)  
**Date**: 2026-11-30  
**Next Review**: Gemini → Antigravity → Project Lead (Cornelia)

---

Draft proposal ini siap untuk review. Silakan berikan feedback atau pertanyaan sebelum saya memberikan sinyal kepada Antigravity untuk mulai implementasi. 

Apakah ada bagian spesifik yang ingin didiskusikan lebih detail, atau ada perubahan yang perlu dilakukan pada arsitektur ini?