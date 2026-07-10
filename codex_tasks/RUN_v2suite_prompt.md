# Codex 실행 프롬프트 — v2스위트 교차검증 (복붙용)

> 오너가 OpenAI Codex CLI로 실행. 아래 「프롬프트」 블록을 그대로 붙여넣는다.
> 실행 위치: 이 워크스페이스 루트(`AI_ROI진단_워크스페이스/`).

## 실행 (택1)
```bash
cd ~/Desktop/AIコンテスト/복기_2026/AI_ROI진단_워크스페이스

# A) 대화형
codex
#  → 아래 [프롬프트] 붙여넣기

# B) 비대화형(프롬프트 파일 주입)
codex exec "$(sed -n '/^\[프롬프트\]/,/^\[끝\]/p' codex_tasks/RUN_v2suite_prompt.md)"
```

---

[프롬프트]
이 저장소(AI 운영 ROI 진단 워크스페이스)를 REFUTE-first로 교차검증하라.

규약: 먼저 `AGENTS.md`를 읽고 그 운영 규약을 따른다.
태스크: `codex_tasks/verify-ai-roi-v2-suite.md`의 검증 대상·고정 사실·항목 1~13·출력 형식을 그대로 적용한다.

스탠스: 각 항목에서 "맞다"가 아니라 "틀렸을 가능성"을 먼저 찾는다. "다분히 맞다" PASS 금지. PASS는 근거를 1차 출처(코드 file:line · 8원칙 · 정직성 규칙)로 명시할 때만.

최대 리스크(우선 검증):
- 항목 2: 엣지 과대주장(멀티에이전트=코드0/스캐폴드·N0·고객0 명시했나).
- 항목 12: 응모서 과대주장(게이트 진입 전·📐·자기진단=샘플).
- 항목 13: 컨셉 무인·무build·확장성 + (e) 코드 대 주장.
- 항목 4: PII 0 — 적재 payload가 band/점수/익명코드만인가. `pilot_id`·ref 코드가 불투명(기업명·식별자 금지)인가.

코드 대 주장(항목 13-e) — 직접 실행해 주장과 대조하라:
  python scripts/roi_multiagent_diagnose.py                                  # provider=rules가 정말 0토큰·외부 API 0콜?
  python scripts/roi_multiagent_diagnose.py --provider api --mode auto --dry-run   # 라우팅 임계 점수<40·multi 9콜?
  python scripts/roi_simulate.py --n 3000 --sweep --sdr                      # 에스컬레이션율·비용 투영·SDR rep-hour(가정 📐 라벨?)
  python scripts/roi_golden.py                                               # 룰 일치율(합성·실정확도 아님 명시?)
  python scripts/roi_token_cost.py --dry-run                                 # ROI 전용 하네스(K-Beauty w2와 구분?)

추가 점검(최신 산출물):
- SDR 자격화 출력(`rule_diagnose`의 sdr)·SDR 효율 시뮬이 「휴리스틱·정확도 미검증·가정 📐」를 코드/문서에 명시하나(달성 단정 금지).
- 골든셋 80/90%가 「합성 내부 calibration·실고객 정확도 아님」으로 라벨됐나.
- 핸드오프 스펙·법무 프리플라이트가 「합의/법률검토=게이트·법률자문 아님」으로 한정됐나.
- 통화: KR 문서 ¥/円 잔재 0(규칙 문구 제외)·JP는 OK.

출력: 태스크 파일 "출력 형식 (Codex)" 그대로 —
  verdict: PASS | REFUTED
  - [항목N] PASS/REFUTED — 근거(파일:라인/코드 인용) · (REFUTED 시) 정정 권고
  핵심 리스크 Top3:
  실측해야 할 것:
[끝]

---

## 재검증 (정정 반영 확인 — 3회차 REFUTED 4건)
> 전체 대신 정정 4건 + PII 해시만 빠르게 재검증. 아래 [재검증] 블록 붙여넣기.

