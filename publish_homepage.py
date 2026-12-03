#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AMS팩토리 홈페이지 시공 후기 업로더 (PC 슬롯용)

사용 예)
  python publish_homepage.py --title "BMW G30 520d 워크인 모듈 장착" ^
      --brand BMW --model "G30 520d" ^
      --works "워크인 모듈 장착" "도어 트림 탈거·배선" "동작 테스트" ^
      --summary "한 줄 요약" --body "첫 문단^M^M둘째 문단" ^
      --photos "E:\\AMS_작업\\사진\\g30_01.jpg" "E:\\AMS_작업\\사진\\g30_02.jpg"

하는 일
  1) 로컬 저장소(기본 E:\\AMS_작업\\homepage)가 없으면 자동 clone
  2) 사진을 assets/posts/ 로 복사 (파일명은 영문 슬러그)
  3) posts.json 맨 앞에 글 추가
  4) git add / commit / push  → GitHub Pages 자동 반영(1~2분)

주의
  - 사진은 번호판 숫자·글자만 가린 상태로 넣는다. (가림은 클로드가 처리)
  - 차주 이름·연락처·계좌 등 개인정보는 넣지 않는다.
"""

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys

# Windows 콘솔 코드페이지(cp949)에서 한글이 깨지지 않게
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

DEFAULT_REPO = r"E:\AMS_작업\homepage"
REPO_URL = "https://github.com/pluto1754-prog/pluto1754-prog.github.io.git"
BRAND_SET = ("BMW", "벤츠", "포르쉐", "아우디")


def run(cmd, cwd=None, check=True):
    p = subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise RuntimeError("명령 실패: %s\n%s\n%s" % (cmd, p.stdout, p.stderr))
    return p


def slug(text):
    text = (text or "").strip().lower()
    text = re.sub(r"[^0-9a-z가-힣]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text or "post"


def ensure_repo(repo):
    if os.path.isdir(os.path.join(repo, ".git")):
        run(["git", "pull", "--ff-only"], cwd=repo, check=False)
        return repo
    parent = os.path.dirname(os.path.abspath(repo))
    os.makedirs(parent, exist_ok=True)
    print("[1/4] 저장소 clone ->", repo)
    run(["git", "clone", "--depth", "1", REPO_URL, repo])
    return repo


def ensure_git_auth(repo):
    """push 실패 시 gh 로그인 자격증명을 git 에 연결한다."""
    p = run(["git", "push", "--dry-run", "origin", "HEAD"], cwd=repo, check=False)
    if p.returncode == 0:
        return
    print("  · push 자격증명 확인 중 (gh auth setup-git)")
    subprocess.run("gh auth setup-git", shell=True, cwd=repo,
                   capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser(description="AMS팩토리 홈페이지에 시공 후기를 올립니다.")
    ap.add_argument("--title", required=True, help="글 제목")
    ap.add_argument("--brand", required=True, help="BMW / 벤츠 / 포르쉐 / 아우디 / 기타")
    ap.add_argument("--model", default="", help="차종 (예: G30 520d)")
    ap.add_argument("--date", default="", help="작업일 YYYY-MM-DD (기본: 오늘)")
    ap.add_argument("--works", nargs="*", default=[], help="시공 내역 (여러 개)")
    ap.add_argument("--summary", default="", help="카드에 보이는 한 줄 요약")
    ap.add_argument("--body", default="", help="본문 (문단은 빈 줄로 구분)")
    ap.add_argument("--photos", nargs="*", default=[], help="사진 파일 경로")
    ap.add_argument("--repo", default=os.environ.get("AMS_HOMEPAGE_REPO", DEFAULT_REPO),
                    help="로컬 저장소 경로")
    args = ap.parse_args()

    date = args.date or datetime.date.today().isoformat()
    repo = ensure_repo(args.repo)
    posts_path = os.path.join(repo, "posts.json")
    with open(posts_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    slug_base = "%s-%s-%s" % (slug(args.brand), slug(args.model or args.title)[:40],
                              date.replace("-", ""))
    post_id = slug_base
    used = {p.get("id") for p in data.get("posts", [])}
    n = 2
    while post_id in used:
        post_id = "%s-%d" % (slug_base, n)
        n += 1

    # 사진 복사
    photos = []
    if args.photos:
        dest_dir = os.path.join(repo, "assets", "posts")
        os.makedirs(dest_dir, exist_ok=True)
        for i, src in enumerate(args.photos, 1):
            if not os.path.isfile(src):
                print("  ! 사진 없음, 건너뜀:", src)
                continue
            ext = os.path.splitext(src)[1].lower() or ".jpg"
            name = "%s-%02d%s" % (post_id, i, ext)
            shutil.copy2(src, os.path.join(dest_dir, name))
            photos.append({"src": "assets/posts/" + name,
                           "alt": "%s %s 시공 사진" % (args.brand, args.model)})
            print("  + 사진:", name)

    post = {
        "id": post_id,
        "date": date,
        "brand": args.brand,
        "model": args.model,
        "title": args.title,
        "summary": args.summary or args.title,
        "works": args.works,
        "body": args.body.replace("\r\n", "\n"),
        "photos": photos,
    }
    data.setdefault("posts", []).insert(0, post)
    data["updated"] = date
    with open(posts_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[2/4] posts.json 갱신:", post_id)

    run(["git", "add", "-A"], cwd=repo)
    msg = "시공 후기: %s (%s)" % (args.title, date)
    p = run(["git", "commit", "-m", msg], cwd=repo, check=False)
    if p.returncode != 0 and "nothing to commit" in (p.stdout + p.stderr):
        print("[3/4] 변경 사항 없음 — 종료")
        return
    print("[3/4] commit:", msg)

    ensure_git_auth(repo)
    run(["git", "push", "origin", "HEAD"], cwd=repo)
    print("[4/4] push 완료 — 1~2분 뒤 https://pluto1754-prog.github.io/ 에 반영됩니다.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print("!! 실패:", e)
        sys.exit(1)
