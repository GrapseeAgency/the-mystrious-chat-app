#!/usr/bin/env bash
set -euo pipefail

# Anuxeve Unicode — motion/sticker encoder.
#
# Inputs (committed drop-ins):
#   assets/renders/<name>/frame_%04d.png   512x512 RGBA PNG sequences
#                                          (Blender / C4D / After Effects)
#   assets/lottie-src/<id>.json            Lottie JSON (Tier 1, <35 KB target)
#   assets/rive-src/<id>.riv               Rive .riv  (Tier 1, <35 KB target)
#
# Outputs (gitignored, shipped in the build):
#   public/assets/motion/webp/<name>.webp  Transparent Animated WebP (primary)
#   public/assets/motion/apng/<name>.png   Transparent APNG (lossless fallback)
#   public/assets/motion/webm/<name>.webm  VP9/VP8 WebM — ONLY when a decoded
#                                          alpha check passes (see below)
#   public/assets/lottie/<id>.json         staged + JSON-validated
#   public/assets/rive/<id>.riv            staged
#
# Verify actual decoded pixels in every frame before publishing any format.
# WebM is only published when the default FFmpeg decoder preserves transparency.
#
# Usage: bash scripts/encode-motion.sh [renders_root] [motion_root] [fps]
#        defaults: assets/renders  public/assets/motion  30
#        (lottie-src / rive-src are resolved as siblings of renders_root;
#         staged outputs go to <motion_root>/../lottie and ../rive)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_ROOT="$(dirname "$SCRIPT_DIR")"
INPUT_ROOT="${1:-$APP_ROOT/assets/renders}"
OUTPUT_ROOT="${2:-$APP_ROOT/public/assets/motion}"
FPS="${3:-30}"
ASSETS_ROOT="$(dirname "$OUTPUT_ROOT")"            # public/assets
LOTTIE_SRC="$(dirname "$INPUT_ROOT")/lottie-src"
RIVE_SRC="$(dirname "$INPUT_ROOT")/rive-src"
TIER1_MAX_BYTES=35840                                # 35 KB

mkdir -p "$OUTPUT_ROOT/webp" "$OUTPUT_ROOT/apng" "$OUTPUT_ROOT/webm" \
         "$ASSETS_ROOT/lottie" "$ASSETS_ROOT/rive"

shopt -s nullglob
emitted_webm=0 withheld_webm=0
staging="$(mktemp -d "$OUTPUT_ROOT/.encode.XXXXXX")"
trap 'rm -rf "$staging"' EXIT
for seq_dir in "$INPUT_ROOT"/*/; do
  name="$(basename "$seq_dir")"
  [[ "$name" =~ ^[[:alnum:]_-]+$ ]] || { echo "Invalid motion name: $name" >&2; exit 1; }
  frames=("$seq_dir"frame_*.png)
  count="${#frames[@]}"
  [[ "$count" -gt 1 ]] || { echo "$name needs at least two frames" >&2; exit 1; }
  for ((i=1; i<=count; i++)); do
    printf -v expected 'frame_%04d.png' "$i"
    [[ -f "$seq_dir$expected" ]] || { echo "$name missing $expected" >&2; exit 1; }
  done
  echo "Encoding $name @ ${FPS}fps…"
  pattern="${seq_dir}frame_%04d.png"
  ffmpeg -y -loglevel error -framerate "$FPS" -i "$pattern" -vf 'scale=512:512,format=yuva420p' \
    -c:v libwebp_anim -q:v 82 -loop 0 "$staging/$name.webp"
  ffmpeg -y -loglevel error -framerate "$FPS" -i "$pattern" -vf 'scale=512:512,format=rgba' \
    -f apng -plays 0 "$staging/$name.png"
  node "$SCRIPT_DIR/emoji/verify-alpha.mjs" "$staging/$name.webp" webp 512 512 "$count"
  node "$SCRIPT_DIR/emoji/verify-alpha.mjs" "$staging/$name.png" ffmpeg 512 512 "$count"
  mv "$staging/$name.webp" "$OUTPUT_ROOT/webp/$name.webp"
  mv "$staging/$name.png" "$OUTPUT_ROOT/apng/$name.png"

  candidate="$staging/$name.webm"
  if ffmpeg -y -loglevel error -framerate "$FPS" -i "$pattern" -vf 'scale=512:512,format=yuva420p' \
       -c:v libvpx-vp9 -b:v 0 -crf 30 -auto-alt-ref 0 "$candidate" &&
     node "$SCRIPT_DIR/emoji/verify-alpha.mjs" "$candidate" ffmpeg 512 512 "$count"; then
    mv "$candidate" "$OUTPUT_ROOT/webm/$name.webm"
    emitted_webm=$((emitted_webm + 1))
  else
    rm -f "$OUTPUT_ROOT/webm/$name.webm"
    echo "Withheld WebM for $name: transparency did not survive decoding."
    withheld_webm=$((withheld_webm + 1))
  fi
done

# 4. Lottie JSON staging (validated; Tier 1 target <35 KB)
for f in "$LOTTIE_SRC"/*.json; do
  [[ -f "$f" ]] || continue
  id="$(basename "$f" .json)"
  if ! python3 -c 'import json,sys; json.load(open(sys.argv[1]))' "$f" 2>/dev/null \
     && ! node -e 'JSON.parse(require("fs").readFileSync(process.argv[1],"utf8"))' "$f" 2>/dev/null; then
    echo "ERROR: invalid JSON, skipping $f" >&2
    continue
  fi
  size="$(stat -c%s "$f")"
  if [[ "$size" -gt "$TIER1_MAX_BYTES" ]]; then
    echo "WARNING: $id.json is ${size}B (>35KB Tier 1 budget) — staged anyway, consider trimming."
  fi
  cp "$f" "$ASSETS_ROOT/lottie/${id}.json"
  echo "Staged lottie/${id}.json (${size}B)"
done

# 5. Rive staging (binary; Tier 1 target <35 KB)
for f in "$RIVE_SRC"/*.riv; do
  [[ -f "$f" ]] || continue
  id="$(basename "$f" .riv)"
  size="$(stat -c%s "$f")"
  if [[ "$size" -gt "$TIER1_MAX_BYTES" ]]; then
    echo "WARNING: $id.riv is ${size}B (>35KB Tier 1 budget) — staged anyway, consider trimming."
  fi
  cp "$f" "$ASSETS_ROOT/rive/${id}.riv"
  echo "Staged rive/${id}.riv (${size}B)"
done

echo "Motion encoding complete -> $OUTPUT_ROOT (webm emitted=${emitted_webm} withheld=${withheld_webm})"
