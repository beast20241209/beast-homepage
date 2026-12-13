# BEAST ICE HOCKEY CLUB 홈페이지 운영 매뉴얼

- **홈페이지:** https://beasticehockey.com (www 주소도 연결)
- **Cloudflare Pages 주소(예비):** https://beast-homepage.pages.dev
- **GitHub Pages 주소(예비):** https://beast20241209.github.io/beast-homepage/
- **도메인:** Cloudflare Registrar, 자동 연장 켜짐, 만료 2027-12-13, 연 US$11.17
- **Cloudflare 계정:** beast20241209@gmail.com

이 문서는 비스트 홈페이지를 배포하고, 도메인과 보안을 관리하고, Claude Code로 계속 고쳐 나가기 위한 안내서입니다.
비밀번호·토큰 같은 비밀 값은 이 문서에 절대 적지 않습니다.

---

## 1. 한눈에 보는 구조

```text
[Claude Code로 수정] → [GitHub 저장소 main] → [Cloudflare Pages 자동 빌드·배포] → https://(도메인)
                                   ↑
          [GitHub Actions: 3시간마다 네이버 블로그 새 글 반영 후 자동 커밋]

[홈페이지 체험 예약 폼] → [Google Apps Script 웹 앱] → [구글 시트 '체험예약' 탭] + [알림 메일]
```

| 구성 | 사용하는 것 | 비용 |
|---|---|---|
| 소스코드 관리 | GitHub 저장소 `beast20241209/beast-homepage` | 무료 |
| 호스팅 | Cloudflare Pages (정적 사이트) | 무료 |
| HTTPS 인증서 | Cloudflare가 자동 발급·자동 갱신 | 무료 |
| DNS | Cloudflare 무료 플랜 | 무료 |
| 블로그 자동 반영 | GitHub Actions | 무료 |
| 체험 예약 접수 | Google Apps Script + 구글 시트 (beast20241209 계정) | 무료 |
| 예약 알림 | Gmail 발송(하루 100통 한도) → icetime30@naver.com, beast20241209@gmail.com | 무료 |
| 도메인 | 등록업체에 1년 단위 결제 | **유일한 유료 항목** |

- 홈페이지는 HTML 파일 하나(`index.html`)와 사진·영상(`assets/`)으로 된 **정적 사이트**입니다. 별도 서버나 데이터베이스가 필요 없습니다.
- 예약 데이터는 구글 시트가 데이터베이스 역할을 합니다. 그래서 서버 비용이 들지 않습니다.

### 파일 안내

| 파일 | 역할 |
|---|---|
| `index.html` | 홈페이지 전체 (문구, 디자인, 예약 폼). 대부분의 수정은 여기서 합니다. |
| `assets/` | 로고, 코치 사진, 갤러리 사진(`assets/photos/`), 첫 화면 영상(`hero.mp4`), 공유 미리보기 이미지(`og.jpg`) |
| `404.html` | 없는 주소로 들어왔을 때 보이는 안내 페이지 |
| `_headers` | 보안 헤더와 캐시 설정 (Cloudflare가 읽음) |
| `tools/build.sh` | Cloudflare 빌드 스크립트. 공개할 파일만 `dist/`로 모으고, 대표 주소·검색엔진 파일(robots.txt, sitemap.xml)을 만듭니다. |
| `tools/update_blog.py` | 네이버 블로그 최신 글을 홈페이지에 반영 |
| `tools/update_reels.py` | 인스타그램 릴스 자동 반영 (토큰이 없어서 현재 쉬는 중) |
| `tools/booking_apps_script.gs` | 구글 Apps Script에 붙여 넣은 예약 접수 코드의 원본 |
| `.github/workflows/update-and-deploy.yml` | 3시간마다 블로그 반영, GitHub Pages(예비 주소) 배포 |

---

## 2. 처음 한 번 하는 설정 (Cloudflare 이전)

> 계정 로그인, 결제, 권한 승인 버튼은 **본인이 직접** 누릅니다. Claude는 화면 안내와 설정값 입력을 돕습니다.

### 2-1. Cloudflare 계정
1. https://dash.cloudflare.com/sign-up 에서 가입합니다. 팀 공용 메일 **beast20241209@gmail.com** 사용을 권장합니다.
2. 가입 직후 **2단계 인증(2FA)** 을 켭니다. 메뉴는 우측 상단 프로필 → My Profile → Authentication입니다.

