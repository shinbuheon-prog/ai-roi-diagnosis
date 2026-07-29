검증 대상 커밋: bbe8398d906ecd817e4c5352ccbb1d35dfca32e2

## 주장

PR #199 v2는 직전 FAIL 4건을 교정하고 원페이저 HTML/PDF를 동기화했으며, 제출물·부록·데모에서 폐기된 정찰가와 한정 없는 인용 수치를 제거했다.

## 반증

### 1. FinOps 98%

- KR은 `해당 문항 표본 N=693(조사 전체 응답자는 1,192명)`, JP는 `当該設問の標本 N=693(調査全体の回答者は1,192名)`으로 함께 정정됐다.
- FinOps Foundation 원문은 전체 조사 응답자 1,192명, “98%가 AI spend를 관리”한 AI 문항 N=693으로 표시한다. “응답자 비율이며 전체 기업 비율 아님”도 양 언어에 유지됐다.
- 판정: **PASS**.

### 2. 0.39 연구 범위

- KR/JP 모두 `최대/最大でも 0.39`, frontier coding agent, SWE-bench, 일반 업무로 일반화 불가를 명시했다.
- 연구의 실제 범위인 frontier model의 SWE-bench Verified agentic coding task와 자기 token-usage 예측을 일반 AI 업무로 확장하지 않는 장치가 생겼다.
- 판정: 사실 한정은 **PASS**. 다만 JP의 `フロンティアのコーディングエージェントをSWE-benchで測った条件`은 의미는 통하지만 `測った条件`의 결합이 번역투다. `SWE-bench上でフロンティアモデルのコーディングエージェントを評価した結果`가 자연스럽다.

### 3. 옛 정찰가 전수 grep

- 허용된 보존 대상 `demo/sales_sheet_aiscan_kr.html`과 `deliverables/2026-07-19_FB의뢰메일_3통_직종별_KRJP.md`를 제외하고 `150/250만원`, `150/250万ウォン`, `16万/26万円` 및 환산 변형을 `cac2`, `demo`, `deploy_pages`, `deliverables`에서 검색했다.
- **FAIL — 2건 잔존**:
  1. `demo/business_funnel_jp.html:125` — `定価の入口 150/250万ウォン`
  2. `cac2/2026-07-17_FB수집_마스킹_엔트리폼_준비킷.md:113` — `PoC定価の入口(150/250万ウォン=約16/26万円)`
- KR business funnel은 이번 커밋에서 가격 미확정으로 바뀌었으나 JP는 그대로여서 KR/JP 드리프트도 발생했다.
- 설문 선택지의 `150만원 이상`은 PoC 정찰가가 아니므로 잔재 집계에서 제외했다.

### 4. JP 신규 문안

- `進める順序と段階の構成について認識をすり合わせた`는 자연스럽고 `方向性を合意` 문제를 해소했다.
- 원페이저의 `価格は未確定`, `無料の適合性チェックののち`, `個別にお見積もり`, `ご希望があれば集中ケアへ`도 고객용 문장으로 자연스럽다.
- 새 결함은 위 0.39 카드의 `SWE-benchで測った条件` 1건이다. 직역투 게이트 기준으로 교정 권고가 필요하다.

### 5. PDF 페이지·HTML 동기

- 직접 open 결과:
  - `AI-Scan_BM_Brief_KR.pdf` 2페이지
  - `AI-Scan_BM_Brief_JP.pdf` 2페이지
  - `AI-Scan_Onepager_KR.pdf` 1페이지
  - `AI-Scan_Onepager_JP.pdf` 1페이지
- 저장소에는 “원페이저 PDF”가 KR/JP 2종뿐이며 둘은 각각 1페이지다. PDF 4종 전체는 의도대로 2/2/1/1이다.
- 두 원페이저 PDF에서 N=693·전체 1,192, 최대 0.39, SWE-bench, 옛 가격 0, 시장규모 2,900을 추출 확인했다. 따라서 최신 HTML과 동기이며 stale하지 않다.
- 판정: **PASS**.

### 6. 다른 인용 수치

- Flexera 29%는 원페이저에서 “글로벌 조사·응답 기반 추정”으로 한정돼 원문 조건과 맞는다.
- 응모서 KR/JP의 `$2.52T·78%`는 발행처·모집단·표본 미확인, §2-7-1 정량 미사용, 방향성 전용, 원문 확인 전 정량 근거 사용 금지라는 게이트가 붙어 있다.
- **FAIL — 데모 3종 및 deploy 미러의 `$2.52T` 카드**에는 “Gartner 2026 세계 AI 지출”만 있고 **전망치**라는 조건이 없다. Gartner 2026년 1월 원문은 `$2.52T`를 forecast로 발표했으며, 5월 최신 전망은 `$2.59T`로 갱신됐다. 따라서 현재 카드는 전망치 한정과 기준 시점이 모두 빠진 stale 수치다. 최소 `Gartner 2026년 1월 전망(이후 5월 $2.59T로 갱신)`으로 표시하거나 최신값으로 동기화해야 한다.
- 78%는 데모 카드에는 없고 응모서의 명시적 미확인 게이트 안에만 남아 있어 추가 무한정 사용은 찾지 못했다.

근거:

- FinOps Foundation: https://data.finops.org/
- Gartner 2026년 1월 전망: https://www.gartner.com/en/newsroom/press-releases/2026-1-15-gartner-says-worldwide-ai-spending-will-total-2-point-5-trillion-dollars-in-2026
- Gartner 2026년 5월 갱신: https://www.gartner.com/en/newsroom/press-releases/2026-05-19-gartner-forecasts-worldwide-ai-spending-to-grow-47-percent-in-2026

## 판정

**FAIL / corrections_required.** FinOps 분모, 0.39 사실 한정, `認識をすり合わせた`, PDF 동기는 통과했다. 그러나 ①보존 예외 밖의 옛 가격 2건, ②JP `SWE-benchで測った条件` 직역투, ③데모·deploy의 `$2.52T` 전망치·기준시점 누락이 남아 accepted로 닫을 수 없다.

## 변경

- `_results/codex_pr199_v2_results.md`를 추가했다.
- FAIL이므로 `codex_tasks/pending.json`을 `closed/accepted`로 갱신하지 않았다.
- 제출물·부록·데모·PDF는 변경하지 않았다.

검증:

- `python scripts/codex_ledger.py validate` → exit 0
- 보존 예외를 제외한 가격 패턴 전수 grep
- pypdf로 PDF 4종 직접 open·페이지 수·텍스트 추출
- FinOps·Gartner 공식 원문 대조
