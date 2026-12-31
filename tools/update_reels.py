#!/usr/bin/env python3
"""두 팀의 인스타그램 릴스를 계정별로 갱신한다.
자동: IG_ACCESS_TOKEN=... python3 tools/update_reels.py --team beast
      GHOST_IG_ACCESS_TOKEN=... python3 tools/update_reels.py --team ghost
수동: python3 tools/update_reels.py --team ghost --codes CODE1 CODE2
인증 오류가 발생하면 기존 릴스를 유지한다.
"""
import argparse
import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request

MAX_REELS = 6
API = "https://graph.instagram.com"
ROOT = pathlib.Path(__file__).resolve().parent.parent
TEAMS = {
    "beast": {"username": "beast_icehockey", "index": ROOT / "index.html", "logo": "assets/emblem.png", "token_env": "IG_ACCESS_TOKEN"},
    "ghost": {"username": "ghost_icehockey", "index": ROOT / "ghost/index.html", "logo": "assets/emblem.webp", "token_env": "GHOST_IG_ACCESS_TOKEN"},
}


def api_get(path, **params):
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def reels_from_api(token, username):
    account = api_get("me", fields="username", access_token=token)
    if account.get("username", "").lower() != username.lower():
        raise ValueError("Instagram account mismatch")
    data = api_get("me/media", fields="id,media_product_type,permalink,timestamp",
                   limit=50, access_token=token)
    links = [m["permalink"] for m in sorted(data.get("data", []), key=lambda m: m.get("timestamp", ""), reverse=True)
             if m.get("media_product_type") == "REELS" and m.get("permalink")]
    codes = []
    for link in links:
        m = re.search(r"/(?:reel|p)/([A-Za-z0-9_-]+)", link)
        if m:
            codes.append(m.group(1))
    return list(dict.fromkeys(codes))[:MAX_REELS]


def refresh_token(token, out_path):
    try:
        res = api_get("refresh_access_token", grant_type="ig_refresh_token", access_token=token)
    except Exception as e:  # 발급 24시간 이내 등은 실패해도 괜찮다
        print("토큰 연장 건너뜀:", type(e).__name__)
        return
    new = res.get("access_token")
    if new and new != token:
        pathlib.Path(out_path).write_text(new, encoding="utf-8")
        print("토큰 연장됨 (새 토큰 저장)")
    else:
        print("토큰 연장됨")


def render(codes, logo):
    items = []
    for code in codes:
        url = f"https://www.instagram.com/reel/{code}/"
        items.append(
            f'      <div class="reel reveal"><blockquote class="instagram-media" '
            f'data-instgrm-permalink="{url}?utm_source=ig_embed" data-instgrm-version="14">'
            f'<a class="reel-fallback" href="{url}" target="_blank" rel="noopener">'
            f'<img src="{logo}" alt=""><span>▶ 릴스 보기</span></a></blockquote></div>'
        )
    return "<!-- REELS:START -->\n" + "\n".join(items) + "\n      <!-- REELS:END -->"


def write(codes, team):
    index = team["index"]
    page = index.read_text(encoding="utf-8")
    new, n = re.subn(r"<!-- REELS:START -->.*?<!-- REELS:END -->", render(codes, team["logo"]), page, flags=re.S)
    if n != 1:
        raise SystemExit("index.html 에서 REELS:START/END 표시를 찾지 못했습니다.")
    if page != new:
        index.write_text(new, encoding="utf-8")
    print(f"릴스 {len(codes)}개 반영 완료")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--team", choices=TEAMS, default="beast")
    parser.add_argument("--codes", nargs="+")
    args = parser.parse_args()
    team = TEAMS[args.team]
    if args.codes:
        if any(not re.fullmatch(r"[A-Za-z0-9_-]+", code) for code in args.codes):
            parser.error("Invalid Instagram shortcode")
        return write(list(dict.fromkeys(args.codes))[:MAX_REELS], team)

    token = os.environ.get(team["token_env"], "").strip()
    if not token:
        print(f"::warning::{args.team}: {team['token_env']} 미설정. 기존 릴스 유지")
        return
    try:
        codes = reels_from_api(token, team["username"])
    except Exception as e:
        # API URL이나 인증 토큰이 로그에 노출되지 않도록 예외 종류만 기록.
        print(f"::warning::{args.team}: Instagram API 인증 또는 계정 확인 실패 ({type(e).__name__}). 기존 목록 유지")
        return
    if codes:
        write(codes, team)
    else:
        print(f"::warning::{args.team}: 릴스를 찾지 못해 기존 목록 유지")
    if os.environ.get("IG_TOKEN_OUT"):
        refresh_token(token, os.environ["IG_TOKEN_OUT"])


if __name__ == "__main__":
    main()
