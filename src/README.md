# 원본 코드

AI 코딩 도구로 고칠 때는 먼저 [AGENTS.md](../AGENTS.md)를 읽히세요. 무엇을 어디서 고치고 어떤 검사를 돌리는지 있습니다.

- `engine.js`: 3D 카드 본체. 매우 크고 줄이 길어, 통째로 읽지 말고 `grep`으로 찾아 고칩니다
- `poly.js`: 비스듬한 벽 계산 (본체와 편집 화면이 함께 씀)
- `schema.js`: 설정 형식표, `html.js`: 화면에 태그를 넣는 유일한 길. 둘 다 본체와 편집 화면에 그대로 들어감
- `editor/`: 편집 화면. `geo` 벽 계산, `ui`·`ui2` 화면, `tpl` 기본 평면, `auto` 자동으로 만들기
- `glb.js`: 3D 파일 읽기, `guide.js`: AI 안내서와 설정 읽기
- `season/`: 계절과 이벤트 (켠 집에서만 받는 파일 하나로 묶임). 날짜와 날씨 규칙은 `rules.js`
- `assets.js`: 가구 목록과 그림. 직접 고치지 않고 `python3 tools/catalog.py`로 만듦. 그 뒤 `python3 tools/gtab.py`로 `AI-GUIDE.md`의 가구 표를 맞춤

고치기: `npm ci` → `src/` 수정 → `npm run build` → `bash tests/run.sh quick`(15초, 브라우저 없음) → `npm test`(전체, 몇 분). `dist/`는 직접 고치지 않고, 빌드한 것을 `src/`와 함께 저장합니다.

전체 시험에는 Python이 필요합니다: `pip install playwright pillow pyyaml`, `playwright install chromium`.

설정 파일만 검사: `npm run check -- 설정.yaml` (HA 없이, 카드와 같은 형식표로).
