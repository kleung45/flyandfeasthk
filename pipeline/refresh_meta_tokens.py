#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""更新並驗證 Meta（Facebook Page／Threads）憑證，然後補發待發帖文。

背景：2026-12-11 起 FB Page token 與 Threads access token 同時被 Meta 判為
code 190 / subcode 460（使用者改密碼令工作階段失效），兩者都無法用舊 token
自行續期，必須由用戶重新授權產生新 token。呢個工具負責之後所有步驟：

  1. 接住新 token（用戶由 Meta 後台複製出嚟）
  2. FB：短效用戶 token → 換 60 日長效 → /me/accounts 取專頁 token → 驗證權限
  3. Threads：有 appSecret 就換 60 日長效，冇就驗證後直接寫入
  4. 寫入 pipeline/config.json（唔會印出 token）
  5. --republish：用最新一份 outbox manifest 補發未發佈嘅帖文（去重由
     publish_social.py 內建）

用法：
  python pipeline/refresh_meta_tokens.py --verify-only
  python pipeline/refresh_meta_tokens.py --facebook-token "EAA..."
  python pipeline/refresh_meta_tokens.py --threads-token "THAA..."
  python pipeline/refresh_meta_tokens.py --republish
  python pipeline/refresh_meta_tokens.py --republish --date 2026-12-29
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_CONFIG = ROOT / "config.json"
GRAPH = "https://graph.facebook.com/v21.0"
THREADS = "https://graph.threads.net"
TIMEOUT = 30


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_config(path: Path, cfg: dict) -> None:
    path.write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def clean_token(raw: str) -> str:
    return raw.strip().strip('"').strip("'")


def http_json(url: str, data: dict | None = None) -> tuple[int, dict]:
    """GET（無 data）或 POST（有 data）；回傳 (status, body)，唔會 print token。"""
    try:
        if data is None:
            req = urllib.request.Request(url, headers={"User-Agent": "workbuddy"})
        else:
            req = urllib.request.Request(
                url,
                data=urllib.parse.urlencode(data).encode(),
                headers={"User-Agent": "workbuddy"},
            )
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {"error": {"message": body[:400]}}


# ---------------------------------------------------------------- Facebook


def fb_debug(token: str, fb: dict) -> dict:
    q = urllib.parse.urlencode(
        {
            "input_token": token,
            "access_token": f"{fb['appId']}|{fb['appSecret']}",
        }
    )
    _, d = http_json(f"{GRAPH}/debug_token?{q}")
    return (d or {}).get("data", {}) or {}


def fb_token_report(token: str, fb: dict) -> str:
    data = fb_debug(token, fb)
    if data.get("is_valid"):
        scopes = ",".join(data.get("scopes") or [])
        return (
            f"FB token 有效：type={data.get('type')} profile={data.get('profile_id')} "
            f"expires_at={data.get('expires_at')} scopes=[{scopes}]"
        )
    err = data.get("error") or {}
    return (
        f"FB token 無效：code={err.get('code')} subcode={err.get('subcode')} "
        f"{err.get('message', '')[:160]}"
    )


