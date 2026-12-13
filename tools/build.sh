#!/usr/bin/env bash
# Cloudflare Pages 빌드 스크립트
# - 공개할 파일(index.html, assets, 404.html, _headers)만 dist/ 로 복사한다.
#   (tools/, README, .github 등 관리용 파일은 홈페이지에 노출되지 않음)
# - SITE_URL(예: https://beasticehockey.com)로 대표 주소·공유 미리보기·검색엔진 파일을 만든다.
#   SITE_URL 은 Cloudflare Pages > 설정 > 환경 변수에서 지정한다.
set -euo pipefail
SITE_URL="${SITE_URL:-https://beasticehockey.com}"
SITE_URL="${SITE_URL%/}"
OUT=dist
rm -rf "$OUT"; mkdir -p "$OUT"
cp index.html 404.html _headers "$OUT"/
cp -R assets "$OUT"/
# 고스트 중·고등부 홈페이지 (/ghost/)
mkdir -p "$OUT/ghost"
cp ghost/index.html ghost/404.html "$OUT/ghost"/
cp -R ghost/assets "$OUT/ghost"/

# 대표 주소(canonical)·공유 미리보기 절대 주소 삽입 (카카오톡·인스타 링크 미리보기용)
python3 - "$OUT/index.html" "$SITE_URL" "$OUT/ghost/index.html" "$SITE_URL/ghost" <<'PY'
import sys, re
for p, url in ((sys.argv[1], sys.argv[2]), (sys.argv[3], sys.argv[4])):
  s = open(p, encoding="utf-8").read()
  s = s.replace('content="assets/emblem.png"', f'content="{url}/assets/og.jpg"', 1)
  s = re.sub(r'content="assets/(og[^"]*\.jpg)"', lambda m: f'content="{url}/assets/{m.group(1)}"', s, count=1)
  extra = (f'<link rel="canonical" href="{url}/">\n'
           f'<meta property="og:url" content="{url}/">\n'
           f'<meta name="twitter:card" content="summary_large_image">\n')
  s = s.replace('<link rel="icon"', extra + '<link rel="icon"', 1)
  open(p, "w", encoding="utf-8").write(s)
PY

cat > "$OUT/robots.txt" <<TXT
User-agent: Yeti
Allow: /

User-agent: *
Allow: /
Sitemap: $SITE_URL/sitemap.xml
TXT
cat > "$OUT/sitemap.xml" <<XML
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>$SITE_URL/</loc><lastmod>$(date -u +%Y-%m-%d)</lastmod></url>
  <url><loc>$SITE_URL/ghost/</loc><lastmod>$(date -u +%Y-%m-%d)</lastmod></url>
</urlset>
XML
echo "빌드 완료 → $OUT ($SITE_URL)"