### 2-2. Cloudflare Pages 프로젝트 만들기
1. 왼쪽 메뉴에서 **Workers & Pages** → **Create** → **Pages** 탭 → **Connect to Git** 을 누릅니다.
2. GitHub 연결 권한을 승인합니다. 저장소는 `beast-homepage` 하나만 선택하는 것을 권장합니다.
3. 빌드 설정을 아래 표대로 입력합니다.

| 항목 | 값 |
|---|---|
| Project name | `beast-homepage` |
| Production branch | `main` |
| Framework preset | `None` |
| Build command | `bash tools/build.sh` |
| Build output directory | `dist` |
| Environment variables | 없음. 대표 주소는 `tools/build.sh`의 기본값 `https://beasticehockey.com`을 씁니다. 도메인을 바꾸면 이 값만 고칩니다. |

4. **Save and Deploy** 를 누르면 1~2분 뒤 `https://beast-homepage.pages.dev` 가 열립니다.
5. 이후로는 GitHub `main`에 올라가는 모든 수정(블로그 자동 반영 포함)이 **자동으로 다시 배포**됩니다.

### 2-3. 도메인 구매

| 도메인 | 어디서 사나 | 비고 |
|---|---|---|
| `.com` (beasticehockey.com, beasthockeyclub.com) | **Cloudflare Registrar** (Domain Registration → Register Domains) | 원가 판매. 첫해와 연장 가격이 같습니다. DNS와 SSL이 자동 연결돼 가장 간단합니다. |
| `.kr` / `.co.kr` | 가비아·후이즈 같은 국내 등록업체 | Cloudflare에서는 살 수 없습니다. 구매 후 네임서버를 Cloudflare로 바꿔야 합니다(2-4 참고). |

- 구매할 때 **자동 연장(Auto-renew) 켜기**, **WHOIS 개인정보 보호**를 확인합니다.
- 결제 전 최종 금액을 꼭 확인합니다.

### 2-4. (국내 도메인일 때만) 네임서버를 Cloudflare로 변경
1. Cloudflare → **Add a domain** → 도메인 입력 → **Free** 플랜을 선택합니다.
2. Cloudflare가 알려 주는 네임서버 2개(예: `xxx.ns.cloudflare.com`)를 적어 둡니다.
3. 가비아(또는 구매한 곳) → 도메인 관리 → **네임서버 설정**에서 기존 값을 지우고 위 2개를 입력합니다.
4. 반영에는 보통 몇 분에서 최대 24~48시간이 걸립니다. Cloudflare에 **Active** 가 표시되면 완료입니다.

### 2-5. 도메인 연결
1. Workers & Pages → `beast-homepage` → **Custom domains** → **Set up a custom domain** 을 누릅니다.
2. `도메인.com` 을 추가하고, 이어서 `www.도메인.com` 도 추가합니다. DNS 레코드는 자동으로 만들어집니다.
3. 인증서 상태가 **Active** 가 될 때까지 기다립니다. 보통 몇 분이면 됩니다. HTTPS 인증서는 Cloudflare가 자동 발급하고 자동 갱신합니다.
4. Pages → Settings → Environment variables의 `SITE_URL` 을 `https://도메인.com` 으로 바꾸고 **다시 배포**합니다. Deployments → 최신 항목 → Retry deployment를 누르면 됩니다.
5. www를 대표 주소로 넘기려면 도메인 → **Rules → Redirect Rules** → 템플릿 *Redirect from WWW to root* 를 적용합니다. 무료입니다.

### 2-6. 보안 설정 체크리스트 (도메인 → 각 메뉴)

| 메뉴 | 설정 |
|---|---|
| SSL/TLS → Overview | 암호화 모드 **전체(Full)**, 자동 모드 (Pages는 Cloudflare 내부라 이대로 안전) ✅ 적용됨 |
| SSL/TLS → Edge Certificates | **항상 HTTPS 사용: On**, **자동 HTTPS 다시 쓰기: On**, **최소 TLS: 1.2**, TLS 1.3 On ✅ 적용됨 |
| DNS → Settings | **DNSSEC 사용** ✅ 적용됨 |
| 규칙 → 리디렉션 규칙 | **WWW에서 루트로 리디렉션** (www.beasticehockey.com → beasticehockey.com, 301) ✅ 적용됨. "HTTP를 HTTPS로 (robots.txt 제외)" 규칙은 **꺼 둠** (Cloudflare Pages가 http를 항상 https로 넘기므로 효과 없음) |
| 보안 → Bots | Bot Fight Mode는 **꺼 둠**. 카카오톡·네이버 링크 미리보기 수집기까지 막을 수 있어서. 스팸 공격이 생기면 그때 켭니다. |
| 도메인 등록 정보 | **자동 연장 On** ✅, 이전 잠금(Cloudflare Registrar 기본 적용) |
| 계정 | GitHub·Cloudflare·Google(beast20241209) 모두 **2단계 인증** |

