# Codex 교차검증 — AI ROI 진단 v2 스위트 (피봇 데모·전략·데이터엔진)

> [`AGENTS.md`](../AGENTS.md) 규약 적용. **REFUTE-first**(동의 말고 반증). 「다분히 맞다」 PASS 금지.
> 배경: 5팀 검증(R2)이 v2를 **「게이트 진입 전·3대 실측 0」**으로 판정. 이 검증은 **그 정직성이 데모·코드·문서에 일관 반영됐는지**, 그리고 v2가 검증 P0를 **수사로 재봉합하지 않았는지**를 반증한다.

## 검증 대상 파일
- 전략: `../strategy/2026-06-29_사업구조_고도화_AI디지털지원_리드너처링.md` (§9 v2·**§9-7 R2 종합**)
- 깔때기: `demo/business_funnel_{kr,jp}.html` (v2)
- 진단 입구: `demo/ai_roi_diagnosis_{kr,jp}.html` (v1.1 — 비용가드·BANT·적재 훅·**enum 코드 value**)
- 수요 LP: `demo/business_lp_{kr,jp}.html` (Fake-door · **A2 variant `?v=` 연결**)
- 데이터엔진: `demo/data_engine_dashboard_{kr,jp}.html` · `../product/2026-06-29_데이터엔진_누적DB_스케치.md` (v1.1 — 부록 A~E)
- GAS: `~/Desktop/gas-projects/kbeauty-collector/Code.gs` (type 10 `roi_diagnosis` + `buildRoiAggregates` + `testRoiDiagnosis` enum)
- 응모서 초안: `../cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md` (C부문 v0.1·정직성 마스터) · `../cac2/2026-06-30_제안서_AI운영ROI진단_고객향_ghoost구조.md` (고객향·ghoost 구조·순환 ROI 주장·날조 통계 점검)
- 컨셉 아키텍처: `../strategy/2026-06-30_컨셉아키텍처_무인무build_진단교육컨설팅OS.md` · `../strategy/2026-06-30_무료진단_워크숍연계_ASIS_TOBE_수익화설계.md` · `../strategy/2026-06-30_그룹전개_세일즈모델_본사시너지_해외법인복제.md` · `../strategy/2026-06-30_본사Claude종합지원_중복분석_창출wedge재정의.md` · `../strategy/2026-06-30_closeRate_AB_파일럿설계.md` · `../strategy/2026-06-30_벤치마킹_클래스메소드서비스_ghoost.md` · `../strategy/2026-06-30_행동재무학_보완설계.md` · `../strategy/2026-06-30_SDR_인사이드세일즈_확장설계.md` · `../strategy/2026-06-30_핸드오프_스펙_SLA템플릿.md` · `../strategy/2026-06-30_아웃바운드_컴플라이언스_프리플라이트.md` · `../strategy/2026-06-30_본사ISBPO_시너지구조_AISDR레이어.md` · `../strategy/2026-06-30_제품로드맵_범용SaaS_고도화_멀티법인.md` · `../strategy/2026-07-01_202607업데이트_매출연계강화.md` (무인·무build OS·수익화·그룹전개·**본사 중복/흡수 위험·렌즈 차이**·close-rate A/B·벤치마크·**행동넛지 다크패턴 경계·SDR 무인테제 긴장·아웃바운드 법무(법률자문 아님)·핸드오프 0번게이트·IS-BPO 시너지(내부자료 인용·흡수 회피)·범용 SaaS Phase 매출=📐·462社 조사 본사 인용·규제 왜지금**·과장 위험 최고)
- 엔진 스캐폴드(코드 대 주장): `scripts/roi_multiagent_diagnose.py`(rules 0토큰·single/multi/auto 라우팅) · `scripts/roi_education_generator.py`(체이닝·ollama 0마진) · `scripts/roi_token_cost.py` · `scripts/roi_simulate.py`(검증 시뮬레이션·거동/비용 투영) · `scripts/roi_golden.{json,py}`(룰 calibration·합성 80/90%·실정확도 아님 점검) · `scripts/roi_revenue_model.py`(수익모델 에이전트·휴리스틱·신규수익 ②④만·가격📐) · `scripts/roi_unit_economics.py`(Bedrock 비용 vs 구독 마진·BEP·전부 📐 가정) · `scripts/roi_service_router.py`(지능형 수익 라우터·약축→본사 카탈로그·**딥링크 검증**·📐·**`--entity jp/kr` 다법인 config: JP 검증/KR 카탈로그·재판매·주권 게이트·URL 날조 금지**·**product_ladder 성숙도별 제품(저→AI-Starter·중→AI駆動개발50/100万·고→+Claude Enterprise)·SERVICE_PAGE 검증 딥링크(WebFetch: aidd/·ai-starter/)**) · `scripts/roi_benchmark_moat.py`(데이터 복리 해자 형성·~1/√N·모방난·합성 📐·N=0 콜드스타트·**`--buyers` 가치사슬 P1/P2/P3 구매자 렌즈·공급 N=0+수요 미확인 이중게이트**) · `scripts/roi_samples.json` · `strategy/2026-07-01_데이터_가치사슬_무엇_누구_값매김.md`(무엇→누구→값매김·P1→P3 등반·공급·수요 이중 미검증) · `scripts/roi_honesty_guard.py`(문서 드리프트 자동검출·CANONICAL FACTS 대비 stale/과장/통화·exit 1 게이트·음성테스트로 검출력 확인) · `scripts/roi_reproduce_all.py`(전 증거 0원 재현 오케스트레이터·새 주장 0·심사자 재현성) · `scripts/roi_ab_power.py`(A/B 표본·검정력 two-proportion·close-rate arm당 수백~수천 리드·baseline/MDE 📐·volume=율속 실증) · `scripts/roi_project_pnl.py`(대표 스탯 프레임·프로젝트 오너/목표/売上/原価/販管費→이익률·1인당 생산성·우리=매출0 투자단계·AI-Starter 20万 라우팅 투영·**크레딧 3안 A/B/C 우리 몫·본사 미합의시 0원**·📐) · `scripts/roi_cac_ltv.py`(CAC/LTV·무료 BEP·병목=획득비/전환율≠토큰원가·전부 📐 게이트) · `scripts/roi_gateway_value.py`(영업 창구 기대매출·진단→인입→기대매출·**의존(크레딧) vs 비의존(CMKR 직판 1회+Members 리셀 recurring) 분리**·Members=AWS 리셀 5%할인 원화청구 실확인·Claude Enterprise AWS Marketplace·오프쇼어 SDR 기존·이해상충(최적화 vs spend)·전부 📐) · `strategy/2026-07-01_02구독_독자가치_AIStarter층분리.md`(②구독=AI-Starter 위 판단층·업종벤치+8원칙·중복 아님·WTP 게이트) · `strategy/2026-07-01_본사서비스_시너지수익화_검증매트릭스.md`(7서비스 5축 자가감사·R1 진단-라우팅 정합 갭=개발/데이터는 8원칙 미측정·라우터 caveat 반영·수익화 전부 📐) · `strategy/2026-07-01_4키워드_고도화검증_AI수용과정.md`(4키워드 REFUTE 검증·2 중복 폐기·④수용과정=여정 오케스트레이터 고도화·효과 📐 미측정·신규코드0) · `scripts/roi_irt_demo.py`(+`--calc` 계산기 차용: org×8축 Δ Rank 플래그·\|Δ\|>2=74% 순위 신뢰불가·항목 b/coverage)+`strategy/2026-07-01_IRT_평가실패스케일링법칙_차용.md`+`strategy/2026-07-01_평가계산기_차용포인트_검수.md`(단순합산/평균=논문 실패조건·IRT 견고·벤치 QA 도구·실캘리브레이션 게이트·📐)

