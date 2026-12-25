#!/bin/bash
# build.sh CAR OUT.mp4 MUSIC.wav [DELAY] : 描いたコマに文字と音を重ねて1本にする（ffmpeg が必要）
set -euo pipefail
cd "$(dirname "$0")"
C=${1:?CAR=opus|sonnet|glm}; OUT=${2:?OUT.mp4}; M=${3:?MUSIC.wav}; PY=${PY:-python}
mkdir -p seg music
IDS=$("$PY" -c "import one_$C as S;print(*S.ORDER)" | tr -d '\r')
echo $IDS | tr ' ' '\n' | xargs -P "${JOBS:-4}" -I{} "$PY" one_titles.py "$C" seg {} "seg/${C}_{}.mp4"
for s in $IDS; do echo "file '${C}_$s.mp4'"; done > "seg/$C.txt"
"$PY" sfx_one.py "$C" "music/${C}_mix.wav" "$M" "${4:-0.3}"
ffmpeg -y -v error -nostdin -f concat -safe 0 -i "seg/$C.txt" -i "music/${C}_mix.wav" -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 256k -ar 48000 -af loudnorm=I=-15:TP=-1.5 -movflags +faststart -shortest "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 "$OUT"