- 보안 헤더(HSTS, 클릭재킹 방지 등)는 저장소의 `_headers` 파일로 이미 적용돼 있습니다.

### 2-7. 이전이 끝난 뒤
- 기존 주소 `beast20241209.github.io/beast-homepage` 는 **예비 주소**로 그대로 둬도 됩니다. 새 주소가 대표 주소(canonical)로 지정돼 있어 검색엔진은 새 도메인을 우선합니다.
- 완전히 정리하려면 Claude Code에 "GitHub Pages 배포 단계 꺼줘"라고 요청합니다. 블로그 자동 반영은 계속 동작합니다.
- 검색 등록(무료)도 합니다. 각 서비스에서 사이트를 추가하고 `https://도메인/sitemap.xml` 을 제출합니다.
  - 네이버 서치어드바이저: https://searchadvisor.naver.com
  - 구글 서치 콘솔: https://search.google.com/search-console
  - 소유 확인용 메타 태그는 Claude Code에 "이 태그 넣어줘"라고 요청합니다.
- 인스타그램 프로필 링크, 네이버 블로그, 밴드 소개글에 새 주소를 넣습니다.

### 검색 등록 현황
| 서비스 | 상태 | 계정 | 비고 |
|---|---|---|---|
| 구글 서치 콘솔 | ✅ 도메인 속성 `beasticehockey.com` 소유권 확인, 사이트맵 제출 완료 | galaxiasm30@gmail.com | 확인용 DNS TXT 레코드(`google-site-verification=…`)는 **지우지 않습니다**. 다른 관리자는 설정 → 사용자 및 권한에서 추가 |
| robots.txt | ✅ `https://beasticehockey.com/robots.txt` (Yeti·모든 로봇 허용, 사이트맵 주소 포함). `tools/build.sh`가 배포 때마다 생성 | - | 네이버 검사는 반드시 `https://` 주소로. `http://` 로 검사하면 301 때문에 "없음"으로 나오지만 정상 |
| 네이버 서치어드바이저 | ✅ 소유 확인 완료 (HTML 태그) | 등록한 네이버 계정 | `index.html`의 `naver-site-verification` 메타 태그는 **지우지 않습니다**. 사이트맵: 요청 → 사이트맵 제출에 `https://beasticehockey.com/sitemap.xml` |


---

## 3. 평소 운영: Claude Code로 수정하기

### 3-1. 시작하기
1. Claude 데스크톱 앱 → Code 탭에서 폴더 `~/Desktop/video-edit/beast_homepage` 를 엽니다.
2. 고치고 싶은 내용을 평소 말투로 요청합니다.

### 3-2. 요청 예시
- "대회 기록에 2027 ○○대회 U12 우승 추가해줘"
- "코치진에 곽형기 수석코치 추가해줘. 사진은 바탕화면 ○○.jpg"
- "이벤트 배너 마감일을 2027년 2월 28일로 바꾸고 문구는 ○○로 바꿔줘"
- "이벤트 끝났으니 배너 내려줘"
- "체험 시간을 토요일 13:00으로 바꿔줘" (예약 달력도 함께 바뀌어야 함을 알려 주세요)
- "갤러리 사진 3번을 이 사진으로 교체해줘"
- "모바일 화면으로 보여줘", "실제 사이트 최종 점검해줘"

### 3-3. Claude가 지켜야 할 작업 순서 (요청 시 그대로 따름)
1. `index.html` 과 `assets/` 를 수정합니다.
2. 로컬 미리보기로 PC 화면과 모바일 375px 화면을 확인합니다.
3. `bash tools/build.sh` 로 빌드가 되는지 확인합니다.
4. 커밋 → `git pull --rebase` → `git push` 합니다.
5. Cloudflare 배포가 끝난 뒤 실제 주소에서 바뀐 내용을 확인합니다.
6. 사진은 장당 300KB 안팎(가로 1200px 이하 JPG)으로 줄여서 넣습니다. 영상은 3MB 이하로 줄입니다.

