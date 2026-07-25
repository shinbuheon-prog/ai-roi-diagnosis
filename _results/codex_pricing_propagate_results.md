# Codex REFUTE — 가격 정책 정합 전파 + 칩 토글

검증일: 2026-07-25
대상: 맞춤견적 가격정책의 살아있는 strategy/product/cac2/demo/deliverables 전파와 AI-Scan `foldchip`
방법: A(낙관)·B(REFUTE-first) 독립 검사, 가격 잔재 전수 grep, BEP 의존성 대조, CSS/DOM 계수, SHA-256 및 구조 계약

## 주장 1 — 맞춤견적 정책이 전 자산에 전파되어 정찰가 잔재가 0이다

- **주장:** 총 600/900만원과 후속 케어 정찰제 표현이 모두 제거됐다.
- **A 최강근거:** 정본 가격행은 `PoC 정찰제 2티어 + 집중케어 별도협의`로 바뀌었고, 정확한 `+450/+650·총600/900` 금액은 재검출되지 않았다(`strategy/2026-07-16_패키지여정모델_집중케어_시너지플라이휠.md:24`; `product/2026-07-16_거버넌스구독_MVP_스펙.md:32`).
- **B 결정적 반례:** 최초 검증본에는 strategy `기간제·정액/정찰제 패키지화`, product `정찰제 2티어/90일 정액`, 응모서 KR·JP `정찰제 티어`, 부록·funnel `90일 정액`, 인덱스 `케어 정찰가`가 남아 있었다. 따라서 “전수 0” 원 주장은 REFUTED였다.
- **원문 증거:** 최초 hit는 strategy `:20`, product `:32,67`, cac2 본문 `:299`, submission KR/JP `:290`, `cac2/appendix_G_governance_seed_kr.html:68`, `demo/business_funnel_{kr,jp}.html:126-130`에서 재현됐다.
- **판정+남은 불확실성:** **REFUTED(원본) → 최소 전파 후 PASS.** archive·라운드 스냅샷·과거 Codex 결과/태스크의 이력 문구는 현재 정책 잔재로 세지 않았다.
- **최소 수정:** PoC 정찰 진입가는 보존하고 후속 케어만 `효과검증 후 희망 시 범위·기간 맞춤견적`으로 strategy/product/cac2 KR·JP/부록/funnel/sales/deliverables에 전파했다.

## 주장 2 — 총액 제거가 BEP·플라이휠 논거를 붕괴시키지 않는다

- **주장:** 해당 정본의 BEP·플라이휠은 총 600/900만원 산술에 의존하지 않는다.
- **A 최강근거:** 정본 §3은 진단→PoC→케어→구독→데이터의 구조적 순환이며, 전환율·재처방률·LTV를 미실측으로 표시한다(`strategy/2026-07-16_패키지여정모델_집중케어_시너지플라이휠.md:27-38`). 600/900만원을 대입한 BEP 수식은 없다.
- **B 결정적 반례:** 구조 붕괴 반례는 없음. 다만 맞춤견적 금액이 정해지기 전에는 케어 매출·공헌이익을 넣은 정량 BEP를 계산할 수 없다.
- **원문 증거:** funnel의 BEP는 “신규사업 단독 수익이 개발·운영비를 넘는가”라는 규칙이고, 단가는 실측 대상이다(`demo/business_funnel_kr.html:134`; JP `:130`). 기존 총액을 계산식에 넣지 않는다.
- **판정+남은 불확실성:** **PASS.** 플라이휠의 방향 논거는 유지된다. 정량 BEP는 PoC와 맞춤견적 실측 전까지 **미산정**이며 성립했다고 쓸 수 없다.
- **최소 수정:** funnel BEP 입력을 `PoC 효과검증 + 맞춤견적 집중케어`로 동기화하고 “단가는 PoC·맞춤견적 실측 대상”이라고 명시했다.

## 주장 3 — PoC 정찰 진입가 150/250만원은 유지된다

- **주장:** 오너 결정은 후속 케어 유연화이며 PoC 가격 제거가 아니다.
- **A 최강근거:** strategy/product와 KR demo는 150/250만원, JP demo는 ¥16万/¥26万을 유지한다. funnel·sales·부록도 이를 `PoC 정찰 진입가`로 명명한다.
- **B 결정적 반례:** 없음. 기존 `집중케어 PoC 정찰가`라는 묶음 명칭은 케어까지 고정가처럼 오독될 수 있었으나 가격 숫자 자체는 PoC 앵커였다.
- **원문 증거:** strategy `:24`, product `:32`, KR demo `demo/ai_roi_diagnosis_kr.html:802-803`, JP `demo/ai_roi_diagnosis_jp.html:696-697`.
- **판정+남은 불확실성:** **PASS.** PoC 가격도 N=0·📐이며 비관계사 유상 1건 전에는 확정 판매가가 아니다.
- **최소 수정:** `케어 정찰가/집중케어 PoC 정찰제`를 `PoC 정찰 진입가`로 명료화하고, 후속 케어 맞춤견적을 인접 표기했다.

