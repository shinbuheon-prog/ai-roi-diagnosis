# Codex REFUTE — 결과화면 디폴트 노출 재정의

검증일: 2026-07-26  
대상: `demo/`·`deploy_pages/`의 KR/JP/KR-sec 결과 화면 `.mbench`, `mbLens`, `todoHead`, `foldchip`  
방법: A(낙관) 주장과 B(REFUTE-first) 반례를 원본 HTML·JS, DOM 경계 인덱스, 태그 계수, SHA-256 및 구조 계약으로 독립 재도출

## 주장 1 — `.mbench`의 `div→details` 전환은 `mbLens` 렌더를 깨뜨리지 않는다

- **주장:** 시장 비교가 기본 접힘이어도 결과 계산 후 `mbLens.innerHTML` 렌더는 동작한다.
- **A 최강근거:** `<details>`의 닫힘 상태는 자식의 시각 표시만 접고 DOM 노드를 제거하지 않는다. 여섯 파일 모두 접힌 `.mbench` 안에 `id="mbLens"`가 정확히 1개 존재한다.
- **B 결정적 반례:** `mbLens`가 DOM 밖으로 삭제됐거나 ID가 바뀌었거나 렌더 전에 접근하는 경로라면 실패한다. 원본에서는 세 조건 모두 재현되지 않았다. KR/KR-sec는 결과 렌더 함수 안에서 직접 대입하고 JP는 존재 가드 후 대입한다.
- **원문 증거:** KR `demo/ai_roi_diagnosis_kr.html:606-610,1314-1324`, JP `demo/ai_roi_diagnosis_jp.html:548-552,959-977`. 여섯 파일 모두 `mbLensAssign=1`, mbench 내부 `mbLens=1`.
- **판정+남은 불확실성:** **PASS.** 정적 코드 경로와 DOM 생존성은 확인했다. 실제 퀴즈 완주 후 브라우저에서 펼쳐 렌더된 문자열을 보는 E2E는 이번 검증에서 실행하지 않았다.
- **최소 수정:** 없음.

## 주장 2 — ④ 지금 할 일 Top3는 `.mbench` 밖에 있어 항상 노출된다

- **주장:** `id="todoHead"`와 `.improve`는 시장 비교 details에 갇히지 않았다.
- **A 최강근거:** 원본 순서는 `<details class="mbench">…</details>` 다음 형제 `<div class="improve">`이며 `todoHead`가 그 안에 있다.
- **B 결정적 반례:** 닫는 `</details>`가 누락되거나 `todoHead` 인덱스가 mbench 범위 안이면 항상 노출 요건이 깨진다. 여섯 파일의 실제 mbench 시작·종료 범위와 `todoHead` 위치를 비교한 결과 모두 `todoOutside=True`였다.
- **원문 증거:** KR `demo/ai_roi_diagnosis_kr.html:606-617`, JP `demo/ai_roi_diagnosis_jp.html:548-559`; KR/KR-sec `details=11/11`, JP `9/9`.
- **판정+남은 불확실성:** **PASS.** HTML 구조상 항상 노출이다. 작은 화면에서 스크롤 없이 보이는 above-the-fold 여부는 “details 밖”과 별개이며 픽셀 검증이 필요하다.
- **최소 수정:** 없음.

## 주장 3 — 공개 리서치 출처 접힘은 출처 은폐로 볼 결정적 근거가 없다

- **주장:** 기본 접힘은 배경 정보의 점진적 공개이며 출처 존재 자체를 숨기지 않는다.
- **A 최강근거:** 접힌 상태에서도 summary가 KR `공개 리서치 배경(출처 명기)`, JP `公開リサーチの背景(出典明記)`를 명시한다. 펼치면 출처명·수치와 `AI-Scan 실측 아님` 고지가 함께 나온다.
- **B 결정적 반례:** summary가 단순 `시장 비교 보기`처럼 출처 존재를 감추거나, 출처·비실측 고지가 DOM에서 제거됐다면 정직성 게이트를 위반한다. 여섯 파일 모두 `sourceLabel=True`, 내부 출처·해석 주석이 유지돼 반례가 성립하지 않았다.
- **원문 증거:** KR `demo/ai_roi_diagnosis_kr.html:607-610`, JP `demo/ai_roi_diagnosis_jp.html:549-552`.
- **판정+남은 불확실성:** **PASS.** “출처가 접혀 있다”는 UX 선택은 명시돼 있다. 다만 사용자가 접힘을 실제로 인지하는지는 픽셀·사용성 테스트 범위다.
- **최소 수정:** 없음.

## 주장 4 — KR/JP/KR-sec 구조가 의도한 variant 차이 안에서 대칭이다

