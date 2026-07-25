# Codex REFUTE — 결과화면 재배치 + G축 용어

검증일: 2026-07-25
대상: `demo/`·`deploy_pages/`의 KR·JP·KR-sec AI-Scan 결과 화면
방법: A(낙관)·B(REFUTE-first) 독립 검사, DOM 순서·ID·태그 계수, JS 최소 DOM 실행, SHA-256 및 구조 계약 검사

## 주장 1 — deepOpt 이동 후에도 추가 5문항 경로가 동작한다

- **주장:** `deepOpt`를 레이더 뒤로 옮겨도 `deepStart → deepQs → deepRes` 렌더는 ID 참조이므로 영향이 없다.
- **A 최강근거:** KR은 `deepStart` 클릭에서 `deepQs`를 표시하고 문항과 `deepDone`을 생성한 뒤, 완료 클릭에서 `deepRes`를 표시한다(`demo/ai_roi_diagnosis_kr.html:1568-1582`). JP와 KR-sec도 같은 경로다.
- **B 결정적 반례:** 없음. 부모·형제 위치, `querySelector` 순서 또는 DOM 인덱스에 의존하는 코드는 발견되지 않았다. 관련 ID는 각 파일에 정확히 1개다.
- **원문 증거:** DOM은 KR `:595-600`, JP `:537-542`; 이벤트 경로는 KR `:1568-1585`, JP `:1243-1260`, KR-sec `:1569-1586`이다. Node 최소 DOM 하네스에서 세 파일 모두 시작 클릭→5문항 생성→결과 표시를 실행해 PASS했다.
- **판정+남은 불확실성:** **PASS.** 실제 브라우저의 픽셀 배치와 모바일 viewport는 독립 실행하지 않았으므로 시각적 회귀는 남는다. 사용자 제공 “콘솔 0”은 참고하되 Codex 독립 증거로 승격하지 않았다.
- **최소 수정:** 없음.

## 주장 2 — 표시층 「모델 교체(G)」는 canonical 「G 재가격화」와 정합한다

- **주장:** 쉬운말 표시는 canonical을 대체하지 않고 사용자에게 재가격화의 현재 구현을 설명한다.
- **A 최강근거:** 정본은 `CLAUDE.md:21`과 응모서에서 계속 `G 재가격화`다. 데모 범례는 KR `G 재가격화=모델 교체`(`demo/ai_roi_diagnosis_kr.html:429`), JP `G 再価格化=モデル乗り換え`(`demo/ai_roi_diagnosis_jp.html:402`)로 매핑을 노출한다. 내부 `AXES` 이름도 KR `재가격화`(`:746`), JP `再価格化`(`:649`)를 유지한다.
- **B 결정적 반례:** 없음. 현재 G 콘텐츠는 새 모델·단가로 전환하지 못해 차액이 반복되는 문제에 한정돼 있어 표시어가 내용을 왜곡하지 않는다. `pt-money`도 이 경제적 의미를 계속 노출한다.
- **원문 증거:** 결과 배너는 KR `:592`, JP `:534`; KR 동적 `ptWhy`도 `모델 교체(G)`를 사용한다(`:1182`). 정본 응모서는 `G | 재가격화`를 유지한다(`cac2/submission/2026-06-30_응모서초안_AI운영ROI진단_B부문_제출본.md:196`).
- **판정+남은 불확실성:** **PASS.** 향후 G가 모델·플랜 전환을 넘어 계약 재협상이나 라우팅 단가 전반까지 확장되면 「모델 교체」가 지나치게 좁아질 수 있으므로 그때 표시어를 재검토해야 한다.
- **최소 수정:** 없음. canonical 문서의 `재가격화`는 변경하지 않는다.

## 주장 3 — 결과 순서와 추가 5문항 가시성이 KR/JP/KR-sec에서 대칭이다

- **주장:** 세 버전 모두 ②레이더 뒤, ③시장 앞에 `deepOpt`가 있으며 선택 문항 진입이 보인다.
- **A 최강근거:** 문자열 오프셋 재계산에서 세 파일 모두 `radar < deepOpt < market=True`; `deepOpt`, `deepStart`, `deepQs`, `deepRes`는 각각 1개다.
- **B 결정적 반례:** 없음. `deepOpt` 자체에는 `display:none`이나 닫힌 `details`가 없고, 초기 숨김은 클릭 전의 `deepQs`와 `deepRes`뿐이다. 따라서 결과 리포트가 열린 뒤 시작 버튼은 표시된다.
- **원문 증거:** KR `demo/ai_roi_diagnosis_kr.html:587-607`, JP `demo/ai_roi_diagnosis_jp.html:529-549`, KR-sec 대응 `:587-607`.
- **판정+남은 불확실성:** **PASS.** “화면에 존재”는 확인했지만 모바일에서 첫 viewport 안에 들어오는지는 확인하지 않았다.
- **최소 수정:** 없음.

