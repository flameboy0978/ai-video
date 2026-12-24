#!/bin/sh
# Rebuild the film: bash build.sh   (JOIN=1 only re-joins the rendered picture and sound). Needs the Lemo-Opuscar library in $LIB.
set -e; HERE=$(cd "$(dirname "$0")" && pwd); LIB=${LIB:-/root/lemo-opuscar}
if [ -z "$JOIN" ]; then
python3 "$HERE/tools/fetch.py"; "$LIB/.venv/bin/python" "$HERE/audio/mix.py"
(cd "$LIB" && LEMO_ANGLE=${LEMO_ANGLE:-swiftshader} node core/render/video.mjs "$HERE" --fps 30 --workers 4 --size 1920x1080 --out "$HERE/out/video.mp4")
fi
ffmpeg -v error -y -i "$HERE/out/video.mp4" -i "$HERE/out/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -af "volume=${GAIN:-1.0}dB,aresample=192000,alimiter=limit=0.78:level=false:attack=2:release=60,aresample=48000" -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$HERE/flameland-intro.mp4"