def refresh_facebook(raw_token: str, cfg: dict) -> bool:
    fb = cfg.setdefault("facebook", {})
    token = clean_token(raw_token)
    if len(token) < 40:
        print("✗ Facebook token 長度不合理，請確認係完整複製。")
        return False

    # 情況 A：用戶直接畀嘅已經係 Page token
    status, me = http_json(f"{GRAPH}/me?fields=id,name&access_token={urllib.parse.quote(token)}")
    if status == 200 and str(me.get("id")) == str(fb.get("pageId")):
        dbg = fb_debug(token, fb)
        if not dbg.get("is_valid"):
            print("✗ 呢個 Page token 已失效：", fb_token_report(token, fb))
            return False
        fb["pageAccessToken"] = token
        print(f"✓ 已直接採用 Page token（{me.get('name')}，id={me.get('id')}）")
        return True

    # 情況 B：用戶 token → 換長效 → 取專頁 token
    status, ex = http_json(
        f"{GRAPH}/oauth/access_token?"
        + urllib.parse.urlencode(
            {
                "grant_type": "fb_exchange_token",
                "client_id": fb["appId"],
                "client_secret": fb["appSecret"],
                "fb_exchange_token": token,
            }
        )
    )
    if status != 200 or not ex.get("access_token"):
        msg = ((ex or {}).get("error") or {}).get("message", str(ex)[:200])
        print("✗ 換長效用戶 token 失敗：", msg)
        return False
    long_user = ex["access_token"]

    status, accounts = http_json(
        f"{GRAPH}/me/accounts?fields=id,name,access_token&limit=100"
        f"&access_token={urllib.parse.quote(long_user)}"
    )
    if status != 200 or "data" not in accounts:
        msg = ((accounts or {}).get("error") or {}).get("message", str(accounts)[:200])
        print("✗ 讀取 /me/accounts 失敗（用戶 token 需要 pages_show_list 權限）：", msg)
        return False

    pages = accounts.get("data", [])
    target = next((p for p in pages if str(p.get("id")) == str(fb.get("pageId"))), None)
    if not target:
        names = "、".join(f"{p.get('name')}({p.get('id')})" for p in pages) or "（冇任何專頁）"
        print(f"✗ 呢個用戶 token 睇唔到目標專頁 {fb.get('pageId')}；可見專頁：{names}")
        return False
    page_token = target.get("access_token")
    if not page_token:
        print("✗ /me/accounts 冇回傳 page access_token，請確認已授權 pages_manage_posts。")
        return False

    report = fb_token_report(page_token, fb)
    dbg = fb_debug(page_token, fb)
    if not dbg.get("is_valid"):
        print("✗ 新 Page token 驗證失敗：", report)
        return False
    need = {"pages_manage_posts", "pages_manage_engagement"}
    missing = need - set(dbg.get("scopes") or [])
    if missing:
        print(f"⚠ Page token 有效但缺少權限：{sorted(missing)}；發佈或回覆留言可能失敗。")
    fb["pageAccessToken"] = page_token
    print(f"✓ Facebook Page token 已更新：{target.get('name')} ({target.get('id')})；{report}")
    return True


# ---------------------------------------------------------------- Threads


def threads_me(token: str) -> tuple[int, dict]:
    return http_json(
        f"{THREADS}/v1.0/me?fields=id,username&access_token={urllib.parse.quote(token)}"
    )


def threads_report(token: str) -> str:
    status, d = threads_me(token)
    if status == 200 and d.get("id"):
        return f"Threads token 有效：@{d.get('username')} id={d.get('id')}"
    err = (d or {}).get("error") or {}
    return (
        f"Threads token 無效：code={err.get('code')} subcode={err.get('error_subcode')} "
        f"{err.get('message', '')[:160]}"
    )


def refresh_threads(raw_token: str, cfg: dict) -> bool:
    th = cfg.setdefault("threads", {})
    token = clean_token(raw_token)
    if len(token) < 40:
        print("✗ Threads token 長度不合理，請確認係完整複製。")
        return False

    # 有 Threads app secret 就試換 60 日長效；失敗（例如 token 已係長效）就照用
    app_id = th.get("appId") or ""
    app_secret = th.get("appSecret") or ""
    if app_id and app_secret and not th.get("_skip_exchange"):
        status, ex = http_json(
            f"{THREADS}/oauth/access_token?"
            + urllib.parse.urlencode(
                {
                    "grant_type": "th_exchange_token",
                    "client_id": app_id,
                    "client_secret": app_secret,
                    "access_token": token,
                }
            )
        )
        if status == 200 and ex.get("access_token"):
            token = ex["access_token"]
            print("✓ Threads token 已換成 60 日長效版本")

    status, me = threads_me(token)
    if status != 200 or not me.get("id"):
        print("✗ 新 Threads token 驗證失敗：", threads_report(token))
        return False
    th["userId"] = str(me["id"])
    th["accessToken"] = token
    print(f"✓ Threads token 已更新：@{me.get('username')} id={me.get('id')}")
    return True