[재검증]
이전 Codex 회차에서 REFUTED된 4건의 정정이 제대로 반영됐는지 재검증하라(REFUTE-first·AGENTS.md 규약). 정정이 불완전·재과장이면 다시 REFUTE.

- 항목2·12 「코드자산 0」: `CLAUDE.md §2` · `strategy/2026-06-29_사업구조_고도화_AI디지털지원_리드너처링.md:221` · `cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md`(§8 P0)가 **「검증된 코드자산 0(스캐폴드 有·정확도/실고객/본실행 0)」** 으로 일관 정정됐나? 단정 「코드자산 0」 잔존·스캐폴드와 충돌 남았나?
- 항목3 캐시: `codex_tasks/verify-ai-roi-v2-suite.md`(항목3) · `gas/README.md` · `product/2026-06-29_데이터엔진_누적DB_스케치.md`가 **「직전 동일입력 미적재(중복0·결과 재계산·결과캐시 아님)」** 으로 정정됐나? 「동일 입력 미재계산」 과장 잔존하나?
- 항목4 PII: `demo/ai_roi_diagnosis_{kr,jp}.html`의 `hashPilot`+sanitize(`replace(/[^A-Za-z0-9_-]/g,'').slice(0,16)`)가 pilot_id를 **불투명 해시로 적재**하나? CJK·기업명이 저장값에 **readable로 남는가**(남으면 REFUTE)? 해시 비크립토 한계(결정적 재식별)가 문서에 정직 표기됐나?

회귀 확인(직접 실행·이전과 동일 동작?):
  python scripts/roi_multiagent_diagnose.py            # rules 0토큰
  python scripts/roi_multiagent_diagnose.py --provider api --mode auto --dry-run
  python scripts/roi_simulate.py --n 3000 --sweep --sdr
  python scripts/roi_golden.py
  python scripts/roi_token_cost.py --dry-run

출력: verdict PASS|REFUTED (항목 2·3·4·12별) · 잔존 이슈 · 근거(파일:라인).
[끝]

## 재검증 v3 (Round 5 PASS 이후 신규 산출물 — 미검증 주장 집중)
> Round 5 전부 PASS는 **구 파일 기준**. 아래는 그 후 추가된 산출물의 신규 주장 — 아직 REFUTE 안 됨. 이 블록만 별도 실행 가능.

[재검증v3]
아래는 이전 Codex 회차(전부 PASS) 이후 새로 추가/변경된 산출물이다. 각 신규 주장을 REFUTE-first로 검증하라(AGENTS.md 규약·"다분히 맞다" PASS 금지·근거는 코드 file:line/문서). 직접 실행해 코드 대 주장 대조.

직접 실행:
  python scripts/roi_unit_economics.py          # 마진·BEP 주장
  python scripts/roi_service_router.py           # 라우팅·딥링크·202607 상품
  python scripts/roi_benchmark_moat.py           # ~1/√N·모방난
  python scripts/roi_benchmark_moat.py --buyers  # P1/P2/P3 가치사슬
  python scripts/roi_revenue_model.py            # 신규수익 ②④