## 주장 4 — foldchip의 `＋→－` 토글과 focus-visible이 네이티브 접근성을 유지한다

- **주장:** 리터럴 기호를 CSS pseudo-element로 옮기고 열린 상태와 포커스를 표시해 이전 결함을 해소했다.
- **A 최강근거:** `.foldchip::before`는 `＋`, `details[open]>.foldchip::before`는 `－`, `.foldchip:focus-visible`은 2px outline을 제공한다. summary는 계속 네이티브 `<summary>`이므로 Enter/Space 토글과 accessibility tree의 expanded state를 유지한다.
- **B 결정적 반례:** 결정적 반례 없음. pseudo-element의 기호 발화는 스크린리더마다 다를 수 있으나, 상태 의미는 네이티브 details가 별도로 제공한다.
- **원문 증거:** KR/KR-sec CSS `demo/ai_roi_diagnosis_kr.html:404`, JP `demo/ai_roi_diagnosis_jp.html:377`; foldchip은 KR/KR-sec 4개, JP 3개다.
- **판정+남은 불확실성:** **PASS(정적·semantic).** 실제 Chrome/Firefox/Safari, 키보드 focus ring, 스크린리더 및 모바일 픽셀은 독립 실행하지 않았다.
- **최소 수정:** 추가 수정 없음.

## 주장 5 — KR/JP/KR-sec와 demo/deploy가 대칭이다

- **주장:** 가격·여정·칩 변경이 세 변형과 배포 복제본에 일치한다.
- **A 최강근거:** AI-Scan demo/deploy 세 쌍은 SHA-256이 각각 동일하고 구조 계약 C1도 통과한다. KR 4칩/JP 3칩은 JP의 미리보기 블록 부재라는 기존 variant 차이다.
- **B 결정적 반례:** 없음. 여섯 AI-Scan 파일에서 PoC 가격, 맞춤견적 문구, foldchip selector가 대응한다.
- **원문 증거:** `python scripts/roi_contract_check.py` 22건 통과. 언어별 demo/deploy SHA-256 일치.
- **판정+남은 불확실성:** **PASS.** business funnel·sales sheet는 현재 `demo/`에만 존재해 deploy pair 대상이 아니다.
- **최소 수정:** 없음.

## 변경점 표

| 항목 | 최초 상태 | 최소 수정 후 | 판정 |
|---|---|---|---|
| 후속 케어 가격 | 정찰제·정액 잔재 혼재 | 효과검증 후 범위·기간 맞춤견적 | PASS |
| PoC 가격 | 150/250만원·¥16万/¥26万 | 정찰 진입가로 유지 | PASS |
| strategy 형태 | 기간제·정액·정찰제 패키지 | 범위·기간 맞춤 스프린트 | PASS |
| 응모서 KR/JP | PoC→집중케어·정찰제 티어 | PoC 정찰 진입가→효과검증→케어 맞춤견적 | PASS |
| 부록·funnel·sales | 90일 정액/케어 정찰가 | PoC와 후속 맞춤견적 분리 | PASS |
| BEP | 구조 규칙·단가 미실측 | 구조 유지·맞춤견적 실측 전 미산정 | PASS |
| 칩 상태 | 리터럴 `＋` 고정 | CSS `＋→－` + focus-visible | PASS |

## 최종 검증 스키마

VERDICT: REFUTED → 수정 후 PASS
대상: 맞춤견적 가격정책 전파, BEP 논거, PoC 정찰 진입가, foldchip, 언어·배포 대칭
독립 재도출: 정확 금액 잔재는 없었지만 정찰제/정액 의미 잔재를 다수 발견했다. 최소 전파 후 충돌 패턴 0건을 재확인했다.
원본 주장: 정본 두 파일 수정만으로 전 자산 정책이 통일됐고 BEP·칩·대칭도 정상이다.
근거: 살아있는 md/html 전수 grep, 정본·BEP 라인 대조, CSS selector/summary 계수, SHA-256 세 쌍, 구조 계약 22건.
조치: PoC 150/250만원은 유지하고 후속 케어만 맞춤견적으로 살아있는 관련 자산 전수에 전파했다. 실제 픽셀·브라우저·보조기기 검증은 후속 시각 회귀로 남긴다.
