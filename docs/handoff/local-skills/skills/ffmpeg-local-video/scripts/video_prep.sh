#!/usr/bin/env bash
# video_prep.sh -- turn a local video into material Claude can actually read.
#
# Emits, into OUTDIR:
#   sheet.png        one contact sheet (fast structural overview, ~3.9k tokens)
#   frame_<ms>.jpg   sampled frames, FILENAME IS THE SOURCE TIMESTAMP IN MILLISECONDS
#   manifest.tsv     frame file -> timestamp (ms, and h:mm:ss.mmm)
#   audio16k.wav     only with --audio (16 kHz mono PCM, what every whisper wants)
#
# Every non-obvious choice here was measured, not assumed. See references/measurements.md.
set -euo pipefail

die() { echo "video_prep: $*" >&2; exit 1; }

MODE=balanced; OUTDIR=""; WANT_AUDIO=0; SRC=""; SHEET_ONLY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --audio) WANT_AUDIO=1; shift ;;
    --sheet-only) SHEET_ONLY=1; shift ;;
    cheap|balanced|thorough) MODE="$1"; shift ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    *) if [ -z "$SRC" ]; then SRC="$1"; elif [ -z "$OUTDIR" ]; then OUTDIR="$1"; fi; shift ;;
  esac
done
[ -n "$SRC" ] || die "usage: video_prep.sh <video|url> [cheap|balanced|thorough] [outdir] [--audio] [--sheet-only]"

command -v ffmpeg  >/dev/null || die "ffmpeg not on PATH"
command -v ffprobe >/dev/null || die "ffprobe not on PATH"

OUTDIR="${OUTDIR:-./video_prep_out}"
mkdir -p "$OUTDIR" || die "cannot create outdir: $OUTDIR"
OUTDIR="$(cd "$OUTDIR" && pwd)"

# ---- remote URL -> download first -------------------------------------------
case "$SRC" in
  http://*|https://*)
    command -v yt-dlp >/dev/null || die "yt-dlp not on PATH; needed for URLs"
    echo "video_prep: downloading $SRC" >&2
    yt-dlp -f "bv*[height<=1080]+ba/b[height<=1080]/b" -o "$OUTDIR/source.%(ext)s" "$SRC" >&2 \
      || die "yt-dlp failed"
    SRC="$(ls -1 "$OUTDIR"/source.* 2>/dev/null | head -1)"
    [ -n "$SRC" ] || die "yt-dlp produced no file"
    ;;
esac
[ -f "$SRC" ] || die "no such file: $SRC"
SRC="$(cd "$(dirname "$SRC")" && pwd)/$(basename "$SRC")"

# ---- probe. A file that is not a video must fail HERE, loudly. --------------
# NOTE the trailing `|| true` on every probe: under `set -euo pipefail` a failing
# ffprobe aborts the script instantly and SILENTLY, before die() can say why.
DUR="$(ffprobe -v error -select_streams v:0 -show_entries format=duration -of csv=p=0 "$SRC" 2>/dev/null | head -1 | tr -d '\r' || true)"
case "$DUR" in ''|N/A|0|0.*[!0-9]*) DUR="" ;; esac
[ -n "$DUR" ] || die "not a readable video (no duration): $SRC"
VDIM="$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$SRC" 2>/dev/null | head -1 | tr -d '\r' || true)"
[ -n "$VDIM" ] || die "no video stream in: $SRC"
HAS_AUDIO="$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$SRC" 2>/dev/null | head -1 || true)"
SRCW="${VDIM%%,*}"; SRCH="${VDIM##*,}"
# Total decodable frames. Caps the budget: a 1-frame video must yield 1 frame,
# not N duplicates of it (measured: fps= on a 1-frame source emitted 24 byte-
# identical JPEGs, i.e. 24x the tokens for zero extra information).
NAVAIL="$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$SRC" 2>/dev/null | head -1 | tr -d '\r' || true)"
case "$NAVAIL" in ''|N/A|*[!0-9]*) NAVAIL="" ;; esac