# ---------------------------------------------------------------- republish


def latest_manifest_date() -> str:
    dates = sorted(
        p.name for p in (ROOT.parent / "outbox").glob("20??-??-??") if (p / "manifest.json").exists()
    )
    if not dates:
        raise SystemExit("找不到任何 outbox manifest")
    return dates[-1]


def republish(date: str) -> int:
    manifest = ROOT.parent / "outbox" / date / "manifest.json"
    if not manifest.exists():
        print(f"✗ 找不到 {manifest}")
        return 1
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    failed = 0
    for platform in ("facebook", "threads"):
        print(f"\n=== 補發 {date} → {platform} ===")
        r = subprocess.run(
            [
                sys.executable,
                str(ROOT / "publish_social.py"),
                "--manifest",
                str(manifest),
                "--platform",
                platform,
                "--live",
            ],
            cwd=str(ROOT.parent),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        tail = "\n".join((r.stdout or "").strip().splitlines()[-15:])
        if r.stderr and r.stderr.strip():
            tail += "\n[stderr] " + r.stderr.strip()[-500:]
        print(tail or "(no output)")
        if r.returncode != 0:
            failed += 1
    return failed


def main() -> int:
    ap = argparse.ArgumentParser(description="更新／驗證 Meta 憑證並補發帖文")
    ap.add_argument("--config", default=str(DEFAULT_CONFIG))
    ap.add_argument("--facebook-token", help="新嘅 FB Page token 或含 pages_show_list 嘅用戶 token")
    ap.add_argument("--threads-token", help="新嘅 Threads token")
    ap.add_argument("--threads-app-id", help="Threads App ID（用於換 60 日長效 token，選填）")
    ap.add_argument("--threads-app-secret", help="Threads App Secret（選填）")
    ap.add_argument("--verify-only", action="store_true", help="只檢查現有 config 內兩個 token")
    ap.add_argument("--republish", action="store_true", help="更新後補發最新一份 manifest 嘅帖文")
    ap.add_argument("--date", help="配合 --republish 指定 outbox 日期（預設最新一份）")
    args = ap.parse_args()

    cfg_path = Path(args.config)
    cfg = load_json(cfg_path)

    if args.threads_app_id:
        cfg.setdefault("threads", {})["appId"] = clean_token(args.threads_app_id)
    if args.threads_app_secret:
        cfg.setdefault("threads", {})["appSecret"] = clean_token(args.threads_app_secret)

    if args.verify_only or (not args.facebook_token and not args.threads_token):
        fb = cfg.get("facebook", {})
        th = cfg.get("threads", {})
        print("== 現時憑證 ==")
        print(fb_token_report(fb.get("pageAccessToken", ""), fb) if fb.get("pageAccessToken") else "FB token 未設定")
        print(threads_report(th.get("accessToken", "")) if th.get("accessToken") else "Threads token 未設定")
        if args.verify_only:
            return 0

    changed = False
    if args.facebook_token:
        if not refresh_facebook(args.facebook_token, cfg):
            return 1
        changed = True
    if args.threads_token:
        if not refresh_threads(args.threads_token, cfg):
            return 1
        changed = True

    if changed:
        save_config(cfg_path, cfg)
        print("✓ 已寫入 pipeline/config.json（token 唔會顯示）")

    if args.republish:
        date = args.date or latest_manifest_date()
        if republish(date) != 0:
            print("\n✗ 有平台發佈失敗，請睇上面輸出。")
            return 1
        print(f"\n✓ {date} 補發流程完成。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
