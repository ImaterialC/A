# Adversarial Audit Report: Kyouka Asset Explorer v1.1.6 (Scope S05)

**Target**: Kyouka Asset Explorer v1.1.6 (main @ 81fcce33 / ai-slices @ 9340f301)
**Scope**: Media Converters (USM/AWB), Spine (cysp2skel), Atlas Utility (M-08), Bundle Renamer.
**Auditor Role**: Independent Senior Adversarial Auditor
**Methodology**: Direct static analysis of pinned commits + empirical sandbox execution of binary parsers, filter chains, and geometry logic.

---

## 1. Real Bugs

### CRITICAL: Skeleton Header and Animation Table Loss in `cysp2skel`
* **File/Symbol**: `src/cysp2skel.py` : `_read_cysp_animation_table` & `_read_cysp_part`
* **Tag**: [SANDBOX-PROVEN]
* **Description**: The Spine `.cysp` merging logic completely discards the 12-byte file header and the animation name/offset table for every merged part. 
  * In `_read_cysp_animation_table`, the code calculates `required_offset = (count + 1) * 32` and executes `input.seek(required_offset)`. Because `whence` defaults to `0` (start of file), it seeks to that absolute byte offset, ignoring the 12-byte header and the varint size. 
  * Consequently, `stream.tell()` lands in the *middle* of the animation table. `_read_cysp_part` then calculates `remaining = file_size - stream.tell()` and returns the rest of the file as `payload`.
  * Finally, `_get_base` and `get_skeleton_buffer` execute `base.write(payload)`. Because the code never explicitly writes the header or the animation table, they are entirely omitted from the final `.skel` byte stream. The resulting skeleton file is just concatenated truncated payloads, which is completely unreadable by Spine or Unity.
* **Impact**: Total corruption of all generated `.skel` files. Modders cannot build or preview Spine animations.

### HIGH: Incorrect Canvas Geometry for Spine Atlases Using `offsets`
* **File/Symbol**: `src/atlas_utility.py` : `_spine_region` & `AtlasRegion.canvas`
* **Tag**: [SANDBOX-PROVEN]
* **Description**: When parsing Spine text atlases that use the `offsets` property (format: `left, bottom, right, top` padding) instead of `offset` + `orig`, the code incorrectly assigns the padding values to the `trim` variable: `trim = _numbers(fields["offsets"], 4)`. 
  * However, `AtlasRegion.canvas` unpacks `self.trim` as `x, bottom, w, h`, expecting `w` and `h` to be the *original upright dimensions*. 
  * Instead, it receives the `right` and `top` padding values. This results in a canvas size equal to the padding dimensions and a paste Y-coordinate of `top - bottom - self.height`, which frequently evaluates to a negative integer.
* **Impact**: `slice_atlas` (restored canvas mode) and `rebuild_atlas` will throw `ValueError("Invalid trim for...")` or produce heavily corrupted transparent sprites for any atlas utilizing `offsets` (common in optimized Spine exports).

### MEDIUM: Case-Insensitive Prefix Canonicalization Bypass
* **File/Symbol**: `src/bundle_renamer.py` : `_canonical`
* **Tag**: [STATIC-VERIFIED]
* **Description**: The `_canonical` helper checks `if lower.startswith(family + "_"): return name`. If a user's file is named `STORYDATA_123.unity3d` (uppercase), the lowercased check passes, and the function returns the original uppercase string without modifying it. `_plan_one` then evaluates `name == path.name` as `True` and marks it as `already_canonical`.
* **Impact**: If the game's manifest or bundle loading mechanism strictly requires lowercase `storydata_` prefixes, the renamer will falsely skip uppercase files, leaving them broken.

