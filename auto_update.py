#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
更新法规库，成功后自动发布到 Cloudflare Pages。

    python auto_update.py            # 更新 + 部署，一条命令搞定
    python auto_update.py --full     # 强制全量重抓 + 部署
    python auto_update.py --dry      # 只做环境自检，不抓取也不部署

参数原样转给 run.py；技能升级覆盖 run.py 也不影响本脚本。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, "run.py")
DEPLOY = os.path.join(HERE, "deploy.py")


def log(msg):
    print(msg, flush=True)


def main():
    args = sys.argv[1:]
    log("=" * 58)
    log("第 1 步：更新法规库")
    log("=" * 58)
    rc = subprocess.run([sys.executable, RUN] + args, cwd=HERE).returncode
    if rc != 0:
        log(f"\n[中断] 更新失败（退出码 {rc}），不部署。")
        return rc

    if "--dry" in args:
        log("\n(--dry 只自检，跳过部署)")
        return 0

    log("\n" + "=" * 58)
    log("第 2 步：部署到 Cloudflare Pages")
    log("=" * 58)
    return subprocess.run([sys.executable, DEPLOY], cwd=HERE).returncode


if __name__ == "__main__":
    sys.exit(main())
