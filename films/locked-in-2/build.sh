#!/bin/sh
# Rebuild: sh build.sh (JOIN=1 only re-joins picture and sound). Needs the Lemo-Opuscar library in $LIB (default /root/lemo-opuscar)
set -e; HERE=$(cd "$(dirname "$0")" && pwd); LIB=${LIB:-/root/lemo-opuscar}
"$LIB/.venv/bin/python" "$HERE/audio/sound.py"
[ -n "$JOIN" ] || (cd "$LIB" && LEMO_ANGLE=${LEMO_ANGLE:-swiftshader} node core/render/video.mjs "$HERE" --fps 30 --workers 4 --size 1080x1920 --out "$HERE/out/video.mp4")
ffmpeg -v error -y -i "$HERE/out/video.mp4" -i "$HERE/out/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 16 -maxrate 24M -bufsize 36M -pix_fmt yuv420p -af "volume=${GAIN:--3.8}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=80,aresample=48000" -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$HERE/locked-in-screen-time-voice.mp4"