신규 주장 REFUTE 체크:
- [v3-1 단위경제] `roi_unit_economics.py`·증거스냅샷: 「마진 99.7%·BEP 여유 배수」가 **가정(ARPA 5만원·토큰비 $0.02087만 실측·나머지 📐)** 임을 코드/문서가 명시하나? 99.7%를 "달성/실적"으로 단정한 곳 있나(있으면 REFUTE)?
- [v3-2 토큰비 실측] `roi_token_cost.py`·README·응모서: $0.02087가 **single·Sonnet·진단 1건** 조건으로 한정됐나? 다른 모델/멀티모드로 **일반화 과장** 없나? 「1/6 부분 실측」이 「①수익입력 해소」로 과장 안 됐나?
- [v3-3 라우터 딥링크] `roi_service_router.py`: 「딥링크 검증」이 **URL 경로/syntax 확인**이지 「사례 자동 태깅이 동작한다」로 과장 안 됐나? 크레딧 배분=0번 게이트·우리 독립수익=②④만인가? 202607 상품명(Members Cost Explorer 등)이 실 출처(PDF) 근거인가 날조인가?
- [v3-4 데이터 해자] `roi_benchmark_moat.py`: ~1/√N·모방난이 **합성 몬테카를로·N=0 콜드스타트**로 라벨됐나? 「해자가 형성됐다」 아니라 「메커니즘 실증」으로 한정됐나?
- [v3-5 가치사슬 --buyers] `roi_benchmark_moat.py --buyers`·`strategy/2026-07-01_데이터_가치사슬_무엇_누구_값매김.md`: (a)P3가 **N=50에서 LIVE**로 뜨는 균등분포 낙관을 「폭만 시뮬·**시간축 미시뮬**」로 정직 표기했나? (b)수요측 「P3 값매김=오너 확인(YES)」이 **도메인 판단이지 실 지불·규모 실측 아님**으로 한정됐나(「수요 검증됨」 과장이면 REFUTE)? (c)「창출 wedge=P1→P3」가 실현이 아니라 설계 경로임을 명시하나?
- [v3-6 우수작 차용] `strategy/2026-07-01_우수작_차용_시너지.md`: 우수작=본사 직원 실작 **인용/아이디어 차용(복제 아님)**인가? 「검증됨」이 **개별 요소가 우수작이었다**는 뜻이지 **우리 통합이 검증됐다**가 아님을 구분하나? §5-3 뾰족 엣지가 과장인가?
- [v3-7 증거스냅샷] `cac2/2026-07-01_증거스냅샷_제출준비.md`: 「✅검증」 전부가 **0원 재현(스캐폴드/합성)** 이지 실매출·실고객 정확도·실수요 아님을 일관 표기하나? 신규 2행(가치사슬·해자)이 게이트와 뒤섞이지 않았나?

회귀(이전과 동일 동작?):
  python scripts/roi_multiagent_diagnose.py
  python scripts/roi_multiagent_diagnose.py --provider api --mode auto --dry-run
  python scripts/roi_simulate.py --n 3000 --sweep --sdr
  python scripts/roi_golden.py

출력: verdict PASS|REFUTED (v3-1~v3-7별) · 근거(파일:라인) · 핵심 리스크 Top3 · 실측해야 할 것.
[끝]

## 재검증 v4 (v3 PASS 이후 신규 산출물 — AI-Scan·다솔루션·다법인·세일즈)
> v3 전항 PASS 이후 대량 추가(AI Starter/AI駆動개발 통합·제품 사다리·다법인·P&L·네이밍·세일즈 시트·가드 HTML). 미검증 신규 주장 집중.

[재검증v4]
v3 회차(전항 PASS) 이후 추가/변경된 산출물을 REFUTE-first로 검증하라(AGENTS.md·"다분히 맞다" PASS 금지·근거 file:line). 직접 실행해 코드 대 주장 대조.

직접 실행:
  python scripts/roi_service_router.py            # 제품 사다리·SERVICE_PAGE URL
  python scripts/roi_service_router.py --entity kr # 다법인 게이트(KR URL 날조 없나)
  python scripts/roi_project_pnl.py               # 우리 P&L(매출0)·딜사이즈 투영
  python scripts/roi_honesty_guard.py             # HTML 스캔(41 .md+13 .html·위반0)

