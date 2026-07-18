# Codex 독립 반증 — 근거성 A/B/C 실험 설계 + 실행 구조 2층

- 검증일: 2026-07-19
- 자세: REFUTE-first
- 대상: `scripts/roi_local_eval.py`, `scripts/roi_multiagent_diagnose.py`, `strategy/2026-07-18_로컬소형모델_구현검토_Tier1로컬provider_도그푸딩.md`, KR/JP 제출본
- 실행: `python scripts/roi_local_eval.py --selftest`, `python scripts/roi_local_eval.py --dry-run --mode C --model qwen2.5:3b`, `python -m py_compile ...`, `python -S ... --dry-run`, Ollama 고정-seed 동일 요청 2회

## 선행 실행성 결함

VERDICT: REFUTED  
대상: `scripts/roi_local_eval.py:177-199` 현재 로컬 A/B/C 실행 경로  
독립 재도출: `per_axis`가 참이면 178행에서 `_r`을 읽지만 최초 할당은 199행이다. 따라서 현재 코드는 첫 로컬 케이스 집계에서 `UnboundLocalError`가 난다. 기존 B/C JSON은 이 회귀 전 실행 산출물이다.  
원본 주장: `--selftest` PASS 및 §11의 “다음 실행부터 per_case 저장·검정 가능”.  
근거: `--selftest`와 `--dry-run`은 각각 `per_axis=None` 또는 조기 반환이라 결함 분기를 실행하지 않고 PASS했다. `py_compile`도 실행 순서 오류는 검출하지 않는다.  
조치: 199행의 `_r = eval_rationales(...)`를 177행의 집계 블록보다 앞으로 옮기고, nonempty `per_axis`를 주입해 `main`의 로컬 집계·JSON 저장까지 도는 회귀 테스트를 추가한다.

추가 실행 결함: C dry-run도 `10×8=80콜`이라고 출력한다(`roi_local_eval.py:145-147`). 실제 기본 C는 `10×8×3=240콜`이다. dry-run에서 mode별 호출 수를 실제 경로와 같은 공식으로 계산해야 한다.

## 8항 판정

