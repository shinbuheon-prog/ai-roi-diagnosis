# 배포 — Cloudflare Pages 자동화

> 수동 재드래그를 없애기 위한 CI 자동 배포. `main`에 `deploy_pages/` 변경이 push되면(=PR 머지 시) 게이트 통과 후 자동으로 `ai-scan-402.pages.dev`에 배포된다.

## 흐름
```
PR 머지 → main push (deploy_pages/ 변경)
  → GitHub Actions (.github/workflows/deploy.yml)
     ① 정직성 가드   ② 구조 계약 체크
     └ 하나라도 실패 → 배포 안 됨(게이트)
  → 통과 시 wrangler pages deploy → 프로젝트 `ai-scan` (도메인 ai-scan-402.pages.dev 유지)
```
- 기존 **직접 업로드(드래그) 프로젝트를 그대로** CLI 배포 → 새 서브도메인 안 생김.
- `deploy_pages/**` 변경 시에만 트리거(문서만 바뀌면 배포 안 함). 수동 실행은 Actions 탭 → Run workflow.

## 오너 1회 설정 (자격증명 = 오너만 가능)

### 1) Cloudflare API 토큰 발급
- Cloudflare 대시보드 → My Profile → API Tokens → **Create Token**
- 권한: **Account · Cloudflare Pages · Edit** (해당 계정 범위)
- 생성된 토큰 문자열 복사(1회만 표시)

### 2) Account ID 확인
- Cloudflare 대시보드 → Workers & Pages → 우측 **Account ID** 복사

### 3) GitHub Secrets 등록
- 리포 → Settings → Secrets and variables → Actions → **New repository secret**
  - `CLOUDFLARE_API_TOKEN` = (1)의 토큰
  - `CLOUDFLARE_ACCOUNT_ID` = (2)의 Account ID

> ⚠️ 토큰은 **Secret으로만** 관리(코드·커밋·로그에 절대 노출 금지). 워크플로는 `${{ secrets.* }}`로만 참조한다.

## 확인 포인트
- **프로젝트명**: `--project-name=ai-scan` (프로젝트 이름 = `ai-scan` / 도메인 = `ai-scan-402.pages.dev`. 2026-07-14 대시보드 확인). 서브도메인이 아니라 **프로젝트 이름**을 사용.
- **production 브랜치**: `--branch=main`이 프로젝트의 production 브랜치와 일치하면 프로덕션 URL로 반영. 다르면 preview로 배포됨(대시보드에서 production 브랜치 확인).

## 보안 경계
- Actions 러너는 리포 전체를 체크아웃하지만 **CF엔 `deploy_pages/`만 업로드** → 내부 `strategy/`·기밀 `.docx`(미추적)는 공개 노출 0.
- 게이트(정직성·계약)를 배포 전 CI로 강제 → 로컬 훅을 우회한 push도 배포 단계에서 차단.

## 설정 전까지
- 시크릿 2개가 없으면 배포 스텝은 실패한다(게이트는 정상 동작). **시크릿 등록 전까지는 기존처럼 수동 드래그** 유지.
</content>