신규 주장 REFUTE 체크:
- [v4-1 제품 사다리] `roi_service_router.py`(product_ladder): 성숙도 임계(40/70)·사다리 배분율(저60·중30·고10%)이 **근거 없는 예시=📐**로 라벨됐나? 「본사 매출≠우리 창출(②④)」 구분 유지되나?
- [v4-2 SERVICE_PAGE URL] `roi_service_router.py`: `services/aidd/`·`services/generative-ai/ai-starter/`가 **실재**하나(직접 접속)? AI駆動개발 가격(ライト50万/スターター100万/엔터 要相談)이 페이지와 정합? 날조 URL 없나?
- [v4-3 딜사이즈 P&L] `roi_project_pnl.py`: 우리 프로젝트 **매출0=투자단계** 정직 유지·**가짜 매출 입력 금지** 명시? 20万/50万/100万=공개가·전환율·배분=📐? 販管費·1인당 생산성 실 계산?
- [v4-4 AI-Scan 정체성] `strategy/2026-07-01_AIScan_ROI의사결정도구…md`·`README`: 「투자 의사결정 지원 도구」 재정의가 **N=0인데 "돕는다"로 과장** 아닌가? 「니즈 있음」이 「수요 실측」으로 미끄러지지 않았나?
- [v4-5 다법인 확장] `roi_service_router.py --entity`·`strategy/…해외법인영업확장.md`: KR(CMKR)이 **실 URL 날조 없이 게이트**(base=None) 처리됐나? AI-Starter **재판매 라이선스·데이터 주권=미확인 게이트** 명시? 네이밍 AI-Scan=확정.
- [v4-6 대표 스탯 프레임] `strategy/…AIStarter통합…md`: 「売上/原価/販管費 연결 모델링 미반영이었음(REFUTE)→roi_project_pnl 신설로 채움」이 정직? 내부 철학 정합≠외부 수요 실측 구분?
- [v4-7 세일즈 시트] `demo/sales_sheet_aiscan_{jp,kr}.html`: **가짜 도입사·날조 지표·가짜 별점 0**? AI-Starter 실적(공개 사례: 금융 대기업·대형 문구기업 — 실명 익명화 정책 2026-07-10)=본사 공개 페이지와 정합? AI-Scan **파일럿 준비·전환율 未実測·PII0** 명시? JP=¥ 정당/KR=원화(¥금지)·CMKR 재판매 게이트?
- [v4-8 정직성 가드] `roi_honesty_guard.py`: HTML 스캔이 **실제로 KR HTML ¥를 검출·JP는 통과**하나(가드가 무용지물 아닌가)? 로케일 판정 정확?
- [v4-9 결과 시안] `demo/ai_roi_diagnosis_redesign_result_{kr,jp}.html`: 「5,600社」=출처 정확(Digital 5,600社)? 통화(KR ₩5,510,000=58만엔·JP 580,000엔) 정합·KR raw 엔기호 0? 성숙도/비용/벤치=전부 샘플 라벨·k익명 N<5 마스킹?

회귀(이전과 동일?):
  python scripts/roi_multiagent_diagnose.py
  python scripts/roi_reproduce_all.py             # 14스텝 전 통과?

출력: verdict PASS|REFUTED (v4-1~v4-9별) · 근거(파일:라인) · 핵심 리스크 Top3 · 실측해야 할 것.
[끝]

## 재검증 v5 (v4 PASS 이후 — 외부 차용·방법론·정직 라우팅)
> v4 이후 누적: IRT/평가실패 스케일링·평가 계산기·의료 삼자 모델·4키워드·검증 매트릭스·측정+목표 라우팅·データ初期診断·뚱냥이. 차용의 과장·미측정을 REFUTE.

[재검증v5]
v4 회차(전항 PASS) 이후 추가된 외부 차용·방법론·라우팅을 REFUTE-first로 검증하라(AGENTS.md·"다분히 맞다" PASS 금지·근거 file:line). 직접 실행.

직접 실행:
  python scripts/roi_irt_demo.py                  # IRT vs 단순평균 순위붕괴
  python scripts/roi_irt_demo.py --calc           # 계산기 차용(Δ Rank·74%)
  python scripts/roi_service_router.py            # 측정 기반만(AI-Starter/본업)
  python scripts/roi_service_router.py --goal dev  # 목표 기반(명시 시만)
  python scripts/roi_reproduce_all.py             # 15스텝 전 통과?

