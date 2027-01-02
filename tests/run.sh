#!/bin/bash
# npm ci && pip install playwright pillow pyyaml && playwright install chromium 뒤에:
#   bash tests/run.sh            전부 (브라우저 4개를 함께 띄움. 몇 분 걸림)
#   bash tests/run.sh quick      브라우저 없이 빠른 검사만: dist, README, 릴리즈, 코드 규칙, 형식 (10초쯤, Python은 release에만 씀)
#   LIMIT=1800 bash tests/run.sh inv_command inv_save inv_privacy upgrade   오래 걸리는 약속 시험 (GitHub는 따로 돌림)
#   bash tests/run.sh e3 e20     고른 시험만 (dist가 src와 같은지는 늘 먼저 봄)
# 환경 변수: JOBS=함께 띄울 브라우저 수(기본 4), H3D_LOG=기록 폴더(기본 /tmp/h3d-test. 여럿이 함께 돌리면 서로 다르게), SLOW=1 느린 컴퓨터 흉내(et.py), LIMIT=시험 하나의 한도(초)
set -o pipefail; cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; L=${H3D_LOG:-/tmp/h3d-test}; rm -rf "$L"; mkdir -p "$L"; export H3D_TMP=$L/tmp H3D_ART=$L/art # 시험마다 자기 폴더($L/tmp/h3d-이름-*), 함께 쓰는 집은 $L/art. 포트는 시험이 빈 것을 스스로 잡음
Q=; [ "$1" = quick ] && { Q=1; shift; }; T="$*"; [ -z "$T" ] && [ -z "$Q" ] && T=$(ls e*.py th2.py aud.py nan2.py | grep -v '^et' | sed 's/\.py//')
exec 3>&1 > >(tee $L/all.txt); TP=$!
run() { timeout ${LIMIT:-580} python3 $1.py > $2/$1.log 2>&1; r=$?; if [ $r != 0 ] || grep -qE '실패 \[.+\]|^실패 [^[]' $2/$1.log; then echo "실패: $1 ($r)"; grep -hE '실패|Error' $2/$1.log | cut -c1-300 | head -4; fi; }; export -f run
# 고른 시험만 돌릴 때도 dist는 늘 src로 다시 만들어 맞춰 봄 (안 그러면 예전 dist를 시험하게 됨)
cp -r ../dist $L/dist0; node ../src/build.mjs > /dev/null || echo "실패: 빌드"; diff -rq $L/dist0 ../dist > /dev/null || echo "실패: dist가 src와 달랐습니다. 방금 다시 만들었으니 dist도 함께 저장하세요"
[ -z "$*" ] && { node ../tools/readme.mjs --check || echo "실패: README"
  python3 release.py > $L/release.log 2>&1 || { echo "실패: release"; grep 실패 $L/release.log; }
  for c in names guide season css gate; do node $c.mjs > $L/$c.log || { echo "실패: $c"; grep 실패 $L/$c.log; }; done
  # 심은 버그 목록이 지금 코드와 맞는지, 형식과 로그 가리기의 약속 (브라우저 없이 몇 초)
  python3 mutate.py --check > $L/mutate.log || { echo "실패: mutate --check"; grep 못함 $L/mutate.log; }
  for c in inv_schema inv_logmask; do python3 $c.py > $L/$c.log 2>&1 || { echo "실패: $c"; tail -5 $L/$c.log; }; done
  [ -z "$Q" ] && T="$T dom"; }
for f in e22 e5; do if echo "$T" | grep -qw $f; then run $f $L; T=$(echo $T | sed "s/\b$f\b//"); fi; done # 다른 시험이 쓰는 집을 먼저 만듦 (e22: 기본 평면, e5: made2.json). 안 골랐으면 필요한 시험이 스스로 만듦(et.py의 art)
for t in $T; do echo $t $L; done | xargs -r -P ${JOBS:-4} -L1 bash -c 'run $0 $1' || echo "실패: 시험을 돌리지 못함 (JOBS=${JOBS:-4})"; echo "끝: $L"; exec >&3 3>&-; wait $TP; grep -q "^실패" $L/all.txt && exit 1; exit 0 # 하나라도 실패하면 실패로 끝남
