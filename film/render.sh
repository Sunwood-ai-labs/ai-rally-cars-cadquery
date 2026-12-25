#!/bin/bash
# render.sh CAR [WORKERS] : 1本の映像の全場面を短い仕事に分けて描く。描けたコマは飛ばすので、止めても続きから再開できる
# CAR=opus|sonnet|glm（KAGARI 86 / HITOKOBU DR41 / KIRISAME 13）
# 環境変数: BLENDER=Blender 4.5 の場所  PY=Python  GPU=装置名の一部（例 4090。空なら全部）  SPP=標本数
set -euo pipefail
cd "$(dirname "$0")"
C=${1:?CAR=opus|sonnet|glm}; N=${2:-1}; BLENDER=${BLENDER:-blender}; PY=${PY:-python}
export SPP=${SPP:-24} PCT=${PCT:-100} GPU=${GPU:-}
O=$("$PY" -c "import os;print(os.getcwd().replace(chr(92),'/'))" | tr -d '\r')/fr/$C
mkdir -p "fr/$C" log; rm -rf "fr/q_$C"; mkdir "fr/q_$C"
"$PY" jobs.py "$C" | tr -d '\r' > "fr/$C-jobs.txt"
work() {
  while read -r k i a b; do
    mkdir "fr/q_$C/$i-$a" 2>/dev/null || continue
    L=log/$C-$i-$a.log
    if [ "$k" = scene ]; then "$BLENDER" -b -P scene.py -- "$C" "$i" "$O" "$a-$b" >"$L" 2>&1 </dev/null || true
    else RG=$a-$b "$BLENDER" -b -P "$k.py" -- "$C" "$O" "$i" >"$L" 2>&1 </dev/null || true; fi
  done < "fr/$C-jobs.txt"
}
for ((n = 0; n < N; n++)); do work & sleep 1; done
wait
grep -lE "Error|Traceback" log/"$C"-*.log || true
echo "frames $(ls "fr/$C" | wc -l)"
