#!/usr/bin/env python3
"""给 sing-box.sh 的取版本函数加稳定版过滤。

适配上游 fscarmen/sing-box v1.3.31 (2026.11.30) 之后的 get_latest_version()：
- atom / GitHub API 两路改写为多行 awk 管道，URL 与 sort -Vr 不在同一行，
  且仓库名改为 ${REPO} 变量（sing-box / cloudflared 共用）；
- DEFAULT_NEWEST_VERSION 变量已被上游删除，网络失败时函数返回空串、
  由调用方报错，因此不再做兜底版本替换。

旧版脚本按行匹配 "releases.atom + sort -Vr" 且硬性要求
DEFAULT_NEWEST_VERSION 恰好出现 1 次，在新版上游文件上三个计数全是 0，
会在第一条检查就退出：
    ERROR: expected 1 releases.atom version line, found 0
"""

from pathlib import Path

import sys

TARGET = Path("sing-box.sh")

STABLE_FILTER = "| grep -Ev '[-.](alpha|beta|rc|pre|dev|nightly)([.-]|$)' "

# atom / API 两路取版本管道都在 "| sort -Vr | sed -n '1p'" 收敛，
# 全文件仅这两处出现 sort -Vr（都在 get_latest_version() 内）。
SORT_MARKER = "| sort -Vr | sed"

# 新版上游取版本函数内应有的排序行数（atom 一路 + API 一路）。
EXPECTED_SORT_LINES = 2


def main():
    if not TARGET.exists():
        sys.exit("ERROR: sing-box.sh not found")

    text = TARGET.read_text(encoding="utf-8")
    original = text

    lines = text.splitlines(keepends=True)
    matched = 0
    patched = 0
    for i, line in enumerate(lines):
        if SORT_MARKER in line:
            matched += 1
            if "grep -Ev" not in line:
                lines[i] = line.replace(SORT_MARKER, STABLE_FILTER + SORT_MARKER, 1)
                patched += 1

    if matched != EXPECTED_SORT_LINES:
        sys.exit(
            "ERROR: expected "
            f"{EXPECTED_SORT_LINES} version-sort lines in get_latest_version(), "
            f"found {matched} (upstream version-fetching code may have changed again)"
        )

    text = "".join(lines)

    if text == original:
        print("Stable-only filter already applied.")
    else:
        TARGET.write_text(text, encoding="utf-8")
        print(f"Stable-only filter applied to {patched} version line(s).")


if __name__ == "__main__":
    main()
