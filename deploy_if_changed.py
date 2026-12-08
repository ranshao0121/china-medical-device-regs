#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查法规库页面是否有变化，变了才部署（避免重复发版）。

    python deploy_if_changed.py

适合放进定时任务：无论页面是 run.py、启动.bat 还是 AI 助手生成的，
只要最新 HTML 的内容变了，就把新版推到 Cloudflare Pages。
"""
import hashlib
import os
import subprocess
import sys

from deploy import DEPLOY_DIR, HERE, latest_html, log

STATE_DIR = os.path.join(HERE, ".workbuddy", "state")
STATE = os.path.join(STATE_DIR, "cf-last-deployed.txt")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    src = latest_html()
    if not src or not os.path.exists(src):
        log("[错误] 找不到法规库 HTML。")
        return 2

    digest = sha256(src)
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as f:
            if f.read().strip() == digest:
                log(f"页面无变化，跳过部署：{os.path.basename(src)}")
                return 0

    log(f"检测到页面变化：{os.path.basename(src)}，开始部署…")
    rc = subprocess.run(
        [sys.executable, os.path.join(HERE, "deploy.py"), "--html", src],
        cwd=HERE,
    ).returncode
    if rc != 0:
        log("[部署失败] 不记录状态，下次会重试。")
        return rc

    os.makedirs(STATE_DIR, exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as f:
        f.write(digest + "\n")
    log("[完成] 已记录本次发布的内容指纹。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