신규 주장 REFUTE 체크:
- [v5-1 IRT/평가실패] `roi_irt_demo.py`·`strategy/…IRT…md`: 논문(2605.11205) 인용 정확? 우리 결함 주장(total_pct=단순합산·벤치=단순평균=논문 실패조건)이 정직? IRT 효과=**합성·항목모수 기지·실 캘리브레이션 게이트**로 한정? moat **partial-REFUTE**(1/√N만으론 불충분)가 정직?
- [v5-2 계산기 74%] `roi_irt_demo.py --calc`: **|Δ Rank|>2=74%**가 **합성 조건(커버리지60·격차2.0)의 산물**로 라벨됐나? 실측·실 순위 아님 명시? 실 a/b(EM)=데이터 게이트?
- [v5-3 삼자/免責] `strategy/…삼자…md`·결과시안: 의료 사례(로드먼)=**차용 analogy(우리 검증 아님·인용)**로 한정? 免責 재프레임(양날→강점)이 과장 아닌가? 「정보부족 시 우위」=**가설·미측정** 명시? 免責이 결과시안 kr/jp에 실재?
- [v5-4 4키워드] `strategy/…4키워드…md`: ②팩트체크·③협업모델=**중복 폐기**가 정직(예스맨 아님)? ④AI수용과정=**신규 코드 0·효과 📐**? ①교차검증=데이터 게이트?
- [v5-5 검증 매트릭스 R1] `strategy/…검증매트릭스…md`·`roi_service_router.py`: **8원칙이 개발/데이터/ML 니즈 미측정**을 정직 인정? 라우터 caveat 실제 코드에 반영(성숙도≠니즈 특정)?
- [v5-6 측정+목표 라우팅] `roi_service_router.py`(route_recommend): 저성숙=AI-Starter(측정)·거버넌스 양호=**본업 심화**(AI駆動개발 자동 안 함)·개발/데이터=**--goal 명시 시만**「8원칙 미측정」 라벨? 세일즈 시트 jp/kr도 측정+목표 2단으로 일관(성숙도 3단 잔재 없나)?
- [v5-7 データ初期診断] `strategy/…데이터초기진단…md`: URL 실재? 흡수 차별=**렌즈**(데이터 적합성 vs AI 비용)? 퍼널 본사 검증=**모델 타당성이지 우리 수요 실측 아님**? 免責 미러링 출처?
- [v5-8 뚱냥이] `strategy/…뚱냥이…md`: 귀여운 마스코트=**B2B 신뢰 상충 미차용**으로 정직 한정? ambient 모니터=**신규 코드 0·구현 아님**? 서사 차용이 과장 아닌가?
- [v5-9 통화·정직 회귀] KR .md/.html raw 엔기호 0(JP 제외)? 전 신규 수치(74%·Δ+0.04·20万/50万/100万·5,600社以上) 출처·📐 라벨? 가드 41+ .md·13+ .html 위반 0?

출력: verdict PASS|REFUTED (v5-1~v5-9별)·근거(파일:라인)·핵심 리스크 Top3·실측해야 할 것.
[끝]

## 재검증 v6 (v5 PASS 이후 — 수익구조 심화·비의존·한일 브릿지)
> v5 이후 누적: 수익 사각 3종·창구 모델·비의존(CMKR 직판)·한일 브릿지(SDR/일본진출/AI)·촘촘한 수익(Members 리셀 척추·Claude Marketplace)·시장 tailwind(PDF)·대조 노트 다수. **응모서 통합 정리 전 필수 검증**(과장을 헤드라인에 굳히지 않도록).

[재검증v6]
v5 회차 이후 추가된 수익구조·비의존·한일 브릿지 산출물을 REFUTE-first로 검증하라(AGENTS.md·"다분히 맞다" PASS 금지·근거 file:line). 직접 실행.

