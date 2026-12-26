#!/usr/bin/env python3
"""青少年CTF平台 API 请求辅助脚本（API-Key 从环境变量读取，不在命令行传 Key）。"""
import argparse
import json
import os
import sys
import requests


def main():
    parser = argparse.ArgumentParser(description="青少年CTF平台 API 请求工具")
    parser.add_argument("method", help="GET/POST/PUT/PATCH/DELETE")
    parser.add_argument("path", help="接口路径，如 /api/profile")
    parser.add_argument("--json", dest="payload", default=None, help="JSON 请求体字符串")
    parser.add_argument("--params", default=None, help="查询参数，如 page=1&page_size=10")
    args = parser.parse_args()

    key = os.environ.get("QSNCTF_API_KEY", "").strip()
    if not key:
        print("请先设置环境变量 QSNCTF_API_KEY，不要在命令行中明文传 Key。", file=sys.stderr)
        sys.exit(2)
    base = os.environ.get("QSNCTF_BASE_URL", "https://www.qsnctf.com").rstrip("/")
    path = args.path if args.path.startswith("/") else "/" + args.path
    url = base + path
    params = {}
    if args.params:
        for pair in args.params.split("&"):
            if "=" in pair:
                k, v = pair.split("=", 1)
                params[k] = v
    data = None
    if args.payload:
        data = json.loads(args.payload)
    headers = {"X-API-Key": key}
    resp = requests.request(args.method.upper(), url, headers=headers, params=params, json=data, timeout=30)
    print(f"HTTP {resp.status_code}")
    try:
        print(json.dumps(resp.json(), ensure_ascii=False, indent=2))
    except Exception:
        print(resp.text[:2000])


if __name__ == "__main__":
    main()
