# Dialogue resize formula and ADV command design

2026-12-26 · Windows · Misora main 13038ba3ebdb009d03dd098677d65d59857742c8 · v1.5.2 · [Prior IL and bundle evidence](https://github.com/ImaterialC/A/blob/8fbd32fe78d5429fa698b7fb70eaaa2da31f4d9d/Misora/Research/2026-12-26_ADV_Commands_And_Resize_Formula_Research.md)

**Result.** With operator-confirmed TEXT_SIZE 23, horizontal and vertical pressure select the same discrete display states. At 57 digits, going from three to four lines changes first-line ink from 1127 × 24 to 957 × 20 px. At 67 digits both line counts already render at 1126 × 20. At 72 digits a fourth line still leaves 1139 × 18 unchanged, while a fifth reduces it to 854 × 14. The Normal frame keeps the same horizontal edges. Predict the selected text size inside the frame.

The model below reproduces all 27 late sweep states in sample. No capture varies the requested size within the digit experiment. A numerical law for how thresholds move with the requested size is therefore **unidentified**. The same observations allow a fixed ladder capped by the request or a ladder rescaled for each request. Treating either as verified would mislead editors.

## Measurements

Read all 30 JPGs with Windows `py -3.12 -B`, Pillow and NumPy. All are 1920 × 1080. Times include milliseconds. Use top-left origin, inclusive ink endpoints, Pillow L < 155 in x=370..1539, y=845..1013. Group consecutive occupied rows. W and H are first-line ink width and height, P is mean difference between consecutive line tops, V spans first to last ink row inclusive. P is rounded to 0.01 px. A dash indicates no interval, non-digit text or no fitted state. These are exact measurements under this mask. JPEG edges, bearings and different glyphs affect them. Do not treat ink height as the engine size.

D counts first-line digits only. Later lines have single markers. Count separated column runs where possible and check dense sequences using repeated 1234567890 blocks and the last digit. For instance 144 digits have only 123 separated runs. Comparing the repeated strips 130 digits apart gives a 1032 px displacement there and 774 px at 145. q is a proposed state label.

|Time|D|Lines|W px|H px|P px|V px|q|
|---|---:|---:|---:|---:|---:|---:|---:|
| 17-56-28-018 | - | 1 | 264 | 30 | - | 30 | - |
| 17-56-33-028 | - | 1 | 438 | 50 | - | 50 | - |
| 18-01-54-778 | 58 | 1 | 1097 | 23 | - | 23 | - |
| 21-40-53-288 | 57 | 1 | 1127 | 24 | - | 24 | 23 |
| 21-40-55-493 | 57 | 3 | 1127 | 24 | 50.5 | 125 | 23 |
| 21-40-59-890 | 57 | 4 | 957 | 20 | 44.67 | 153 | 19 |
| 21-41-04-836 | 59 | 3 | 1108 | 22 | 47.0 | 117 | 21 |
| 21-41-07-676 | 60 | 3 | 1127 | 22 | 47.0 | 117 | 21 |
| 21-41-09-916 | 60 | 4 | 1008 | 20 | 44.67 | 153 | 19 |
| 21-41-12-184 | 66 | 3 | 1109 | 20 | 44.5 | 109 | 19 |
| 21-41-13-524 | 67 | 3 | 1126 | 20 | 44.5 | 109 | 19 |
| 21-41-15-637 | 67 | 4 | 1126 | 20 | 44.67 | 153 | 19 |
| 21-41-22-682 | 67 | 3 | 1126 | 20 | 44.5 | 109 | 19 |
| 21-41-25-147 | 68 | 3 | 1076 | 18 | 41.5 | 101 | 17 |
| 21-41-26-966 | 72 | 3 | 1139 | 18 | 41.5 | 101 | 17 |
| 21-41-28-589 | 72 | 4 | 1139 | 18 | 41.33 | 142 | 17 |
| 21-41-31-145 | 72 | 5 | 854 | 14 | 35.5 | 156 | 13 |
| 21-41-35-795 | 95 | 3 | 1128 | 14 | 35.5 | 85 | 13 |
| 21-41-37-991 | 96 | 4 | 1140 | 14 | 35.67 | 121 | 13 |
| 21-41-39-682 | 96 | 5 | 1140 | 14 | 35.5 | 156 | 13 |
| 21-41-42-097 | 96 | 6 | 760 | 10 | 29.8 | 158 | 9 |
| 21-41-48-222 | 114 | 3 | 1128 | 11 | 32.5 | 76 | 11 |
| 21-41-50-227 | 115 | 3 | 1138 | 11 | 32.5 | 76 | 11 |
| 21-41-51-595 | 115 | 4 | 1138 | 11 | 32.67 | 109 | 11 |
| 21-41-52-978 | 115 | 5 | 1138 | 11 | 32.5 | 142 | 11 |
| 21-41-54-827 | 115 | 6 | 911 | 10 | 29.8 | 158 | 9 |
| 21-42-01-364 | 115 | 3 | 1138 | 11 | 32.5 | 76 | 11 |
| 21-42-04-308 | 140 | 3 | 1109 | 10 | 30.0 | 70 | 9 |
| 21-42-05-938 | 144 | 3 | 1141 | 10 | 30.0 | 70 | 9 |
| 21-42-10-202 | 145 | 3 | 861 | 7 | 27.0 | 60 | 7 |

### Frame geometry

Scan bright interior (L > 195) through y=930 and x=1100, ignoring interior text holes. The Normal speech comparison gives x=312..1608 and y=817..1016 (1297 × 200 on these cuts). Emphasis gives x=296..1622 and y=813..1024 (1327 × 212). Its scalloped edge varies from x=308..1610 at y=910 to 314..1604 at y=970. These cuts describe visible fill, not a rectangular clipping contract. The comparison heights 30 and 50 give a 1.67 ratio, with no isolated window-only intervention.

All 27 late images have x=312..1608 at y=930, including the five- and six-line cases. The earlier 58-digit frame has x=307..1613 and bottom y=1020 at x=1100 versus 1014 in the late first frame. Its advance is 760/40=19 px versus 754/40=18.85 at 59. It supports shrink near 58 but cannot establish the exact same-frame breakpoint. Cause of the geometry difference is unknown.

## A falsifiable fit at S = 23

For each row below, a is estimated advance per digit in screen pixels. The repeated-digit measurements cluster near multiples of 0.9925 px. Use u as the rounded count of those units. These coefficients are empirical. q indexes a convenient odd-number ladder anchored at 23. Neither the unit nor the ladder is a recovered native constant.

|q|u|a ≈ 0.9925u|Ink H|Capacity floor(1152/u)|Max lines floor(120/(q+11))|
|---:|---:|---:|---:|---:|---:|
|23|20|19.85|24|57|3|
|21|19|18.86|22|60|3|
|19|17|16.87|20|67|4|
|17|16|15.88|18|72|4|
|13|12|11.91|14|96|5|
|11|10|9.93|11|115|5|
|9|8|7.94|10|144|6|
|7|6|5.96|7|192*|6*|

*The last row has only 145 × 3 evidence. Intermediate states such as 15 may exist. No horizontal samples cover 73–94, 97–113 or 116–139. Avoid inferring the next adjacent jump from gaps.*

For the longest digit run D and L explicit lines, choose the largest listed q satisfying both inequalities.

```
D × u(q) ≤ 1152
L × (q + 11) ≤ 120
predicted advance width = 0.9925 × D × u(q)
predicted pitch = 1.48 × (q + 11) px
```

If none fits, return unknown. The horizontal budget has a feasible range [1152,1156) in this normalization. 144×8 and 96×12 require at least 1152, while 68×17 excludes 1156. The chosen lower endpoint corresponds to 1143.36 px of advance. For height, 4×30, 5×24 and 6×20 all give 120. Four lines at q=21 would require 128. Thus [120,128) fits this ladder, with 120 corresponding to 177.6 px. A hidden q=15 could tighten that range. The pitch intercept 11 is a fitted offset containing possible leading and padding. It does not identify command 123's value. Last-line padding and a height test on ink span remain alternatives.

**Check.** For each of the 27 rows from 21-40-53 onward, select q using only D and L. Match the lookup H against measured H and compare predicted advance with W. Python assertions passed for 27/27 states, zero mismatches. Maximum absolute advance-to-ink difference was 4.733 px rounded, and maximum pitch residual was 0.40 px over 26 multiline rows. This is calibration on the same observations, with repeated cases. It is not independent validation. The earlier 58-digit image would predict q=21, H=22 and advance 1093.735 px versus observed H=23 and W=1097.

**Mechanism.** At 67→68 digits the text gets narrower despite adding a digit, H falls 20→18 and P falls 44.5→41.5. At 144→145 H falls 10→7. Pure width-only compression cannot explain these. Smooth proportional fit to a fixed width would keep the longest lines near the limit, unlike the 1141→861 drop. Discrete size changes or quantized uniform scale are strongly supported. Screenshots cannot tell whether mFinalFontSize changes, mScale is quantized, or width adjustment is also applied. Interop field names alone cannot decide.

## Moving the thresholds with font size

Let S be command 36, w the window, y the spacing command state and F(S,w) the candidate rendered sizes in descending order. A practical general formula uses the actual advances A for a whole line, measured pitch P and one-line layout height B, all in matching client coordinates.

```
C(f,w) = floor(W(w) / a_digit(f,w))                 # uniform digits only
M(f,w,y) = 1 + floor((H(w) - B(f,w)) / P(f,w,y))   # zero if B > H
f* = first f in F(S,w) with max_i A(line_i,f,w) ≤ W(w) and L ≤ M(f,w,y)
```

For the fitted full-pitch convention B=P. Test a signed additive spacing term P=P0+k(y−y0) only after measuring k and the baseline. If the client adds gaps only between lines, use B=P0. Changing S can move the first threshold, skip states already too tall, or leave the final state unchanged when both requests shrink to the same size.

As an explicitly provisional alternative, assume all advances at each **relative** tier grow by S/23. Then C_j(S)=floor(1152×23/(u_j×S)). This gives the following horizontal-only experiment, before checking height.

|Requested S|First capacity|Second|Third|Fourth|
|---:|---:|---:|---:|---:|
|23|57|60|67|72|
|28|47|49|55|59|
|38|34|36|41|43|
|50|26|27|31|33|
|60|22|23|25|27|

Do not ship these extrapolations as limits. Even at 23, simply scaling the first advance by 21/23 gives 18.12 px versus observed 18.85. Raster rounding matters. A competing fixed ladder keeps capacities tied to absolute f and varies only the starting point. For example, at S=38 a fixed two-unit decrement to 36 with proportional advances predicts capacity 36, while the relative second tier predicts 36 too. Test farther down the ladder as well as the first transition.

## Smallest useful follow-up captures

1. Same settled Normal frame, S=23, three lines, 58 digits. Add 61 and 73 to test the second edge and missing state. Keep font, scene, resolution, box animation phase and spacing fixed. Use the same repeating digits.
2. Normal S=38, one line of 34 then 35 digits. Repeat at S=50 with 26 then 27. These bracket the provisional first edge. If neither changes, search outward and bisect. Add a short identical string at one and four lines per size to isolate vertical pressure. A second transition at 38 (36/37) tests the next tier. One photo cannot validate a whole ladder.
3. At S=23 use the identical 57-digit three-line sample in Feeling and Emphasis. Bracket each first jump separately if either differs. Record actual 85 and 36 commands. For 123, repeat a short three-line baseline with a known nonzero delta, then test the four-line boundary. A second delta tests linearity. Record command order and whether state was restored. If available, a runtime readout of final size, scales, label bounds and pitch at one transition would resolve more than extra static shots.

## Misora design and verification plan

**Replace the calculation behind a compatibility adapter.** In core/ruler_tiers.py preserve compute_dialogue_tier and its existing palette and return keys for legacy callers. Add a pure evaluator over an immutable calibration profile and resolved command state. Return separate horizontal, vertical and selected states, capacity, confidence, and raw character boundaries per line. Keep the old 54/59/66/74 profile available for comparison. The observed ladder explains why 54 is conservative, 60 still fits the second state, 67 the third and 72 the fourth. Four lines alone select the 67-capacity state at 57 or 60 digits. The 72-capacity state is driven by width at 72. Five lines drive 72 digits to the same state as 95/96, far beyond the old 75+ bucket. Six lines at 96 or 115 match the 144 state.

**Use the same result everywhere.** MisoraApp owns _measure_dialogue_metrics (misora.py:9884), _update_char_overflow_indicator (9975), highlights and canvas. Retain the six legacy metrics, raw indices, placeholder expansion and tag handling. Remove hardcoded tier_widths[59] from the new path. Use core/font_manager.py and the selected Tk font for editor coordinates only. Map client thresholds to editor positions via reference runs. Calibrate proportional text with actual whole-string advances including punctuation, fallback fonts and rich text. Mark approximations and unknown command states explicitly. Invalidate on text, upstream command, undo, profile, font or DPI changes. Leave core/word_wrap.py and explicit line breaks unchanged.

**Separate the two axes.** _draw_single_pixel_ruler (10107) starts its background bands at x54. Its active capacity rectangle starts at x0 and spans ch−3 to ch−1. It can cover the safe-zone baseline. The source does not show a full-height Tier 1 rectangle being erased. Reserve a separate bottom lane for the selected capacity, explicitly paint the safe band, then ticks and labels. Keep vertical pressure in the gutter. In _apply_overflow_highlights (10038) ln>=4 currently colors the whole row and line_count<=3 suppresses Tier 2 even on earlier lines. Compute horizontal spans on every line, use disjoint tags, and show vertical pressure via gutter or underline. Test 3→4→5→3 with a 60-digit first line and a long fourth line, both themes, zoom changes and selection priority. Verify canvas coordinates and tag ranges plus live Tk appearance. No fresh UI reproduction claimed.

**Expose official names without changing the wire format.** Phase one adds a read-only numeric registry for all verified enum names 0..126 with provenance and unknown-ID fallback. Display e.g. “41 WINDOW_VISIBLE” with legacy alias bloom in the inspector. Keep core/story_ast.py _CMD_MAP, _INV_CMD_MAP and the uniqueness guard at 237–239 intact. Preserve cmd_36, legacy tokens, raw bytes, escapes, argument order, duplicate names and unknown records when saving .v2.txt or bundles. Never resolve a display label through the legacy inverse map.

**Resolve state before enabling edits.** Phase two walks active records in execution order and attaches immutable before/after snapshots to print segments. Retain provenance and unknowns at branches, resets, mixed segments and window switches. Distinguish explicit 23 from unknown initial state. Decode 36 and 85 argument zero, 1 Normal, 2 Feeling, 3 Emphasis. Track 41 visibility separately. Display 113 TEXT_COLOR, 121 TEXT_OFFSET, 122 TEXT_START and 123 TEXT_SPACING_Y as raw argument lists until schemas and persistence are proven. Do not infer argument meanings from names. Support preview overrides without writing commands.

**Gate writes individually.** Phase three allows validated existing argument edits first. Show affected downstream boxes. A local override requires known prior state, legal insertion and restoration points, verified ordering, and one host undo transaction. Block ambiguous paths. Preserve PA-04 source and continuation relationships, scan_continuation_hazards, artificial tags, descriptor hashes and registry round trips. Never clone control commands into every continuation or restore before the last linked print. Recompute derived state after insert, delete, undo and reload. Test byte-identical untouched exports, isolated argument diffs, aliases, unknown IDs, visibility ordering, branching and save/reopen of continuations. Disable the new profile and inspector to roll back without rewriting stories.

## Scope and reproducibility

Read-only research. No editor tests, source changes or PR. The focused existing ruler expectations in tests/test_v15_s02_fonts_ruler_metrics.py:146 onward belong to the legacy profile. Recheck the new profile with the table above and independent captures before promoting defaults. To reproduce the mask and model check, run the following from Windows Python 3.12 with -B. The input digit counts are the audited table labels, not connected-component counts.

```python
from PIL import Image
import glob,numpy as np,io,base64
fs=sorted(glob.glob('D:/A/Misora/Research/*.jpg'))
def im(i):return Image.open(fs[i])
def runs(v):
 x=np.flatnonzero(v)
 return [(int(a[0]),int(a[-1])) for a in np.split(x,np.where(np.diff(x)>1)[0]+1) if len(a)]
for i,f in enumerate(fs):
 assert len(fs)==30
 assert im(i).size==(1920,1080)
 a=np.array(im(i).convert('L'))
 mask=a[845:1014,370:1540]<155
 rr=runs(mask.any(1))
 lines=[]
 for s,e in rr:
  xs=runs(mask[s:e+1].any(0))
  lines.append((s+845,e-s+1,xs[0][0]+370,xs[-1][1]-xs[0][0]+1,len(xs)))

 n=[0,0,58,57,57,57,59,60,60,66,67,67,67,68,72,72,72,95,96,96,96,114,115,115,115,115,115,140,144,145][i]
 l=len(lines)
 q=next((q for q,u in zip([23,21,19,17,13,11,9,7],[20,19,17,16,12,10,8,6]) if n*u<=1152 and l*(q+11)<=120),None)
 y,h,x,w,c=lines[0]
 span=lines[-1][0]+lines[-1][1]-y
 pitch=round((lines[-1][0]-y)/(l-1),2) if l>1 else '-'
 if i>=3:
  assert h=={23:24,21:22,19:20,17:18,13:14,11:11,9:10,7:7}[q]
  assert abs(w-n*dict(zip([23,21,19,17,13,11,9,7],[20,19,17,16,12,10,8,6]))[q]*.9925)<7
 print('|',f[-16:-4],'|',n or '-','|',l,'|',w,'|',h,'|',pitch,'|',span,'|',q if i>=3 else '-','|')
```