- **주장:** 세 언어·보안 변형의 mbench 기본 접힘, Top3 외부 배치, 태그 균형과 칩 수가 맞는다.
- **A 최강근거:** KR/KR-sec는 details `11/11`, foldchip `5`; JP는 `9/9`, foldchip `4`다. JP의 기존 블록 수 차이를 제외하면 신규 mbench가 각 파일에 1개씩 동일하게 추가됐다.
- **B 결정적 반례:** 한 변형에 `open`이 남거나, 닫힘 태그/summary가 빠지거나, todo가 내부로 들어가면 비대칭이다. 여섯 파일 모두 `collapsed=True`, `mbench=True`, `mbLens=1`, `todoOutside=True`였다.
- **원문 증거:** DOM 계수 결과 KR `11/11·5`, JP `9/9·4`, KR-sec `11/11·5`; deploy_pages도 각각 같은 값.
- **판정+남은 불확실성:** **PASS.** 숫자 차이는 JP의 기존 구성 차이이며 신규 기능 누락이 아니다.
- **최소 수정:** 없음.

## 주장 5 — foldchip 토글·키보드 의미론은 유지된다

- **주장:** 시장 비교 summary는 기존 `＋/－`, focus-visible 및 네이티브 details 동작을 재사용한다.
- **A 최강근거:** 여섯 파일 모두 `.foldchip::before{content:"＋ "}`, `details[open]>.foldchip::before{content:"－ "}`, `.foldchip:focus-visible`가 존재하며 mbench의 직접 자식이 `<summary class="foldchip">`다.
- **B 결정적 반례:** summary를 div/button으로 대체했거나 CSS 상태 선택자·포커스 표시가 누락됐다면 키보드와 상태 표현이 퇴행한다. 해당 반례는 어느 변형에서도 발견되지 않았다.
- **원문 증거:** KR/KR-sec CSS `:404`, JP CSS `:377`; 여섯 파일 모두 `plus=True`, `minus=True`, `focus=True`.
- **판정+남은 불확실성:** **PASS(정적·semantic).** Enter/Space, Safari 마커, 실제 스크린리더 발화는 실기 검증하지 않았다.
- **최소 수정:** 없음.

## 주장 6 — demo와 deploy_pages는 바이트 단위로 동일하다

- **주장:** 배포 복제본에 변경이 빠지지 않았다.
- **A 최강근거:** 언어별 demo/deploy_pages SHA-256이 각각 일치한다.
- **B 결정적 반례:** 한 줄이라도 누락되면 해시가 달라진다. KR·JP·KR-sec 세 쌍 모두 동일했다.
- **원문 증거:** KR `AAFAE9E8…FA51F`, JP `8ABC1526…73C26`, KR-sec `88668C1E…126F`; `scripts/roi_contract_check.py` 22건 통과·위반 0.
- **판정+남은 불확실성:** **PASS.** 저장소 복제본 동일성은 확인했지만 현재 운영 URL의 배포 버전까지 조회하지는 않았다.
- **최소 수정:** 없음.

## 변경점 표

| 항목 | 변경 전 | 검증 대상 상태 | 판정 |
|---|---|---|---|
| ③ 시장 비교 | 항상 노출 `div.mbench` | 기본 접힘 `details.mbench` | PASS |
| 동적 시장 문구 | `mbLens.innerHTML` | 접힌 DOM 노드에 동일 렌더 | PASS |
| ④ Top3 | 시장 비교 다음 블록 | details 밖 다음 형제 | PASS |
| 출처 고지 | 본문 노출 | summary에 출처 명기, 본문에 원문·비실측 고지 | PASS |
| 태그·칩 | variant별 기존 수 | KR 11/11·5, JP 9/9·4, KR-sec 11/11·5 | PASS |
| 접근성 | 네이티브 details/foldchip | `＋→－`, focus-visible, summary 유지 | PASS |
| 배포 동기 | demo/deploy_pages 복제 | 세 쌍 SHA-256 동일 | PASS |

## 최종 검증 스키마

VERDICT: PASS  
대상: 결과 화면 디폴트 노출 재정의 — mbench 접힘, mbLens 렌더, todoHead 외부 노출, 출처 고지, foldchip, KR/JP/KR-sec 및 deploy_pages  
독립 재도출: 여섯 HTML에서 mbench 범위·todoHead 인덱스·태그/칩 수·JS 대입·CSS 상태·SHA-256을 직접 측정했다.  
원본 주장: ③ 시장 비교만 기본 접힘으로 바뀌고 ④ Top3 및 동적 렌더·정직성·접근성·배포 대칭은 유지된다.  
근거: `mbLensAssign=1`, `todoOutside=True`, `sourceLabel=True`; details KR/JP/KR-sec `11/9/11` 균형, foldchip `5/4/5`; demo/deploy_pages 해시 동일; 구조 계약 22/22.  
조치: 살아남는 결함이 없어 HTML/JS/CSS 수정 없음. 실제 픽셀·퀴즈 완주 E2E·키보드·스크린리더·운영 배포 확인은 후속 검증으로 남긴다.
