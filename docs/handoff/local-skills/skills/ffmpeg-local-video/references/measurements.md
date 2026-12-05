# Measurements behind the defaults

Everything here was measured on this machine (ffmpeg 8.1.1, Windows 11) against a
purpose-built ground-truth video: 30 s, 640x480, 10 fps, **6 hard cuts at exactly
0/5/10/15/20/25 s**, each scene a distinct colour with "SCENE N" burned in — so a
frame claimed to be at time `t` must show scene `floor(t/5)+1`. That is checkable,
and it is how every claim below was verified.

## 1. Frame selection: the hybrid wins, and pure scene detection is a trap

| Strategy | Result on hard cuts | Result on a slow pan |
|---|---|---|
| `fps=1/5` uniform | 6/6, 0 FP, 0 FN (but only because 5 s happened to match the scene period) | even coverage, degrades gracefully |
| `select='gt(scene,T)'` | **best case 4/6** at any T in 0.1–0.5 | **0 frames at every threshold** |
| `thumbnail=N` | 6/6 coverage but never lands on a cut | even coverage |
| `-skip_frame nokey` | 2/6 — keyframes were at 0 s and 25 s only | 2 frames |
| **hybrid (below)** | **6/6, 0 FP, 0 FN** | **6/6** |

```
select='eq(n,0)+gt(scene,0.3)+gte(t-prev_selected_t,G)'
```

Three ORed terms, each non-negotiable:

- **`eq(n,0)`** — `gt(scene,…)` has no predecessor frame at n=0, so it can **never**
  fire there. Without this you lose t=0 on every video. This is the single most
  common bug in copy-pasted ffmpeg scene-extraction recipes.
- **`gte(t-prev_selected_t,G)`** — the interval floor. Converts scene detection from
  "may return nothing" into "never worse than uniform", and dedupes so a cut landing
  just after an interval pick doesn't double-sample.
- **`gt(scene,0.3)`** — free when there are no cuts, exact boundaries when there are.
  0.3 not because it recovered the cuts (nothing did) but because false positives
  were **zero at every threshold 0.1–0.5**, so T only trades recall.

### Why scene detection missed cuts — a real, generalizable limit
ffmpeg's scene metric is **luma-based**. The t=5 s cut (red → ffmpeg `green`, which
is `0,128,0`) has **identical mean luma Y=80 on both sides**. `scdet` scored it
0.072 vs 15–65 for the other cuts. Catching it needs T ≤ 0.001, which would fire on
sensor noise in any real footage. **An equal-luminance colour cut is invisible to
this filter.** On a slow pan, where content changes 100% end-to-end with no cut, max
score was ~0.003 in select units — scene detection is not merely worse there, it is
*inert*.

## 2. Timestamps: `-frame_pts 1` alone is actively dangerous

| Method | Verdict |
|---|---|
| `showinfo` as the **last** filter | always correct; `pts_time` in seconds; must be regex-parsed off stderr |
| `-frame_pts 1` **alone** | **WRONG.** Writes ticks in the muxer's timebase. With `fps=1/5` it emitted `0,1,2,3,4,5` — indistinguishable from a frame index, silently misread as seconds |
| `settb=1/1000` in the graph | **no effect**; muxer renegotiates the timebase afterwards |
| **`-enc_time_base 1/1000 -frame_pts 1`** | **correct — filenames are exact milliseconds** |
| `drawtext=text='%{pts\:hms}'` | the only channel a vision model can read; survives renaming and re-encoding |

**Trap:** `-enc_time_base` requires `-fps_mode passthrough`. Without it ffmpeg fills
a CFR 1000 fps timeline — a 30 s clip wrote **30,000 files**.

Use both channels: millisecond filenames *and* the burn-in on the contact sheet.

## 3. Contact sheets

Per-image canvas is capped at **2000px on the long edge** — anything larger is
downscaled before the model sees it, so extra pixels are pure waste.

| Sheet | Frames | Dimensions | Tokens | vs separate frames |
|---|---|---|---|---|
| 4x4 | 16 | 2000x1500 | ~3,888 | 16 separate @854x480 = 8,928 |
| 8x8 | 64 | 1568x1176 | ~2,376 | 64 separate = 35,712 |
| **10x10** | **100** | **2000x1500** | **~3,888** | 100 separate = 55,800 — **14x more** |

One 10x10 sheet gives 0.30 s temporal resolution for ~3,900 tokens. **But it loses
on detail questions** — cells are 0.31x linear resolution, so OCR, faces and small
objects are gone regardless of token spend. Hence the two-pass shape: sheet to
locate, `-ss` full-res pull to inspect.

### Text legibility in a cell (measured blind, answer key withheld)
Cap height ≈ `0.72 * fontsize * (cell_height / source_height)`.

- **≥ ~5px cap** — reliable for *constrained, known* strings (timestamps, scene IDs)
- **≥ ~12px cap** — required for *arbitrary* text you must actually read

The blind ladder scored 9/9 down to 3.9px, but only for a 1-of-6 digit in a known
word on flat high-contrast colour with no codec noise. Do not generalize that to
real footage. For 1080p source with ~30px subtitle text, staying OCR-able needs
`cell_height ≥ 432px`, which on a 2000x1500 canvas allows only a 4x3 grid.

Set label `fontsize ≈ 10% of cell height` and keep `box=1:boxcolor=black@0.65` —
without the box, white labels are unreadable on yellow/cyan scenes.

## 4. Token arithmetic

`tokens = ceil(width/28) * ceil(height/28)` — validated against **all 6** of
Anthropic's published worked examples (64, 1296, 1521, 2691, 3888, 4784), exact
match on every row. The older `(w*h)/750` shortcut is within ±4% on small images but
**131% high on 4K**, because it ignores the token cap entirely.

| Resize to | Tokens/frame | 24 | 32 | 96 |
|---|---|---|---|---|
| 854x480 | 558 | **13,392** | 17,856 | 53,568 |
| 1280x720 | 1,196 | 28,704 | **38,272** | **114,816** |
| 1920x1080 | 2,691 | 64,584 | 86,112 | 258,336 |

Caps: 2576px long edge / 4,784 tokens (Opus 4.7+, Sonnet 5); 1568px / 1,568 tokens
on earlier models. **>20 images in one request ⇒ no dimension may exceed 2000px, or
the request is rejected.** 32 MB total request cap; 120 frames at 2576px measured
29 MB base64, right at the cliff.

## 5. What was NOT tested

- Real-world footage. Every conclusion comes from two synthetic clips.
- Crossfades and dissolves (only hard cuts and one linear pan).
- Variable-frame-rate sources, where `fps=` and `prev_selected_t` may differ.
- Token counts against a live API — no key was available. The formula is anchored to
  Anthropic's published examples, not to an observed `usage.input_tokens`.
- Codec choice. On flat synthetic colour PNG beat JPEG at every quality; on a noise
  proxy JPEG was 3.4x *smaller*. **Pick the codec on real content, not on these.**
