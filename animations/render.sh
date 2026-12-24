#!/bin/bash
# Render the animation of one note: MP4 (1280x720, 30 fps), GIF for the README, still image.
# usage: animations/render.sh <folder in notes/> <SceneName> <time of the still image in seconds> [gif width] [gif fps]
# needs: Manim Community Edition 0.22 and ffmpeg on the PATH
set -euo pipefail
cd "$(dirname "$0")/.."
N=notes/$1; S=$2; T=$3; W=${4:-720}; F=${5:-15}
export PYTHONDONTWRITEBYTECODE=1   # no caches with local paths
export PYTHONPATH="$PWD/animations${PYTHONPATH:+:$PYTHONPATH}"
manim render --resolution 1280,720 --frame_rate 30 --disable_caching --media_dir media_build "$N/animation/scene.py" "$S"
V=$(find media_build/videos -name "$S.mp4" -path '*720p30*' -print0 | xargs -0 ls -t | head -1)
mkdir -p "$N/media"
ffmpeg -v error -y -i "$V" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart -an -map_metadata -1 "$N/media/animation.mp4"
ffmpeg -v error -y -i "$V" -vf "fps=$F,scale=$W:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 -map_metadata -1 "$N/media/animation.gif"
ffmpeg -v error -y -ss "$T" -i "$V" -frames:v 1 -map_metadata -1 "$N/media/still.png"
ls -la "$N/media"