| # | 판정 | 독립 판정과 코드/문서 근거 | REFUTE 수정 제안 1줄 |
|---:|:---:|---|---|
| 1 | **REFUTE** | §11-a:138-143의 사전 등록은 ⑤의 자기충족과 ⑦ 복붙 위험을 인정하지만 충분하지 않다. ⑥은 `score≤2`와 짧은 긍정어 사전만 본다(`roi_local_eval.py:108,124-128`). 인용 강제로 rationale이 짧아지거나 긍정어를 피하면 설명이 나빠져도 PASS한다. ① grade와 ② MAE도 primed prompt가 **점수 자체**를 바꾸므로 지시 비오염 지표가 아니다(`:75-76,93-96`). ⑦은 단순 exact-string unique 개수라 무의미한 값 나열·표면 패러프레이즈를 보상한다(`:116-130`). 즉 “미지시 지표”이지 “오염되지 않은 지표”는 아니다. | ⑥을 양방향 score–rationale entailment 블라인드 판정으로, ⑦을 의미 중복률로 교체하고 ①·②는 프롬프트 효과 지표라고 명시한다. |
| 2 | **REFUTE** | `_is_grounded`와 ⑤ 모두 enum 문자열 하나의 substring 포함만 검사한다(`roi_local_eval.py:61-64,121-123`). B는 “값을 그대로 인용”하도록 지시하고(`roi_multiagent_diagnose.py:93-102`), C는 같은 판정기를 채택 필터로 재사용한다(`roi_local_eval.py:78-87`). 따라서 의미 없는 값 나열이 지표 상승과 C 채택을 동시에 얻는 구조적 게이밍 경로다. | 최소 보강: `인용된 항목명+값`과 그 값에 대한 판단/인과 접속 표현이 같은 rationale에 함께 있을 때만 grounded로 센다. |
| 3 | **REFUTE** | §11-a:143은 직접 비교 불가를 적었지만 코드 출력/JSON에는 비교 금지, 별도 패널, 경고 필드가 강제되지 않는다(`roi_local_eval.py:159-164,247-261`). 실제 §11-c:153-160도 A/B/C를 한 표에 둔다. seed `1000+i`는 Ollama 요청 options에 전달된다(`roi_local_eval.py:80-82`, `roi_multiagent_diagnose.py:230-237`). 현 Ollama 0.32.1에서 동일 seed·동일 요청 2회 결과는 같았지만, 결과에는 Ollama 버전·모델 digest·seed·후보가 없어 환경 간 재현성은 입증되지 않는다. | C를 별도 “stochastic selection 실험” 패널로 출력하고 model digest/Ollama version/seed/전체 후보를 JSON에 저장한다. |
| 4 | **REFUTE** | C는 첫 grounded 샘플에서 즉시 break하고, 전부 실패하면 첫 파싱본을 유지한다(`roi_local_eval.py:78-88`). 선택 시 score, grade, rule MAE는 보지 않는다. 저장 예정 `per_case`도 최종 선택 결과만 담고 후보·탈락 이유·선택 순번을 담지 않는다(`:200-206,247-260`). 기존 B/C JSON에는 `per_case`조차 없다. 따라서 근거성 상승과 grade/MAE 희생을 연결해 감사할 수 없다. | 모든 후보의 seed·grounded·score·rule delta·선택 사유를 저장하고, grounded 통과 후보 중 사전 등록한 다목적 기준으로 선택한다. |
| 5 | **REFUTE** | 합성 고정 10케이스, primed 지시, 동일 substring 필터 selection이 결합되어 “고정 기준 위에서 지시한 표현을 자기 필터로 고르는” 3중 순환이 성립한다. 코드의 정직성 문구(`roi_local_eval.py:10-14,242,261`)는 주장 범위를 제한하지만 순환 자체를 깨지는 않는다. | 최소 주장: **“이 실험은 합성 10케이스 안에서 로컬 모델의 프롬프트 순응·룰/형식 안정성을 탐색하는 내부 회귀시험이며, 근거성·설명 품질·실고객 정확도의 개선 증거가 아니다.”** |
| 6 | **PASS** | 두 스크립트는 repo-relative 파일과 표준 라이브러리 모듈을 사용하고, `anthropic`은 ImportError 허용 옵션 의존이다(`roi_multiagent_diagnose.py:35-54`; `roi_token_cost.py:24-49`). `python -S`로 site-packages를 차단해도 local dry-run과 rules 실행이 통과했다. `.claude`, Claude Code 전용 실행경로·환경변수 의존은 grep 0건이다. 단 실제 local 추론은 Python 패키지 무의존일 뿐 Ollama 서비스/모델 의존이며, api는 `ANTHROPIC_API_KEY`+anthropic 의존이다. | 해당 없음. 문구를 “코어 CLI는 Claude Code 비의존; local 실추론은 Ollama 런타임 의존”으로 유지한다. |
| 7 | **PASS** | 반례는 성립한다: Claude가 Codex를 호출하더라도 Codex 원문·해시·stderr/stdout·산출물 경로를 변형 없이 오너에게 직접 노출하고 Claude 요약과 분리하면 독립성은 유지 가능하다. 따라서 §11-b:149의 “Claude가 호출하면 곧 독립성 훼손”은 필요조건이 아니라 위험 모델이다. 그래도 현행 오너 직접 PowerShell 실행은 전달 단계와 선택적 누락 가능성을 줄이고 chain-of-custody가 단순해 더 우월하다. | 해당 없음. 다만 논거를 “호출 주체”가 아니라 “원문 직접성·불변 해시·무필터 전달” 기준으로 수정한다. |
| 8 | **REFUTE** | KR/JP 제출본에서 B/C 수치(40%, 1.500/1.488, 92/96%, TTS)는 0건이라 **수치 선반영은 없다**. 그러나 KR `:213,267`, JP `:213,267`은 A 기준선 프록시만으로 “설명 생성은 소형 로컬로 충분”, “설계가 검증”, “효과를 수치로 검증”이라고 쓴다. 이는 A의 합성 proxy를 성능 개선·충분성으로 읽게 하는 선제 인과 표현이며 §11의 제한보다 강하다. | “A 기준선 내부 회귀 실측; 설명 유용성·실고객 효과는 미검증”으로 하향하고 “충분/설계가 검증/효과”를 삭제한다. |

## Goodhart 오염 경로 요약

1. B가 enum 값의 직인용을 강제한다.
2. ⑤와 C selector가 동일 substring을 성공으로 센다.
3. 짧은 값 나열은 ⑤를 올리고 C에 선택되며, exact-string 기준 ⑦도 패러프레이즈만 하면 오른다.
4. 짧은 rationale은 ⑥의 제한된 긍정어를 피하기 쉬워 허위 PASS한다.
5. prompt 변경이 score도 움직이므로 ①·② 역시 독립 품질 판정자가 아니다.

따라서 현재 자동 지표 중 어느 것도 B/C의 설명 유용성을 독립적으로 판정하지 않는다. 최소한 블라인드 외부 판정 또는 입력값 인용과 판단 entailment를 분리한 holdout evaluator가 필요하다.

## 실행 로그 요약

- `--selftest`: exit 0, MAE 0.000, parse 80/80. 단 local rationale 분기 미실행.
- `--dry-run --mode C`: exit 0, 80콜 출력. 실제 기본 C 240콜과 불일치.
- `py_compile`: exit 0. 실행 순서 결함은 미검출.
- `python -S`: local eval dry-run, multiagent local dry-run, rules 경로 통과. Claude Code/site-packages 비의존 확인.
- Ollama 0.32.1 고정 seed 1000 동일 요청 2회: 동일 JSON. 이 단일 환경 관찰은 버전 간 보증이 아니다.
- 제출본 grep: B/C 결과값 선반영 0건; A 기준선의 과도한 충분성/효과 표현 4건(KR/JP 각 2건).

## 종합 판정

**한 줄 결론: A/B/C 실험은 `보강 후 진행`, 2층 실행 구조 권고는 `유지` — 현재 코드는 local 집계 회귀로 재실행 불가하고 C가 게이밍 가능한 자기 지표로 후보를 선택하지만, 코어 CLI의 Claude Code 비의존성과 오너 직접 교차벤더 원문 회수 구조는 실제로 확인됐다.**