## 주장 4 — pt-fold는 상세만 접고 돈 요점·트랙·CTA는 보존한다

- **주장:** `pt-why`와 `pt-ba`만 기본 접고 핵심 BM 및 CTA는 계속 노출한다.
- **A 최강근거:** 세 파일 모두 `<details class="pt-fold">` 안에는 3단 메커니즘과 전후 비교만 있다. 닫는 `</details>` 뒤에 `pt-money`, `pt-track`, `pt-warm`, `ptWhy`(KR 계열), `ptCta`가 이어진다.
- **B 결정적 반례:** 없음. `pt-fold`에는 `open` 속성이 없고, JS는 접힌 클래스가 아니라 별도 `id="ptWhy"`만 참조한다. 태그 수는 KR/KR-sec `details 10=닫기 10`, JP `8=8`이다.
- **원문 증거:** KR `demo/ai_roi_diagnosis_kr.html:592`, JP `demo/ai_roi_diagnosis_jp.html:534`, KR-sec 대응 `:592`.
- **판정+남은 불확실성:** **PASS.** KR의 동적 `ptWhy`와 JP의 미구현은 기존 기능 차이이며 이번 접기 계약을 깨지 않는다. 언어별 완전한 기능 동등성을 요구한다면 별도 범위로 검토한다.
- **최소 수정:** 없음.

## 주장 5 — demo/deploy 및 변경영역 전파가 일치한다

- **주장:** KR·JP·KR-sec 각 demo/deploy 쌍은 동일하고 변경 누락이 없다.
- **A 최강근거:** SHA-256은 각 쌍에서 동일했고 구조 계약 C1도 통과했다. 변경영역의 ID·순서·표시어·`pt-fold` 구조도 세 버전에 존재한다.
- **B 결정적 반례:** 없음. KR과 KR-sec 전체 파일 해시가 서로 다른 것은 기존 variant 차이이며, 각각의 deploy 복제본과는 동일하다.
- **원문 증거:** `python scripts/roi_contract_check.py` 결과 22건 통과·위반 0. SHA-256 쌍 비교도 KR·JP·KR-sec 모두 일치했다.
- **판정+남은 불확실성:** **PASS.** 구조 계약의 고정 pair 목록에는 KR-sec가 없으므로 KR-sec는 별도 SHA-256으로 보완 확인했다.
- **최소 수정:** 없음.

## 변경점 표

| 항목 | 변경 전 | 검증 대상 | Codex 판정/조치 |
|---|---|---|---|
| G 표시층 | `G(재가격화) 축` / `G(再価格化)軸` | `모델 교체(G) 축` / `モデル乗り換え(G)軸` | PASS·유지 |
| G canonical | `G 재가격화` | 불변 | PASS·변경 금지 |
| 추가 5문항 위치 | 결과 앞쪽 | ②레이더 뒤·③시장 앞 | PASS·유지 |
| JS 참조 | `deepStart/deepQs/deepRes` ID | ID 불변 | 실행 하네스 PASS |
| 파트너 상세 | 메커니즘·전후 비교 상시 노출 | `pt-fold` 기본 접힘 | PASS·유지 |
| 돈 요점·트랙·CTA | 상시 노출 | `pt-fold` 밖 유지 | PASS |
| demo/deploy | 동기화 필요 | 언어·variant별 바이트 동일 | PASS |

## 최종 검증 스키마

VERDICT: PASS
대상: 결과화면 `deepOpt` 재배치, G축 쉬운말 표시, `pt-fold`, KR/JP/KR-sec 및 demo/deploy 전파
독립 재도출: DOM 순서·ID 유일성·태그 균형·정본 매핑을 재계산했고, 최소 DOM 환경에서 세 버전의 추가 5문항 클릭→렌더 경로를 실행했다.
원본 주장: 이동은 ID 기반 JS에 무관하며, 모델 교체는 재가격화의 표시층이고, 파트너 상세만 접혀 핵심 CTA는 남는다.
근거: 여섯 HTML의 파일 라인, Node 실행 PASS 3건, SHA-256 쌍 일치, 구조 계약 22건 PASS.
조치: 살아남는 기능 결함이 없어 코드 수정 없음. 모바일 픽셀·above-the-fold 렌더는 별도 시각 회귀 대상으로 남긴다.
