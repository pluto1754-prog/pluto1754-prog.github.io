# -*- coding: utf-8 -*-
"""AMS 홈페이지 연동 세팅: AGENTS.md 안내 추가 + publish_homepage.py 배포"""
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

G_AI = "G:\\내 드라이브\\AMS_AI"
AGENTS = os.path.join(G_AI, "AGENTS.md")
APPEND = r"C:\AMS_tools\pickle\_agents_append.md"
SCRIPT_SRC = r"C:\AMS_tools\pickle\publish_homepage.py"
SCRIPT_DST = os.path.join(G_AI, "publish_homepage.py")
MARKER = "공식 홈페이지 시공 후기 업로드"

# 1) AGENTS.md 백업 후 안내 추가
raw = open(AGENTS, "rb").read()
text = raw.decode("utf-8")
if MARKER in text:
    print("AGENTS.md: 이미 반영됨 (건너뜀)")
else:
    bak = AGENTS + ".bak_20261204"
    if not os.path.exists(bak):
        open(bak, "wb").write(raw)
    add = open(APPEND, "rb").read().decode("utf-8")
    sep = "\r\n" if text.endswith("\n") else "\r\n\r\n"
    body = text.rstrip("\r\n") + "\r\n\r\n\r\n" + add.replace("\r\n", "\n").replace("\n", "\r\n")
    open(AGENTS, "wb").write(body.encode("utf-8"))
    print("AGENTS.md: 추가 완료 (백업:", os.path.basename(bak) + ")")

# 2) publish_homepage.py -> G: 배포
shutil.copy2(SCRIPT_SRC, SCRIPT_DST)
print("publish_homepage.py:", SCRIPT_DST, os.path.getsize(SCRIPT_DST), "bytes")

# 3) 확인
txt = open(AGENTS, "rb").read().decode("utf-8")
print("AGENTS.md 크기:", len(txt.encode("utf-8")), "| 안내 포함:", MARKER in txt)
print("마지막 300자:", txt[-300:].replace("\r\n", " | "))
