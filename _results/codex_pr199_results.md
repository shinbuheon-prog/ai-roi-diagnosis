검증 대상 커밋: a5a00251eaef8e51505cd854a2b21a2b00e93f3c

## 주장

PR #199는 BM 브리프·원페이저의 데이터 4층, 7월 28일 미팅 상태, 시장규모와 인용 모집단을 정본에 맞게 갱신했고 PDF 4종도 최신 HTML에서 재생성했다.

## 반증

### 1. 정본과 신규 서술 대조

- 시장규모는 응모서 §2-7-1과 일치한다. KR/JP 브리프 및 원페이저의 대표값 2,900억원/2,900億ウォン, 범위 2,740~4,110억, `(7.4조+6.3조)×2.1%`, 대상 상한 14.6만 社, 우선 표적 1.4만 社, PoC 280 社(브리프)가 정본과 같다. 민간 추정치·전망치 조합, 세계 비율의 국내 적용, 실측 아님(📐) 라벨도 유지된다.
- 4층 요약은 데이터엔진 §2-2와 큰 틀에서 일치한다. L0 컨텍스트와 L1 8원칙은 수집 중, L2 현장 물량은 의도적 공백, L3는 재진단 델타만 구현되고 PoC 전후 실측은 0이라는 구조다. 금액이 지출 밴드와 미검증 누수율 매핑에 의존하며 L2·L3로 교정해야 한다는 핵심도 보존됐다. 브리프의 L0 설명은 업종·규모만 예시하고 `aws_status`·`spend_band`·`icp_fit`은 생략했지만 반대 주장을 하지는 않는다.
- 미팅 서술은 응모서의 “진행 순서·단계 구성 방향 합의, 여전히 미계약·MOU 전·수익 0, 상대 진술”과 실질적으로 일치한다. 금액·기간·계약조건도 기재하지 않았다.

### 2. 인용 모집단 전수

- **FAIL — FinOps 분모 오기.** 원페이저 KR/JP는 `98%` 카드에 `n=1,192`를 붙였다. 공식 State of FinOps 2026에서 1,192는 전체 설문 응답자 수이고, “98%가 AI spend를 관리”한 해당 문항은 **N=693**이다. “응답자 비율이며 전체 기업 비율 아님” 교정은 방향상 맞지만, 카드에 붙인 표본 수가 해당 통계의 분모처럼 읽혀 정확하지 않다. `N=693`으로 고치고 필요하면 “전체 조사 1,192명”을 별도 표기해야 한다.
- Flexera `29%`는 “글로벌 조사·응답 기반 추정”으로 하향돼 원문과 정합한다. 원문은 750명 이상 글로벌 cloud decision-maker/user 조사에서 AI workload 증가와 함께 wasted cloud spend가 29%로 5년 만에 증가했다고 설명한다.
- **FAIL — 0.39 모집단 생략.** 원페이저의 “AI 자기보고 비용 vs 실비용 상관 0.39”는 모든 AI·일반 업무에 대한 결과처럼 읽힌다. 원 연구 arXiv:2604.22750은 **8개 frontier model이 SWE-bench Verified의 agentic coding task에서 실행 전 token usage를 자기예측한 실험**이며 상관은 “최대 0.39”다. `frontier coding agent의 토큰 사용량 자기예측 상관 최대 0.39`처럼 범위와 상한을 밝혀야 한다.

근거:

- FinOps Foundation State of FinOps 2026: https://data.finops.org/
- Flexera 2026 원문: https://www.flexera.com/about-us/press-center/flexera-finds-cloud-value-is-rising-while-ai-waste-grows
- arXiv 2604.22750: https://arxiv.org/abs/2604.22750

### 3. 정찰가 잔재