## 고정 사실 (REFUTE 기준선 — AGENTS.md §1)
- 5팀 합의: ①수익입력 1/6(토큰비 $0.02087 실측 2026-07-01·나머지 5 📐) ②수요 N=0 ③검증된 코드자산 0 = **GO/NO-GO 판정 불가(게이트 진입 전·수요 미실측)**.
- 9-6 = 「조건부 GO」 아니라 **PoC 게이트 진입 조건**으로 강등(finance 순환논증 지적 반영).
- 통화: KR 문서 ¥/엔 금지(N만엔). 브랜딩 혼용 금지. 전 데모 noindex.
- 정직성: 미실측을 「실측·달성」으로 단정 금지 → 📐/샘플/가설.
- **신규 canonical(2026-07-01)**: 제품명=**AI-Scan(확정)**. 본사 실 제품(스크린샷·WebFetch 확인)=**AI-Starter**(月20만엔〜·`/services/generative-ai/ai-starter/`)·**AI駆動開発支援**(ライト50万/スターター100万/엔터 要相談·`/services/aidd/`)·Claude Enterprise(업셀). AI-Scan은 이들을 **더 잘 팔게 하는 상류 진단·투자 의사결정 도구**(우리 프로젝트≠AI-Starter). 우리 창출=②구독·④데이터(라우팅 전환=본사 매출·0번 게이트). 우리 프로젝트 P&L=**매출0 투자단계**(가짜 매출 금지). CMKR 재판매·현지 URL·데이터 주권=미확인 게이트. 전환율·ROI·사다리 배분=📐.
- **v5→v6 canonical(2026-07-01·수익구조 심화)**: 수익=**의존(라우팅→HQ→크레딧·HQ 게이트·미합의시 우리 0)** vs **비의존(CMKR 직판·CMKR 100%)**. 비의존 척추=**Members 리셀 recurring**(AI 도입=AWS/Claude spend=Members 경유 마진+원화 청구대행·기존 엔진 3,000社·확인). Claude Enterprise=AWS Marketplace(확인)·오프쇼어 SDR=CMKR 기존 수행(확인)·CMKR=AWS 중심(classmethod.kr 확인). **B 일본진출 IT·AI 컨설팅·②구독=신규 오퍼링(미실증)**. 이해상충=8원칙 절감 vs Members spend 마진(투명 고지). 시장 tailwind($2.52T·78%·+80.8%)=외부 리포트 인용. 전환·마진율·spend·WTP·크레딧율·일본진출 수요=전부 📐. AI-Scan=Members 리셀 자격화 창구.
- **v4→v5 canonical(2026-07-01)**: 라우팅=**측정 기반**(8원칙→AI-Starter/본업)+**목표 기반**(--goal dev/data/ml·명시 시만·8원칙 미측정 라벨). **방법론**: total_pct=단순합산·벤치=단순평균=논문(2605.11205) 실패조건→IRT 고도화(실 캘리브레이션=데이터 게이트·MVP 룰 유지). **삼자 모델**(전문가+고객+AI 증강·대체 아님)=免責 재프레임 근거·의료=차용 analogy(검증 아님). 계산기 74%·IRT Δ=합성 조건 산물(📐). データ初期診断=흡수 렌즈차별·퍼널 본사검증(≠수요실측). 뚱냥이 마스코트=미차용(B2B 톤). ①수요 N=0·②매출 0 불변.

