# AMS팩토리 공식 홈페이지

경기도 하남시 수입차 순정 레트로핏·코딩·튜닝 **AMS팩토리**의 공식 홈페이지입니다.
GitHub Pages로 무료 운영되며, 시공 후기는 `posts.json` 한 파일만 갱신하면 사이트에 바로 반영됩니다.

- 주소: https://pluto1754-prog.github.io/
- 문의: 010-9755-7178 / 1588-3540

## 구조

```
index.html            홈페이지 (단일 페이지)
posts.json            시공 후기 데이터 — 새 글은 여기에 추가
assets/style.css      디자인
assets/app.js         후기 목록·필터·상세 보기
assets/*.jpg          로고와 사진
publish_homepage.py   PC(AMS_AI)에서 후기를 올리는 스크립트
```

## 시공 후기 올리는 방법

1. 사진을 `assets/posts/` 폴더에 넣습니다. (번호판은 숫자·글자만 가림, 그 외 부위는 건드리지 않음)
2. 아래 명령을 실행합니다.

```bash
python publish_homepage.py --title "BMW G30 520d 워크인 모듈 장착" \
  --brand BMW --model "G30 520d" --date 2026-12-05 \
  --works "워크인 모듈 장착" "도어 트림 탈거·배선" "동작 테스트" \
  --summary "한 줄 요약" --body "본문 첫 문단

본문 둘째 문단" \
  --photos "E:\AMS_작업\사진\g30_01.jpg" "E:\AMS_작업\사진\g30_02.jpg"
```

스크립트가 하는 일: 사진 복사 → `posts.json` 맨 앞에 글 추가 → `git commit` → `git push`.
GitHub Pages가 1~2분 안에 자동 반영합니다.

### 손으로 추가해도 됩니다

`posts.json`의 `posts` 배열 맨 앞에 아래 형식으로 넣고 `git push` 하면 됩니다.

```json
{
  "id": "bmw-g30-example-20261205",
  "date": "2026-12-05",
  "brand": "BMW",
  "model": "G30 520d",
  "title": "제목",
  "summary": "한 줄 요약",
  "works": ["시공 내역1", "시공 내역2"],
  "body": "첫 문단\n\n둘째 문단",
  "photos": [{ "src": "assets/posts/g30_01.jpg", "alt": "사진 설명" }]
}
```

- `brand`는 `BMW` · `벤츠` · `포르쉐` · `아우디` · `기타` 중 하나로 넣으면 사이트의 차종 필터에 자동으로 잡힙니다.
- `photos`가 없으면 카드에 차종 이름만 표시됩니다.
- 개인정보(차주 이름·연락처·계좌·정비 이력 상세)는 넣지 않습니다.