- 최신 KR 원페이저는 `150/250만원`을 제거하고 “가격 미확정·맞춤 산정”으로 바뀌었다.
- **FAIL — KR/JP 드리프트.** JP 원페이저 HTML과 PDF에는 같은 옛 가격의 환산값인 `参考価格 約16万/26万円(📐)`이 남아 있다. KR의 가격 미확정 정책과 모순된다.
- 정확한 `150/250만원` 또는 `150/250万ウォン` 잔재는 현재/외부 가능 자산에도 남아 있다:
  - `deliverables/2026-07-19_FB의뢰메일_3통_직종별_KRJP.md` 4곳
  - `demo/sales_sheet_aiscan_kr.html` 2곳
  - `demo/business_funnel_kr.html`, `demo/business_funnel_jp.html` 각 1곳
  - `product/2026-07-16_거버넌스구독_MVP_스펙.md`
  - `cac2/2026-07-04_제출패키지_인덱스.md`
  - `cac2/2026-07-17_FB수집_마스킹_엔트리폼_준비킷.md`
  - `strategy/2026-07-16_패키지여정모델_집중케어_시너지플라이휠.md`
  - `strategy/2026-07-22_ICP타겟설계_고객화여정_웨비나3요소.md`
  - `strategy/2026-07-27_Schift_협업제안_접수_정합논점_미팅아젠다.md`는 과거 가격과 삭제 결정을 함께 기록한 이력 문서다.
- JP 환산 잔재는 위 원페이저 외 `cac2/appendix_H_bm_flow_jp.html`에도 있다. 설문 선택지의 “150만원 이상”은 PoC 정찰가가 아니므로 제외했다.

### 4. PDF 직접 검사

- `AI-Scan_BM_Brief_KR.pdf`: 2페이지
- `AI-Scan_BM_Brief_JP.pdf`: 2페이지
- `AI-Scan_Onepager_KR.pdf`: 1페이지
- `AI-Scan_Onepager_JP.pdf`: 1페이지
- pypdf로 네 파일을 직접 열어 페이지 수와 텍스트를 추출했다. BM PDF에는 4층 데이터, 2026-07-28 미팅, 2,900억 시장규모가 반영됐다. 원페이저 PDF에는 교정된 98% 응답자 라벨, Flexera 추정 라벨, 미팅·시장규모가 반영됐다. 따라서 PDF는 HTML 대비 stale하지 않다. 다만 JP HTML 자체의 `約16万/26万円` 오류가 PDF에도 그대로 동기화됐다.

### 5. JP 문안

- 시장규모와 4층 데이터 설명은 전반적으로 이해 가능하다.
- **FAIL — 결합 표현.** `進める順序と段階の構成について方向性を合意` 및 `…に方向性を合意`는 `方向性を合意する`의 결합이 부자연스럽다. `進める順序と段階構成の方向性について合意` 또는 `…の方向性を確認`이 자연스럽다.
- `いま貯まっているものと、空いているもの`는 구어적이지만 내부·파트너용 브리프에서는 허용 범위다.

## 판정

**FAIL / corrections_required.** 페이지 수, PDF 동기, 시장규모, 4층 데이터와 미계약 라벨은 통과했다. 그러나 ①FinOps 98%의 문항 표본 `N=693` 대신 전체 조사 `n=1,192` 표기, ②0.39 연구 모집단·“최대” 누락, ③JP 원페이저의 옛 환산 정찰가 잔존, ④JP `方向性を合意` 직역투가 남아 accepted로 닫을 수 없다.

## 변경

- `_results/codex_pr199_results.md`를 추가했다.
- FAIL이므로 `codex_tasks/pending.json`을 `closed/accepted`로 갱신하지 않았다.
- 브리프·원페이저·PDF 및 제품 코드는 변경하지 않았다.

검증:

- `python scripts/codex_ledger.py validate` → exit 0
- pypdf로 PDF 4종 직접 open·페이지 수·텍스트 추출
- 저장소 전체 가격 패턴 grep 및 JP 환산 가격 별도 grep
- 공식 FinOps·Flexera 원문과 arXiv 연구 범위 대조