### LOW: Cancellation Latency in USM Audio Extraction
* **File/Symbol**: `src/files/usm_audio.py` : `_extract_tracks`
* **Tag**: [STATIC-VERIFIED]
* **Description**: The cooperative cancellation check (`if cancel_event.is_set()`) only occurs at the start of the outer `while stream.tell() < size:` packet loop. It is not checked inside the inner `while stream.tell() < limit:` payload read loop. 
* **Impact**: If a single `@SFA` audio packet is exceptionally large, or if disk I/O stalls, the UI will remain frozen and unresponsive to cancellation requests until the current packet finishes flushing to the `.adx` file.

---

## 2. Overengineered / Unpractical

### Legacy BAT Duplication vs. Python Renamer
* **File/Symbol**: `rename_plugin_bundles.bat` vs `src/bundle_renamer.py`
* **Critique**: The Windows Batch script is an exact, manual port of the complex Python `bundle_renamer.py` logic (including the specific `lipsyncothers_lipsync_` edge cases). Maintaining identical collision detection, case-folding rules, and two-step dry-run/apply workflows in both a `.bat` file and a Python module is a massive maintenance burden. 
* **Recommendation**: Deprecate the `.bat` file entirely. The Python `bundle_renamer.py` already includes a robust CLI, cooperative cancellation, SHA-256 journaling, and cross-platform safety checks that the `.bat` file lacks. If a standalone executable is needed, PyInstaller or Nuitka should be used to package the Python CLI, rather than maintaining fragile Batch script string manipulations.

### Impractical Atlas Decompression-Bomb Paranoia
* **File/Symbol**: `src/atlas_utility.py` : `_header`
* **Critique**: The custom PNG header parser correctly stops at the `IDAT` chunk and rejects `acTL` (APNG) to prevent Pillow decompression bombs. While the security intent is excellent, the hardcoded `_MAX_PIXELS = 32_000_000` budget is arbitrary and blocks legitimate 4K/8K UI atlases used in modern high-res mods.
* **Recommendation**: Expose `_MAX_PIXELS` and `_MAX_TOTAL` as user-configurable limits in `RuntimeSettings` rather than hardcoding them, allowing advanced modders to opt-in to large texture processing.

---

## 3. Opinions / Criticisms / Suggestions

### Real-World Usability for Modding
The tooling demonstrates an exceptionally high level of defensive programming. The `bundle_renamer.py` journaling system (SHA-256 fingerprinting, atomic `os.link`/`os.rename` with `rename_no_clobber`, and strict symlink/junction rejection) is enterprise-grade and far superior to typical community mod tools. The `usm_audio.py` FFmpeg filter chain (`apad=pad_len=240,alimiter...atrim`) shows a deep, expert understanding of CRIWARE ADX latency and digital signal processing.

However, the **Spine (cysp2skel)** and **Atlas (offsets)** bugs reveal a lack of empirical testing against real-world game assets. The author likely tested against perfectly sanitized, minimal `.cysp` files and simplified Spine atlases that only used `orig` + `offset`, completely missing the standard binary layout of actual game skeletons and the `offsets` padding format.

### Pragmatic Improvements
1. **Fix `cysp2skel` Binary Parsing**: Instead of seeking past the animation table, `_read_cysp_part` should read the entire file, and `_get_base` must explicitly reconstruct the header and animation table from the parsed metadata. The current "skip and truncate" approach is fundamentally broken.
2. **Standardize Atlas Trim**: In `_spine_region`, explicitly convert `offsets` (left, bottom, right, top) into the expected `(offset_x, offset_y, orig_w, orig_h)` format by calculating `orig_w = w + left + right` before assigning it to `trim`.
3. **Unified CLI Entry Points**: Expose `bundle_renamer.py` and `atlas_utility.py` as first-class subcommands in `kyouka_asset_explorer.py` (the main CLI entry point) so users can run headless batch conversions without needing the GUI or legacy `.bat` files.
4. **Audio Staging Cleanup**: While `sound_file.py` correctly cleans up the `tempfile.TemporaryDirectory` on cancellation, ensure that any partially written `.wav` files in the *target* directory (if `flatten` or `prefix` is used) are also rolled back, as the current logic only protects the staging directory.