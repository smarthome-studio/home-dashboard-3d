# 원본 코드

- `engine.js`: 3D 카드 본체
- `poly.js`: 비스듬한 벽 계산 (본체와 편집 화면이 함께 씀)
- `editor/`: 편집 화면. `geo` 벽 계산, `ui`·`ui2` 화면, `tpl` 기본 평면, `auto` 자동으로 만들기
- `glb.js`: 3D 파일 읽기, `guide.js`: AI 안내서와 설정 읽기, `assets.js`: 가구 목록과 그림(`tools/catalog.py`가 만듦)

고치기: `npm ci` → `src/` 수정 → `npm run build` → `npm test`. 시험에는 Python이 필요합니다: `pip install playwright pillow pyyaml`, `playwright install chromium`. `dist/`는 직접 고치지 않습니다.
