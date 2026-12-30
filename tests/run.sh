#!/bin/bash
# npm ci && pip install playwright pillow pyyaml && playwright install chromium 뒤에: bash tests/run.sh [e1 e20 ...]
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; cp fixtures/*.json /tmp/; L=/tmp/h3d-test; rm -rf $L; mkdir -p $L
T="$*"; [ -z "$T" ] && T=$(ls e*.py th2.py aud.py nan2.py | grep -v '^et' | sed 's/\.py//')
exec > >(tee $L/all.txt)
P=$((14000 + RANDOM % 20000)); run() { PORT=$2 timeout 580 python3 $1.py > $3/$1.log 2>&1; r=$?; if [ $r != 0 ] || grep -qE '실패 \[.+\]|^실패 [^[]' $3/$1.log; then echo "실패: $1 ($r)"; grep -hE '실패|Error' $3/$1.log | cut -c1-300 | head -4; fi; }; export -f run
[ -z "$*" ] && { cp -r ../dist $L/dist0; node ../src/build.mjs > /dev/null; diff -rq $L/dist0 ../dist > /dev/null || echo "실패: dist가 src와 다릅니다. 다시 빌드한 것을 함께 저장하세요"
  node ../tools/readme.mjs --check || echo "실패: README"
  python3 release.py > $L/release.log 2>&1 || { echo "실패: release"; grep 실패 $L/release.log; }
  for c in names guide; do node $c.mjs > $L/$c.log || { echo "실패: $c"; grep 실패 $L/$c.log; }; done; T="$T dom"; }
if echo "$T" | grep -qw e22; then run e22 $P $L; T=$(echo $T | sed 's/\be22\b//'); fi # 다른 시험이 쓰는 집을 만듦
i=0; for t in $T; do i=$((i+1)); echo $t $((P+i)) $L; done | xargs -P 4 -L1 bash -c 'run $0 $1 $2'; echo "끝: $L"; grep -q "^실패" $L/all.txt && exit 1; exit 0 # 하나라도 실패하면 실패로 끝남
