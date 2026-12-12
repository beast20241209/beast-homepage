# 비스트 아이스하키 홈페이지

정적 홈페이지(`index.html` + `assets/`)입니다. GitHub에 올리면 아래 순서로
**블로그 새 글과 인스타그램 새 릴스가 3시간마다 자동으로 홈페이지에 반영**됩니다.

```
[3시간마다 GitHub Actions 실행]
  ├─ tools/update_blog.py  → 네이버 블로그 RSS에서 최신 글 6개
  ├─ tools/update_reels.py → 인스타그램 API에서 최신 릴스 6개
  ├─ 바뀐 내용이 있으면 자동 커밋
  └─ GitHub Pages로 홈페이지 다시 배포
```

- 블로그: 설정할 것 없음 (공개 RSS 사용)
- 릴스: 인스타그램 액세스 토큰 1개 필요 (아래 2단계)

---

## 1단계. GitHub에 올리고 Pages 켜기 (블로그 자동 갱신은 여기까지면 동작)

1. GitHub 계정으로 새 저장소를 만든다. 예: `beast-homepage` (Public)
2. 이 폴더(`beast_homepage`) 안의 파일 전체를 저장소에 올린다.
   `.github` 폴더(숨김 폴더)도 꼭 함께 올린다.
3. 저장소 **Settings → Pages → Build and deployment → Source** 를 **GitHub Actions** 로 선택.
4. **Actions** 탭 → `Update & Deploy` → **Run workflow** 로 한 번 실행.
5. 끝나면 `https://<계정명>.github.io/beast-homepage/` 에서 홈페이지가 열린다.
   (나중에 `beasthockey.kr` 같은 도메인을 연결할 수 있다: Settings → Pages → Custom domain)

## 2단계. 인스타그램 릴스 자동 갱신 연결

@beast_icehockey 는 프로페셔널(비즈니스/크리에이터) 계정이어야 한다. 현재 "스포츠 팀" 카테고리로 되어 있어 조건을 충족한다.

1. https://developers.facebook.com 에서 앱을 만든다 (유형: 비즈니스).
2. 앱에 **Instagram** 제품을 추가하고 **"Instagram 로그인을 통한 API 설정"** 을 선택.
3. **액세스 토큰 생성** 에서 @beast_icehockey 계정을 추가하고 토큰을 발급한다.
   (권한: `instagram_business_basic`) — 발급된 토큰은 60일짜리 장기 토큰이다.
4. GitHub 저장소 **Settings → Secrets and variables → Actions → New repository secret**
   - 이름: `IG_ACCESS_TOKEN`
   - 값: 3번에서 받은 토큰
5. **토큰 자동 연장 (권장)**: 토큰은 60일이 지나면 만료된다. 워크플로가 실행될 때마다 연장을
   시도하고, 새 토큰을 Secret에 다시 저장하려면 GitHub 개인 토큰이 하나 더 필요하다.
   - GitHub **Settings(개인) → Developer settings → Fine-grained tokens** 에서 이 저장소만 선택,
     권한 **Secrets: Read and write** 로 토큰 생성
   - 저장소 Secret 에 `GH_PAT` 이름으로 저장
   - `GH_PAT` 이 없으면 60일마다 3번을 다시 해서 `IG_ACCESS_TOKEN` 을 바꿔 넣으면 된다.
6. Actions 탭에서 `Update & Deploy` 를 다시 실행해 릴스가 바뀌는지 확인.

> 토큰은 비밀번호와 같다. 채팅·문서·코드에 붙여넣지 말고 GitHub Secret 에만 저장한다.

---

## 직접 갱신하기 (내 컴퓨터에서)

```bash
python3 tools/update_blog.py                      # 블로그 최신 글 반영
python3 tools/update_reels.py --codes DgxK0t3RGDX Dgcq9L_xdKb   # 릴스를 직접 지정
```

릴스 코드는 릴스 주소 `instagram.com/reel/<코드>/` 의 `<코드>` 부분이다.

## 파일 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 홈페이지 (블로그·릴스 목록은 `BLOG:` / `REELS:` 표시 사이가 자동 교체됨) |
| `assets/` | 로고, 코치 사진, 블로그 썸네일 |
| `tools/update_blog.py` | 네이버 블로그 RSS → 홈페이지 |
| `tools/update_reels.py` | 인스타그램 릴스 → 홈페이지 |
| `.github/workflows/update-and-deploy.yml` | 3시간마다 자동 갱신 + 배포 |

## 참고

- 인스타그램 릴스는 인스타그램 공식 퍼가기(embed)로 표시된다. 내 컴퓨터에서 파일을 바로 열면
  릴스 자리에 "▶ 릴스 보기" 카드만 보이고, 인터넷에 올린 뒤에는 실제 영상이 재생된다.
- 자동 실행 간격을 바꾸려면 워크플로 파일의 `cron: "0 */3 * * *"` 를 수정한다.

## 체험 예약 → 구글 시트 연동

1. `tools/booking_apps_script.gs` 맨 위 주석의 순서대로 구글 시트에 Apps Script 웹 앱을 배포한다.
2. 받은 웹 앱 URL(`https://script.google.com/macros/s/.../exec`)을 `index.html`의 `const SHEET_URL=''` 에 넣고 push 한다.
3. URL이 비어 있으면 예약 폼은 문자(010-9042-0578) 접수 방식으로 동작한다.

## 운영 매뉴얼

배포(Cloudflare Pages)·도메인·보안·수정 방법은 [OPERATIONS.md](OPERATIONS.md)를 참고하세요.