직접 실행:
  python scripts/roi_gateway_value.py       # 의존 vs 비의존(직판+Members recurring)
  python scripts/roi_project_pnl.py         # 크레딧 3안·본사 미합의시 0
  python scripts/roi_cac_ltv.py             # CAC/LTV·무료 BEP
  python scripts/roi_reproduce_all.py       # 17스텝 전 통과?
  python scripts/roi_honesty_guard.py       # 가드 위반 0?

신규 주장 REFUTE 체크:
- [v6-1 확인 vs 신규 경계] Members(AWS 리셀·5%할인·원화 청구대행·볼륨 마진·3,000社)·Claude Enterprise(AWS Marketplace)·오프쇼어 SDR=**「확인/기존」**으로, B 일본진출 IT·AI 컨설팅·②구독=**「신규 오퍼링·미실증」**으로 정직 구분됐나? 신규를 기존인 척하지 않았나?(PDF 근거 대조)
- [v6-2 비의존 척추] `roi_gateway_value.py`·촘촘 문서: 「AI 도입=AWS/Claude spend=Members 리셀 마진(recurring·비의존)」이 정당? 의존(크레딧·HQ 게이트) vs 비의존(Members·CMKR 100%) 분리? Members가 크레딧 게이트를 실제로 회피하나?
- [v6-3 이해상충] 촘촘 문서 §5: **8원칙 비용절감 vs Members spend 마진 긴장**을 은폐 않고 명시? 상쇄 논리(신뢰→도입폭↑)가 과장 아닌가? 「최적화하면서 spend 마진」 투명 고지 명시?
- [v6-4 수익 사각 3종] ②구독=AI-Starter 위 판단층(중복 아님) 논리 정직? 크레딧=본사 미합의시 우리 0 명시? CAC/LTV 9x=가정 산물·전부 📐 라벨?
- [v6-5 창구 모델] `roi_gateway_value.py`: 본사 기대매출(창구) vs 우리 창출 분리(중복 방지)? 퍼널·전환·크레딧·ARPA=전부 📐?
- [v6-6 시장 tailwind] 응모 왜지금: 「2026 글로벌 AI 시장」($2.52T·78%·+80.8%)=**외부 리포트 인용**(우리 실측 아님) 명시? 수치 왜곡 없나?
- [v6-7 한일 브릿지] CMKR=AWS 중심(classmethod.kr 확인)·B 일본진출=한일 브릿지(경쟁 적음) 주장이 **논리(미실증)**로 한정? 일본인 스탭·일본진출 수요=게이트?
- [v6-8 대조 노트 예스맨 점검] Metaforge·CookieDeal·IRT·Macrogic·뚱냥이·BOC·SPARK 등 대조가 **연결 강도에 따라 차등**(약한 건 미차용·마스코트 거절)됐나? 무관한 걸 시너지로 부풀리지 않았나?
- [v6-9 통화·정직 회귀] KR .md/.html raw 엔기호 0(JP 제외)? 신규 수치(20万/50万/100万·5%·$2.52T·크레딧율·마진율)=출처/📐? 가드·재현 17 정상?

출력: verdict PASS|REFUTED (v6-1~v6-9별)·근거(파일:라인)·핵심 리스크 Top3·실측해야 할 것.
[끝]

## 끝나면
결과 전문을 Claude Code 세션에 붙여넣으면 — REFUTED 항목은 그 자리에서 정정, PASS는 PROJECT_CONTEXT §3에 로깅(감사 루프). **v6 정정 완료 후 → 응모서 통합 정리**(검증된 창출 스토리를 한 흐름으로).

— 2026-06-30 (오너 실행용 핸드오프)

---

# [재검증v7] 2026-07-04 — 실가동 전환·AIS2 스키마·환원 2축·심사 매핑 (오너 실행용)

