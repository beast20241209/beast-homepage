#!/usr/bin/env python3
"""비스트 인스타그램 최신 릴스를 홈페이지(index.html)에 반영한다.

자동 모드 (GitHub Actions에서 사용):
    IG_ACCESS_TOKEN=... python3 tools/update_reels.py
    - Instagram API(Instagram 로그인 방식)로 @beast_icehockey 게시물을 읽어
      릴스만 최신순으로 최대 6개를 넣는다.
    - IG_TOKEN_OUT 환경변수에 파일 경로를 주면, 토큰을 연장(refresh)해서
      새 토큰을 그 파일에 쓴다. (워크플로가 GitHub Secret을 갱신하는 데 사용)

수동 모드 (토큰 없이 직접 지정):
    python3 tools/update_reels.py --codes DgxK0t3RGDX Dgcq9L_xdKb ...

토큰이 없거나 API가 실패하면 index.html을 바꾸지 않고 끝낸다(기존 목록 유지).
"""
import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request

USERNAME = "beast_icehockey"
MAX_REELS = 6
API = "https://graph.instagram.com"
ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"


def api_get(path, **params):
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def reels_from_api(token):
    data = api_get("me/media", fields="id,media_product_type,permalink,timestamp",
                   limit=50, access_token=token)
    links = [m["permalink"] for m in data.get("data", [])
             if m.get("media_product_type") == "REELS" and m.get("permalink")]
    codes = []
    for link in links:
        m = re.search(r"/(?:reel|p)/([A-Za-z0-9_-]+)", link)
        if m:
            codes.append(m.group(1))
    return codes[:MAX_REELS]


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


def render(codes):
    items = []
    for code in codes:
        url = f"https://www.instagram.com/reel/{code}/"
        items.append(
            f'      <div class="reel reveal"><blockquote class="instagram-media" '
            f'data-instgrm-permalink="{url}?utm_source=ig_embed" data-instgrm-version="14">'
            f'<a class="reel-fallback" href="{url}" target="_blank" rel="noopener">'
            f'<img src="assets/emblem.png" alt=""><span>▶ 릴스 보기</span></a></blockquote></div>'
        )
    return "<!-- REELS:START -->\n" + "\n".join(items) + "\n      <!-- REELS:END -->"


def write(codes):
    page = INDEX.read_text(encoding="utf-8")
    new, n = re.subn(r"<!-- REELS:START -->.*?<!-- REELS:END -->", render(codes), page, flags=re.S)
    if n != 1:
        raise SystemExit("index.html 에서 REELS:START/END 표시를 찾지 못했습니다.")
    INDEX.write_text(new, encoding="utf-8")
    print(f"릴스 {len(codes)}개 반영 완료")


def main():
    if "--codes" in sys.argv:
        codes = sys.argv[sys.argv.index("--codes") + 1:][:MAX_REELS]
        return write(codes)

    token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not token:
        print("IG_ACCESS_TOKEN 이 없어 릴스 갱신을 건너뜁니다.")
        return
    try:
        codes = reels_from_api(token)
    except Exception as e:
        print("Instagram API 실패, 기존 목록 유지:", type(e).__name__, e)
        return
    if codes:
        write(codes)
    else:
        print("릴스를 찾지 못해 기존 목록 유지")
    if os.environ.get("IG_TOKEN_OUT"):
        refresh_token(token, os.environ["IG_TOKEN_OUT"])


if __name__ == "__main__":
    main()