### 3-4. 되돌리기
- **Cloudflare에서:** Workers & Pages → `beast-homepage` → Deployments → 이전 배포의 `…` → **Rollback** 을 누르면 즉시 이전 화면으로 돌아갑니다.
- **Claude Code에서:** "방금 수정 되돌려줘"라고 요청하면 git으로 되돌린 뒤 다시 배포합니다.

---

## 4. 체험 예약 시스템

- **시트:** 구글 시트 `1-7tfJbtA18LONQW99B5j_fRBHBrClaIONzO9Yc-J8Y8`, 탭 이름 `체험예약`, beast20241209 계정 소유입니다.
- **처리상태 칸:** 신규 → 연락완료 → 체험완료 → 입단 순서로 직접 바꿔 가며 관리합니다.
- **알림:** 예약이 들어오면 icetime30@naver.com과 beast20241209@gmail.com으로 메일이 갑니다. 휴대폰 네이버 메일 앱의 알림을 켜 두세요.
- **알림 받을 메일을 바꾸려면:**
  1. Apps Script 편집기에서 `NOTIFY_TO` 값을 수정하고 저장합니다.
  2. **배포 → 배포 관리 → 연필 → 버전: 새 버전 → 배포** 를 누릅니다. 주소는 바뀌지 않습니다.
  3. 같은 내용을 `tools/booking_apps_script.gs` 에도 반영합니다.
- **지우면 안 되는 것:** `체험예약` 탭, Apps Script 프로젝트 "제목 없는 프로젝트". 지우면 접수가 멈춥니다.
- **접수가 안 될 때:** 홈페이지가 자동으로 문자 접수로 넘어갑니다. 예약이 사라지지는 않습니다.
- **개인정보:** 학부모 연락처가 담긴 시트는 공유 범위를 "제한됨"으로 유지합니다. 체험이 끝나고 입단하지 않은 문의는 6개월 안에 지우는 것을 권장합니다.

---

## 5. 정기 점검

| 주기 | 할 일 |
|---|---|
| 매주 | 예약 시트의 신규 건 처리 |
| 매월 | 휴대폰으로 홈페이지 열어 보기 (영상, 예약, 문자·전화 버튼) |
| 이벤트 종료 시 | 배너 내리기 또는 새 이벤트로 교체 |
| 시즌마다 | 대회 기록, 갤러리 사진, 코치진 업데이트 |
| 도메인 만료 60일 전 | 자동 연장 결제 카드가 유효한지 확인 |
| 연 1회 | 계정 2단계 인증과 복구 연락처 점검 |

---

## 6. 문제 해결

| 증상 | 확인할 것 |
|---|---|
| 수정했는데 홈페이지가 그대로 | Cloudflare → Deployments에서 최신 배포 성공 여부 확인. 휴대폰은 새로고침. |
| 배포 실패(빨간색) | 배포 로그를 Claude Code에 붙여 넣고 "배포 실패 고쳐줘"라고 요청 |
| 아이폰에서 첫 화면 영상이 멈춤 | 저전력 모드 때문. 화면을 한 번 터치하면 재생됨(정상) |
| 블로그 새 글이 안 보임 | GitHub → Actions → Update & Deploy 실행 기록 확인 (3시간 주기) |
| 예약 알림 메일이 안 옴 | 네이버 메일 스팸함 확인. 보낸 사람 beast20241209@gmail.com 수신 허용 |
| "안전하지 않음" 경고 | Pages → 사용자 설정 도메인에서 상태가 '활성'인지 확인. 인증서는 Cloudflare가 자동 갱신 |

## 고스트 중·고등부 홈페이지 (/ghost/)

- 주소: https://beasticehockey.com/ghost/ (비스트와 같은 저장소·같은 배포)
- 파일: `ghost/index.html`, `ghost/404.html`, `ghost/assets/`. 수정 후 푸시하면 비스트와 함께 자동 배포된다.
- 체험 예약은 문자 접수(`SHEET_URL` 비어 있음). 구글 시트로 받으려면 고스트용 Apps Script 주소를 `ghost/index.html`의 `SHEET_URL`에 넣는다.
- 원본 작업 폴더: `video-edit/ghost_homepage` (README에 사진 출처 정리).