# ---- mode -> frame budget ----------------------------------------------------
# Fix TOTAL frame count, not fps: token cost then depends only on N, so a 2-min
# and a 30-min clip land in the same budget -- only temporal density changes.
# Token cost = ceil(w/28)*ceil(h/28) per frame (validated against Anthropic's
# published worked examples). Widths chosen to stay <=2000px, because a request
# with >20 images REJECTS any image whose dimension exceeds 2000.
case "$MODE" in
  cheap)    NFRAMES=24; FW=854;  FH=480 ;;
  balanced) NFRAMES=32; FW=1280; FH=720 ;;
  thorough) NFRAMES=96; FW=1280; FH=720 ;;
esac
# Never ask for more frames than the source actually has.
if [ -n "$NAVAIL" ] && [ "$NAVAIL" -gt 0 ] && [ "$NAVAIL" -lt "$NFRAMES" ]; then
  NFRAMES="$NAVAIL"
fi
# Never UPSCALE: enlarging a small frame costs tokens quadratically and adds
# no information. min() clamps the target to the source's own dimensions.
FW="$(awk -v a="$FW" -v b="$SRCW" 'BEGIN{print (a<b?a:b)}')"
FH="$(awk -v a="$FH" -v b="$SRCH" 'BEGIN{print (a<b?a:b)}')"

# interval floor G: never go longer than G seconds without a frame
G="$(awk -v d="$DUR" -v n="$NFRAMES" 'BEGIN{g=d/n; if(g<0.2)g=0.2; if(g>30)g=30; printf "%.4f", g}')"

cd "$OUTDIR" || die "cannot cd to $OUTDIR"
# An ffmpeg filtergraph cannot take a Windows absolute path -- the drive-letter
# colon breaks the parser. Everything below therefore uses relative names only.
[ -f arial.ttf ] || { for f in /c/Windows/Fonts/arial.ttf /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf; do
  [ -f "$f" ] && cp "$f" ./arial.ttf && break; done; }
FONT_OK=0; [ -f arial.ttf ] && FONT_OK=1

rm -f frame_*.jpg manifest.tsv sheet.png

# ---- frame selection ---------------------------------------------------------
# Hybrid, three ORed terms. Measured 6/6 on hard cuts AND 6/6 on a slow pan,
# where pure scene detection returned ZERO frames at every threshold 0.1-0.5:
#   eq(n,0)                      always take frame 0 -- gt(scene) has no
#                                predecessor there, so it can NEVER fire on it
#   gt(scene,0.3)                take real cuts (free when there are none)
#   gte(t-prev_selected_t,G)     the floor: never worse than uniform sampling
SEL="select='eq(n,0)+gt(scene,0.3)+gte(t-prev_selected_t,${G})'"
SCALE="scale=${FW}:${FH}:force_original_aspect_ratio=decrease"

# -enc_time_base 1/1000 + -frame_pts 1 => filename is EXACT MILLISECONDS.
# -fps_mode passthrough is NOT optional: without it ffmpeg fills a CFR 1000fps
# timeline and writes tens of thousands of files.
extract() {
  ffmpeg -y -hide_banner -loglevel error -i "$SRC" \
    -vf "$1" -fps_mode passthrough -enc_time_base 1/1000 -frame_pts 1 \
    -q:v 3 "frame_%d.jpg" 2>/dev/null || return 1
}
extract "${SEL},${SCALE}" || die "frame extraction failed"

COUNT="$(ls -1 frame_*.jpg 2>/dev/null | wc -l | tr -d ' ')"
# Sanity floor: scene-detect and keyframe strategies can legitimately return
# almost nothing, and that failure is invisible unless you count.
if [ "$COUNT" -lt 4 ]; then
  echo "video_prep: selector returned $COUNT frames, falling back to uniform" >&2
  rm -f frame_*.jpg
  FPS="$(awk -v d="$DUR" -v n="$NFRAMES" 'BEGIN{r=n/d; if(r<=0)r=1; printf "%.6f", r}')"
  extract "fps=${FPS},${SCALE}" || die "uniform fallback failed"
  COUNT="$(ls -1 frame_*.jpg 2>/dev/null | wc -l | tr -d ' ')"
fi
[ "$COUNT" -gt 0 ] || die "no frames produced"

