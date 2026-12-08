#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
把最新的法规库页面发布到 Cloudflare Pages。

    python deploy.py              # 自动挑最新生成的 HTML 并部署
    python deploy.py --html 路径   # 指定某个 HTML
    python deploy.py --check      # 只检查 Wrangler 登录态，不部署

独立脚本：技能升级（upgrade.py）不会覆盖它。
登录凭据在 Wrangler 的用户配置目录，也不在项目里，升级同样不受影响。
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WRANGLER = os.path.join(HERE, ".cf-tools", "node_modules", "wrangler", "bin", "wrangler.js")
DEPLOY_DIR = os.path.join(HERE, "cf-deploy")
PROJECT = "cn-med-device-regs"
BRANCH = "main"


def log(msg):
    print(msg, flush=True)


def latest_html():
    cands = glob.glob(os.path.join(HERE, "中国医械法规库_*.html"))
    if not cands:
        cands = glob.glob(os.path.join(HERE, "中国医械法规库.html"))
    return max(cands, key=os.path.getmtime) if cands else None


def stream(cmd):
    """实时透传子进程输出，同时留一份用于解析部署地址。"""
    p = subprocess.Popen(
        cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace",
    )
    lines = []
    for line in p.stdout:
        log(line.rstrip())
        lines.append(line)
    p.wait()
    return p.returncode, "".join(lines)


def main():
    ap = argparse.ArgumentParser(description="发布法规库到 Cloudflare Pages")
    ap.add_argument("--html", help="指定要部署的 HTML 文件")
    ap.add_argument("--check", action="store_true", help="只检查登录态")
    a = ap.parse_args()

    if not os.path.exists(WRANGLER):
        log(f"[错误] 没找到 Wrangler：{WRANGLER}")
        log("安装命令：npm install --prefix .cf-tools wrangler --no-fund --no-audit")
        return 2

    if a.check:
        rc, _ = stream(["node", WRANGLER, "whoami"])
        return rc

    src = os.path.abspath(a.html) if a.html else latest_html()
    if not src or not os.path.exists(src):
        log("[错误] 找不到法规库 HTML。先跑 python run.py 生成页面。")
        return 2

    os.makedirs(DEPLOY_DIR, exist_ok=True)
    dst = os.path.join(DEPLOY_DIR, "index.html")
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copy2(src, dst)
    log(f"待发布：{src}")
    log(f"入口文件：{dst} ({os.path.getsize(dst) / 1024 / 1024:.2f} MB)")

    rc, out = stream([
        "node", WRANGLER, "pages", "deploy", DEPLOY_DIR,
        "--project-name", PROJECT, "--branch", BRANCH,
    ])
    if rc != 0:
        log("\n[部署失败] 如果提示登录失效，重新授权：")
        log(f'  node "{WRANGLER}" login --device --browser=false')
        return rc

    urls = re.findall(r"https://[^\s]+\.pages\.dev/?", out)
    log("\n[部署成功] " + (urls[-1] if urls else f"https://{PROJECT}.pages.dev/"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