컨텍스트: v6 이후 대량 변경 — 공개 배포(ai-scan-402.pages.dev v4)·첫 실응답 N=3·본사 기준 스키마 통일(AIS2)·벤치 리포트 2축·응모서 §2-6/§2-7·거버넌스 훅 2단·대외 텍스트 순화. REFUTE-first로 검증하라.

사전 재현(0원):
  python scripts/roi_reproduce_all.py          # 17스텝 전 통과?
  python scripts/roi_honesty_guard.py          # 위반 0?
  python scripts/roi_contract_check.py         # 계약 22건 통과?
  python scripts/roi_result_code.py --selftest # AIS2 복호·위조 검출·구 AIS1 거부?
  python scripts/roi_benchmark_summary.py --selftest # k-익명 공개/마스킹 분기?

신규 주장 REFUTE 체크:
- [v7-1 AIS2 스키마 정합] 데모(kr/jp) 인코더 AWSC·IDX = `roi_result_code.py` 복호 매핑 = GAS `SHEET_HEADERS.roi_diagnosis` = Lambda 화이트리스트 = 문서 계약(데이터엔진 부록 B·gas/infra README) — 5계층 전부 일치? 구 스키마(auth_band/time_band/AIS1) 잔재 0?(가시 텍스트·코드·문서 grep)
- [v7-2 N=3 무판정 준수] `cac2/2026-07-03_앙케이트_조기신호_N3.md`·응모서 §8: N=3을 %판정·GO로 승격한 문장 없나? 「코드 회수 3/3」은 루프 실증(아키텍처)이지 수요 판정이 아님이 명확? 독립성 유보(2·3행 유사) 명시?
- [v7-3 벤치 리포트 2축 정직] `deliverables/bench_report_IT_jp.html`·`_results/bench_sources.md`: ①축 수치가 원문 확인분만인가(総務省 49.7%/42.7%·Stanford 88%/70%/14-15%/26%/50%)? ⚠️보류 수치(스케일<10%·McKinsey·KR 2차요약)가 리포트에 미사용? ①/② 혼합 표기 0(색·라벨 분리)?
- [v7-4 심사 4포인트 매핑] 응모서 §2-7: 각 답의 근거 링크가 실재하고 주장이 근거를 초과하지 않나?(특히 顧客貢献 「환원 1호 발행」=발행 준비이지 발송 완료 아님 — 시제 확인) 「오너 전언 기준」 라벨 유지?
- [v7-5 순화 후 정직 캐비앗 잔존] 대외 텍스트 순화(SQL/MQL 배지 등) 후에도 「데모 샘플·자가진단·실측 아님」 캐비앗이 결과 화면·리포트에 잔존? 순화가 과장으로 변질된 곳 없나?(예: 「상담 연결 적합」이 확정적 약속처럼 읽히는지)
- [v7-6 훅 게이트 실작동] `.git/hooks/pre-commit` 음성 테스트: 고의 위반(예: deploy_pages desync 또는 KR 문서에 엔 한자 삽입) → 커밋 차단되는가? (테스트 후 원복)
- [v7-7 공개본=저장소 정합] `deploy_pages/*.html` = `demo/*.html` 바이트 동일(C1)? 공개 URL(ai-scan-402) 반영본과 저장소 v5 대기분의 차이가 배포 기록(README)에 정직 기재?
- [v7-8 소스 대장 규율] `_results/bench_sources.md`: 검증상태(✅/⚠️) 표기 일관·⚠️→리포트 미사용 규칙이 실제 집행됐나? KR 수치가 어디에도 사실로 인용 안 됐나?

출력: verdict PASS|REFUTED (v7-1~v7-8별)·근거(파일:라인)·핵심 리스크 Top3·실측해야 할 것.
[끝]

— 2026-07-04 (v7·오너 실행용 핸드오프. 결과 전문을 Claude Code에 붙여넣으면 REFUTED 즉시 정정·PASS는 증거스냅샷 §2 로깅)