# Trim to budget (keep an even temporal spread, never a truncated head).
if [ "$COUNT" -gt "$NFRAMES" ]; then
  ls -1 frame_*.jpg | sort -t_ -k2 -n | awk -v keep="$NFRAMES" -v tot="$COUNT" \
    'BEGIN{step=tot/keep} { if (int(NR*keep/tot) == int((NR-1)*keep/tot)) print }' | while read -r f; do rm -f "$f"; done
  COUNT="$(ls -1 frame_*.jpg 2>/dev/null | wc -l | tr -d ' ')"
fi

# ---- manifest: filename ms is the source timestamp --------------------------
{
  printf 'file\tms\ttimestamp\n'
  ls -1 frame_*.jpg | sort -t_ -k2 -n | while read -r f; do
    ms="${f#frame_}"; ms="${ms%.jpg}"
    printf '%s\t%s\t%s\n' "$f" "$ms" \
      "$(awk -v m="$ms" 'BEGIN{s=m/1000; printf "%d:%02d:%06.3f", int(s/3600), int((s%3600)/60), s%60}')"
  done
} > manifest.tsv

# ---- contact sheet: one image, whole-video structure -------------------------
# Sized to <=2000px long edge: anything larger is downscaled before the model
# sees it, so extra pixels are pure waste. Label fontsize ~10% of cell height.
SN="$(awk -v c="$COUNT" 'BEGIN{n=int(sqrt(c)); if(n*n<c)n++; if(n<1)n=1; if(n>10)n=10; print n}')"
CELLW="$(awk -v n="$SN" 'BEGIN{print int(2000/n)}')"
CELLH="$(awk -v cw="$CELLW" -v d="$VDIM" 'BEGIN{split(d,a,","); h=int(cw*a[2]/a[1]); if(h<1)h=1; print h}')"
FS="$(awk -v h="$CELLH" 'BEGIN{f=int(h*0.10); if(f<10)f=10; print f}')"
SHEET_FPS="$(awk -v d="$DUR" -v n="$((SN*SN))" 'BEGIN{r=n/d; if(r<=0)r=1; printf "%.6f", r}')"

if [ "$FONT_OK" = 1 ]; then
  LBL=",drawtext=fontfile=arial.ttf:text='%{pts\\:hms}':x=4:y=4:fontsize=${FS}:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=2"
else
  LBL=""
fi
ffmpeg -y -hide_banner -loglevel error -i "$SRC" \
  -vf "fps=${SHEET_FPS},scale=${CELLW}:${CELLH}${LBL},tile=${SN}x${SN}" \
  -frames:v 1 sheet.png 2>/dev/null || echo "video_prep: sheet failed (non-fatal)" >&2

[ "$SHEET_ONLY" = 1 ] && rm -f frame_*.jpg

# ---- audio -------------------------------------------------------------------
if [ "$WANT_AUDIO" = 1 ]; then
  if [ -z "$HAS_AUDIO" ]; then
    echo "video_prep: no audio stream in source; skipping audio16k.wav" >&2
  else
    ffmpeg -y -hide_banner -loglevel error -i "$SRC" -vn -ac 1 -ar 16000 \
      -c:a pcm_s16le audio16k.wav 2>/dev/null || echo "video_prep: audio extract failed" >&2
  fi
fi

# ---- summary -----------------------------------------------------------------
NF="$(ls -1 frame_*.jpg 2>/dev/null | wc -l | tr -d ' ')"
echo "---"
echo "source     : $SRC"
printf 'duration   : %.2fs   (%s)\n' "$DUR" "$VDIM"
echo "mode       : $MODE  (target ${NFRAMES} frames @ ${FW}x${FH})"
echo "outdir     : $OUTDIR"
[ -f sheet.png ] && echo "sheet.png  : ${SN}x${SN} grid -> READ THIS FIRST (whole-video structure, ~1 image)"
[ "$NF" -gt 0 ] && echo "frames     : $NF x frame_<ms>.jpg  -- filename IS the timestamp in milliseconds"
[ -f manifest.tsv ] && echo "manifest   : manifest.tsv"
[ -f audio16k.wav ] && echo "audio      : audio16k.wav (16kHz mono; transcribe separately, see SKILL.md)"
echo "---"
echo "Suggested order: read sheet.png to locate what matters, then read only the"
echo "frame_<ms>.jpg you need. For full detail at one moment:"
echo "  ffmpeg -ss <seconds> -i \"$SRC\" -frames:v 1 -q:v 2 detail.png"