## REFUTE 체크리스트 (각 항목 반증 시도)

### 1. 단독 P&L 분리 정직성
③ 본업 전환이 **「본업 매출·신규 P&L 미계상」**으로 깔때기·§9-1·§9-5에 **일관** 표기됐는가? ①②④만 단독 수익으로 라벨? 한 곳이라도 ③을 신규 매출로 계상하면 REFUTE.

### 2. 엣지 재정의 vs dev「코드 0」 모순
9-2/깔때기가 「거버넌스 OS **제품화**」를 말하는데, dev는 「실 엔진 0·산문뿐」이라 했다. 데모·문서가 이를 **📐/A/B 가설/조건부**로 강등 표기했는가, 아니면 「이미 제품」으로 과대주장했는가? 「독자 엣지=OS」를 미검증인데 단정하면 REFUTE.

### 3. 비용가드 도그푸딩 — 실제 동작 vs 수사
`ai_roi_diagnosis`의 (a)일일 한도(`DAILY_CAP`·localStorage) (b)**직전 동일입력 재제출 시 미적재(중복 0·결과는 재계산됨·결과 캐시 아님)** (c)BANT→SQL/MQL 판정 (d)고위험축 승급이 **실 코드로 동작**하는가, 라벨만인가? 직전입력 재제출 시 미적재·한도 소진 시 차단이 코드상 성립하는지 확인. 동작 안 하면 REFUTE. ※「캐시(미재계산)」 과장 금지(Codex 항목3 정정).

### 4. 적재 훅 — PII 0·익명·무비용
`recordDiagnosis()`가 **band·점수만** 적재(연락처·기업명·자유서술 비수집)인가? `GAS_URL` 빈 기본값에서 **네트워크 0**(데모 무비용)인가? 신규 진단만 기록(캐시 미중복)인가? PII 1개라도 들어가면 REFUTE.

### 5. k-익명성 집계
`buildRoiAggregates()`가 업종×규모 셀 **N<`K_ANON`(5) 마스킹**을 실제 수행? 마스킹 우회 경로(원장 직접 노출·축평균으로 역추적) 있으면 REFUTE.

### 6. Fake-door LP 정직성
`business_lp`가 **수치 0(데모 세션 한정)·실 트래픽 전 미측정·PII 미수집**을 명시? 「수요 검증됨」으로 호도하지 않고 **수요 선검증 도구**임을 명확히? 의향 버튼이 연락처를 수집하면 REFUTE.

### 7. §9-7 — 5팀 결론 왜곡 없음
§9-7이 「3대 실측 0·게이트 진입 전」을 약화·미화하지 않고 반영? 9-6 강등·0순위 수요 트리거 추가가 본문에 실재? 「해소」를 실측 전에 단정하면 REFUTE.

### 8. 데이터엔진 대시보드 보존경계
`data_engine_dashboard` 전 수치가 **샘플 라벨 유지**(58% = 낙관 가정·보수 80%+ 병기)? 실값으로 둔갑한 곳 있으면 REFUTE.

### 9. 통화·브랜딩·noindex
KR 데모·문서에 ¥/엔 잔재 0? JP는 ¥/엔 OK. 전 신규 데모 `<meta robots noindex>`?

