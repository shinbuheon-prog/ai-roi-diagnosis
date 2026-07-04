# deploy_pages — CF Pages 드래그&드롭 배포 패키지 (최소 공개)

> 광역 앙케이트용 데모 공개 URL 패키지. **포함 = 진단 데모 2파일 + index 리다이렉트만.**
> 제외(비공개 유지): business_funnel(사업 전략)·data_engine_dashboard·sales_sheet·redesign(내부 검토용).

## 배포 (오너·5분)
1. dash.cloudflare.com 무료 가입/로그인
2. **Workers & Pages → Create → Pages → Upload assets**(Direct Upload)
3. 프로젝트명 예: `ai-scan` → **이 폴더(deploy_pages)를 통째로 드래그** → Deploy
4. 발급 URL(예: `https://ai-scan.pages.dev`) 확인 → Forms Q4·Q10 설명에 삽입
   - KR: `…/ai_roi_diagnosis_kr.html` · JP: `…/ai_roi_diagnosis_jp.html`(상호 링크 상대경로=함께 동작)
   - 채널 파라미터: `?v=A|B`(A/B)·`?pilot=<코호트>`(익명 해시) 그대로 사용 가능
5. **재배포**: `demo/` 원본 수정 시 아래 동기화 1줄 실행 후 같은 화면에 재드래그(새 버전 생성)

```powershell
Copy-Item "..\demo\ai_roi_diagnosis_kr.html","..\demo\ai_roi_diagnosis_jp.html" . -Force
```

## 성질 (정직·안전)
- noindex·외부 API 0·PII 0(GAS_URL 빈 값=네트워크 0·localStorage만) — 공개해도 적재·비용 발생 없음.
- 결과 코드(`AIS2|…`)는 클라이언트 생성 → 응답자가 Forms Q10에 붙여넣는 서버리스 회수.
- ⚠️ 데모 원본(demo/)과 이 폴더는 **복사본 관계** — 원본 수정 후 동기화 잊으면 구버전 배포됨(위 1줄).

## 배포 기록
- **2026-07-02 v1 배포 완료(오너)**: 프로젝트 `ai-scan-402` → `https://ai-scan-402.pages.dev` (KR `/ai_roi_diagnosis_kr` · JP `/ai_roi_diagnosis_jp`) — curl 검증: 루트 리다이렉트 200·noindex·파라미터 동작·.html→308 정규화.
- **2026-07-03 v2 재배포 완료(오너)**: 피드백 배치1(앙케이트 CTA·결과코드 상단·8원칙 A~H 범례·H 선택지)+배치2(본사 기준: 규모6·업종15·AWS도입8·AIS2) — curl 검증: **공개본=로컬 바이트 동일(KR/JP)**·구버전 마커(b_auth·AIS1) 0.
- **2026-07-03 v3 재배포 완료(오너)**: 테스터 피드백 배치3(초안 자동복원 saveDraft/restoreDraft·CTA 메리트 강화 「업종별 벤치 요약」·용어 주석·팀/부서/전사 예고) — 캐시버스트 curl 검증: 배치3 마커 전부 present·공개본=로컬 바이트 동일(KR/JP). ※재드래그 직후 전파 지연 있을 수 있음(캐시버스트로 확인).
- **2026-07-04 v4 재배포 완료(오너)**: ①2축 CTA(①시장/②표본 벤치 약속) ②**벤치 리포트 신규 공개**(`/bench_report_IT_jp`·개인화 `?pct=&weak=`·N 게이지·이식 포지셔닝) ③8원칙 원천 정합 처방(A 축혼동 해소·F 3분류·G 최적화 계기) — curl 검증: 3파일 공개본=로컬 바이트 동일·전 마커 present. ※배포 패키지가 3파일이 됨(계약 체크 PAIRS 커버).

— 2026-07-02 (배포 대상 2+1파일·최소 공개 원칙)
