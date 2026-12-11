#!/usr/bin/env python3
"""비스트 네이버 블로그 최신 글을 홈페이지(index.html)에 반영한다.

사용법 (beast_homepage 폴더에서):
    python3 tools/update_blog.py

- RSS(https://rss.blog.naver.com/beastichockey.xml)에서 최신 글 최대 6개를 읽는다.
- 대표 이미지를 assets/blog/ 에 내려받는다(네이버 이미지는 외부 사이트에서 직접 표시가 막히는 경우가 있어서).
- index.html 의 <!-- BLOG:START --> ~ <!-- BLOG:END --> 사이를 새 목록으로 바꾼다.
"""
import html
import pathlib
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

BLOG_ID = "beastichockey"
RSS = f"https://rss.blog.naver.com/{BLOG_ID}.xml"
MAX_POSTS = 6
ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
IMG_DIR = ROOT / "assets" / "blog"
UA = {"User-Agent": "Mozilla/5.0", "Referer": "https://blog.naver.com/"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return r.read()


def clean(text, limit):
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = html.unescape(text).replace("**", "")
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[:limit].rstrip() + "…"


def main():
    channel = ET.fromstring(get(RSS)).find("channel")
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    cards = []
    for item in channel.findall("item")[:MAX_POSTS]:
        link = item.findtext("link") or ""
        m = re.search(rf"{BLOG_ID}/(\d+)", link)
        log_no = m.group(1) if m else str(len(cards))
        url = f"https://m.blog.naver.com/{BLOG_ID}/{log_no}"
        title = clean(item.findtext("title"), 60)
        desc_raw = item.findtext("description") or ""
        summary = clean(desc_raw, 90)
        date = parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y.%m.%d")

        thumb = ""
        im = re.search(r'src="([^"]+)"', desc_raw)
        if im:
            src = html.unescape(im.group(1))
            try:
                found = sorted(IMG_DIR.glob(f"{log_no}.*"))
                if found:
                    dest = found[0]
                else:
                    data = get(src)
                    ext = "png" if data[:4] == b"\x89PNG" else "jpg"
                    dest = IMG_DIR / f"{log_no}.{ext}"
                    dest.write_bytes(data)
                thumb = f"assets/blog/{dest.name}"
            except Exception as e:  # 이미지가 없어도 글 목록은 만든다
                print("이미지 실패:", src, e)

        img_html = (f'<img src="{thumb}" alt="" loading="lazy">' if thumb
                    else '<div class="noimg"><img src="assets/emblem.png" alt=""></div>')
        cards.append(
            f'      <a class="post reveal" href="{url}" target="_blank" rel="noopener">\n'
            f'        <div class="thumb">{img_html}</div>\n'
            f'        <div class="pbody"><time>{date}</time><h3>{html.escape(title)}</h3>'
            f'<p>{html.escape(summary)}</p></div>\n'
            f'      </a>'
        )

    block = "<!-- BLOG:START -->\n" + "\n".join(cards) + "\n      <!-- BLOG:END -->"
    page = INDEX.read_text(encoding="utf-8")
    new, n = re.subn(r"<!-- BLOG:START -->.*?<!-- BLOG:END -->", block, page, flags=re.S)
    if n != 1:
        raise SystemExit("index.html 에서 BLOG:START/END 표시를 찾지 못했습니다.")
    INDEX.write_text(new, encoding="utf-8")
    print(f"블로그 글 {len(cards)}개 반영 완료")


if __name__ == "__main__":
    main()