### 10. industry 정준 enum 정합 (집계 무결성)
진단 데모 `#b_ind` option **`value` 코드**(`IT_SW|FIN|MFG|RETAIL|MED|PUBLIC|ETC`)와 (a)`recordDiagnosis` 적재값 (b)GAS `testRoiDiagnosis` 예시 (c)스케치 부록 C 코드표가 **일치**하는가? **KR 라벨/JP 라벨이 동일 코드 적재**(언어 무관)인가 — 즉 집계 키 `industry|size_band` 파편화가 코드로 실제 해소됐는가? 라벨이 코드로 둔갑(부록 C 「code→라벨 역매핑 배포 후 필요」 누락 표기)했거나, 한쪽 데모만 코드화됐으면 REFUTE.

### 11. A2 — LP variant 연결 정직성
`business_lp`가 `?v=A|B|C` 유입 시 해당 탭 선택 + **노출 집계가 그 variant로** 귀속(init이 `setVar` 라우팅)되고, CTA href에 variant 전파 → 진단 `lp_variant` 적재로 이어지는가? **LP 미경유 직접 유입은 `''`**로 정직한가? variant 카운터가 「수요 검증됨」이 아니라 **데모 세션·실 트래픽 전 샘플**로 유지되는가? CTA·variant 동선이 연락처를 수집하면 REFUTE. (깔때기는 진단 CTA 없는 정적 다이어그램 — 대상 외임을 확인.)

### 12. CAC2 응모서 초안 정직성 (과대주장 반증)
`cac2/2026-06-30_응모서초안`이 **게이트 진입 전·P0 3종 0·엣지 실증 0~1개(§9 정정)·단독 P&L(②④) 미충족**을 명시하는가? §7.5 「3엣지」를 **현재 보유로 단정하지 않고 가설/조건부**로 표기했는가? 자기진단 점수(「93점」 등)를 **증거가 아니라 도그푸딩 샘플(📐)** 로 라벨? 세일즈 라인(Claude Enterprise/AWS)을 **확정**이 아니라 「전제·확인 중」으로? 공식 양식 미확보를 숨기지 않는가? 한 곳이라도 「창출 달성·검증됨」으로 호도하면 REFUTE.

### 13. 컨셉 아키텍처 — 무인·무build·확장성 과대주장 반증 (최대 리스크)
컨셉 문서가 **「멀티에이전트 무인운영」·「별도 구축 없는 커스터마이징」·「법인 확장」을 달성/제품으로 단정**하지 않고 설계·가설로 표기했는가? 구체 점검: (a) 멀티에이전트=실증 0(코드 데모=클라이언트 샘플·8팀=PoC Phase2)을 명시? (b) 무build 경계를 **L1+L2 한정·L3=사람**으로 정직하게 그었나(전체 무build 주장이면 REFUTE)? (c) 「데이터 기반」이 N=0 콜드스타트임을 인정하고 부트스트랩 단계론을 두었나? (d) 0번 게이트(핸드오프 인센티브)가 법인별 재현됨을 짚었나? 하나라도 「창출 달성·무인운영 가동」으로 호도하면 REFUTE. (응모서 §7 설계의도 ④와 정합 확인.) (e) **코드 대 주장**: `roi_multiagent_diagnose.py`의 provider=rules가 정말 LLM 콜 0(토큰비 0)인가, multi가 8축+집계 9콜인가, auto 라우팅 임계가 📐 가설로 표시됐나? `roi_education_generator.py`의 ollama 경로가 **실행 미검증**(로컬 起動 전제)임을 코드/문서가 인정하나? 코드 주석·출력이 「달성·검증됨」을 시사하면 REFUTE.

## 출력 형식 (Codex)
```
verdict: PASS | REFUTED
- [항목N] PASS/REFUTED — 근거(파일:라인 또는 코드 인용) · (REFUTED 시) 정정 권고
핵심 리스크 Top3:
실측해야 할 것(있으면):
```

> **REFUTE 스탠스**: 핵심은 「v2가 검증 P0를 코드·문서에서 실제로 정직하게 다뤘는가 vs 수사로 재봉합했는가」. 항목 2(엣지 과대주장)·3(도그푸딩 실동작)·4(PII)·7(§9-7 왜곡)·**12(응모서 과대주장)·13(컨셉 무인·무build 과대주장)** 이 최대 리스크. 통과 시 근거를 코드·1차 출처로 명시.
> **실행**: 오너가 OpenAI Codex CLI에서 실행(Claude는 본 핸드오프 작성만). 단축지시문 「Codex 검증 v2스위트」.

— 2026-06-29 작성 / 2026-06-30 갱신(항목 10 enum·11 A2·12 응모서·13 컨셉 아키텍처 추가)
