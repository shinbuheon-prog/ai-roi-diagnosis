# 구현 검토 — 로컬 소형 특화 모델을 Tier-1 provider로 (도그푸딩·게이트 후) (2026-07-18)

> 트리거: 오너 「구현 검토」 — LLM-OS-Models의 로컬 소형 GGUF 모델(LFM2.5-8B-A1B·KoHRM-Text-1.4B, llama.cpp/Ollama)을 우리 진단 엔진에 쓸 수 있는가.
> ⚠️ **이 문서 = 적합성·아키텍처·리스크 검토(설계층)**. 실제 모델 통합·코드 변경 **아님**(게이트 후·오너 실행). 전 수치 📐.
> 🔒 **불변 원칙 선언(CLAUDE.md)**: 데모 무비용(정적 HTML·외부 API 0)·PII 0는 **본 검토로 흔들리지 않음**. 로컬 모델은 데모 입구에 **들어가지 않는다**(아래 A=불채택 확정).

---

## 0. 연결점 — 이미 설계된 슬롯에 구체 모델 매핑

[컨셉 아키텍처 §3.5](2026-06-30_컨셉아키텍처_무인무build_진단교육컨설팅OS.md)에 **이미 「Tier-1 = CLI(정액 구독)·Ollama 로컬(미터링 0)」** 슬롯이 존재. 단 **코드 실물은 `roi_multiagent_diagnose.py`의 provider=`rules`(Tier-0·0토큰)·`api`(Anthropic 미터링)만 구현**·`local`(ollama/llama.cpp) **미구현이던 갭 → ✅ 구현 완료(2026-07-18·아래 §6)**. 이 개발자의 GGUF 모델이 그 빈 슬롯의 구체 후보다.

## 1. 어디에 쓰나 — 3 후보 판정

| 후보 | 판정 | 근거 |
|---|---|---|
| **A. Tier-0 데모 입구** (진단 채점) | **❌ 불채택(확정)** | 8축 점수는 enum에서 **결정론 산출**(LLM 불요·§3.5)·데모=정적 HTML·브라우저·외부 API 0·무비용 절대 원칙. GGUF는 서버/로컬 프로세스 필요 → 원칙 위반. **현행 룰 기반 유지.** |
| **B. Tier-1 rationale·교육 생성** (게이트 후) | **✅ 유효 옵션** | 오너 로컬/서버·미터링 0·**PII 0 강화**(로컬=데이터 외부 유출 0·국경데이터 회피에 오히려 유리). 구현 지점 = `roi_multiagent_diagnose.py`에 provider=`local` 추가(ollama HTTP 또는 llama.cpp). |
| **C. 개발·평가 워크플로** (지금 가능) | **✅ 무비용·즉시** | 골든셋 rationale을 로컬 소형 모델로 생성→우리 검증 게이트로 품질 평가. 프로덕션 아님·**「효과 미측정」 갭을 메우는 첫 데이터**. |

## 2. 도그푸딩 가치 (B-2 검증 흔적 후보·게이트 후)

우리가 진단 처방으로 파는 것(8원칙 **E 경량 디폴트·F 예외 라우팅·「라우팅=자본 배분」**·Lab 에세이 C4)을 **우리 Tier-1 엔진이 로컬 소형 모델로 실제 실천** = 말이 아니라 코드로 증명. 「고비용 프론티어 API 대신 작업에 맞는 경량/특화 모델」을 자기 엔진에 자기적용 → 기존 도그푸딩(가드·계약 훅)에 **모델 라우팅 층 1개 추가**. ⚠️ 게이트 후·「달성」 단정 금지·효과는 C 실험으로 실측 후에만 주장.

## 3. 모델 적합성 (정직)

- **LFM2.5-8B-A1B**(활성 1B MoE·Terminal/ToolBench SFT): 로컬 CPU 현실적(개발자 「A0.6~2B가 딱 좋다」)·단 **tool call·터미널 특화** → 우리 용도(8원칙 rationale·교육 **텍스트 생성**)와 용도 결이 다름.
- **KoHRM-Text-1.4B**(잠재공간 재귀·GGUF): 개발자 본인 명시 「추론 최적화 안 됨·느림·연구 단계」 → **프로덕션 부적합·실험만**.
- **함의**: 우리 rationale용은 **범용 instruct 소형**(Qwen3.5-2B·Gemma4·LFM2.5 베이스)이 더 맞음. 개발자 SFT본은 「로컬 소형이 실무 가능하다」의 **방증 + 모델 선정 참고**이지 그대로 채택 대상 아님. (개발자 3대장 추천=LFM2.5·Qwen3.5·Gemma4와 정합.)

## 4. 리스크·게이트

1. **품질 미검증**: 소형 모델 rationale이 8원칙 처방 품질을 내는지 = 우리 골든셋 평가 필요(현재 효과 0측정) → **C가 선결**.
2. **지속성**: 개인 개발자 파인튜닝본 = 프로덕션 의존 부적합. 실험/PoC만·베이스 모델(Liquid/Qwen/Google)로 자체 재현 경로 확보.
3. **라이선스**: LFM(Liquid AI)·Nemotron-Terminal(NVIDIA)·ToolBench(OpenBMB) 데이터/모델 라이선스 상용 가부 확인 게이트.
4. **무build 경계**: Ollama pull=모델 다운로드(빌드 아님). Tier-1은 원래 「오너 배선 인터페이스」로 무build 경계(L1+L2) **밖** = 서사 충돌 없음.
5. **정직성**: 「로컬 모델 씀」을 트랙션·달성으로 오독 금지. 응모서 **불추가**(§3.5에 「Ollama 로컬」 이미 있어 충분·drip 금지).

## 5. 판정 · 다음 스텝

- **즉시 가능(무비용·오너 로컬)**: **C 실험 1회** — 로컬 소형 instruct 모델로 골든셋 rationale 생성 → 검증 게이트로 품질 스코어. 「소형 로컬이 우리 처방 품질을 내는가」 첫 데이터. (이게 되면 B의 근거가 생김.)
- **✅ B 구현 완료(2026-07-18)** — 아래 §6. 다음 = C 실험(오너 로컬)으로 품질 실측.
- **불채택 확정**: **A** — 데모 입구는 룰 기반 결정론 유지(무비용 절대).
- **응모서·데모**: **불변**.

## 6. 구현 결과 (B·2026-07-18)

`scripts/roi_multiagent_diagnose.py`에 **provider=`local`(Ollama) 추가**:
- **콜러/비용 추상화**: `call_json`(api)·`call_json_local`(ollama)을 `caller`/`cost_of`로 분기 — single/multi 라우팅 로직 100% 공유(중복 0).
- **무비용·무의존**: `urllib`만(외부 패키지 0)·`http://localhost:11434`(외부 네트워크 0=루프백)·미터링 0·비용 0·PII 0(로컬 처리). `format=json·temperature=0`(결정론).
- **graceful**: Ollama 미연결 시 `ollama serve`/`pull` 안내 후 exit 1(크래시 0). `--dry-run`으로 모델 없이 라우팅 계획 검증.
- **정직성**: 결과 JSON honesty에 「비용 0=서버 전력 별도·품질=소형 모델 실측 전 📐」 명기. summary에 provider 필드.
- **검증**: 구문 OK·rules/api 회귀 불변·local dry-run(qwen2.5:3b 기본·auto 라우팅)·미연결 graceful — 4경로 통과. honesty guard·구조 계약 22건 통과. **데모(정적 HTML) 미변경**.
- **실행(오너 로컬)**: `ollama serve && ollama pull qwen2.5:3b` → `python scripts/roi_multiagent_diagnose.py --provider local --mode auto`.

## 7. C 실험 하네스 완성 (2026-07-18)

`scripts/roi_local_eval.py` — 로컬 소형 모델이 우리 8원칙 진단 구조를 **따를 수 있는가**를 골든셋 10케이스로 3지표 측정:
- **① grade 정합**(로컬 grade vs golden expected_grade 일치율) · **② 룰 레퍼런스 일관성**(로컬 8축 vs 룰 8축 MAE·0=완전 일치) · **③ 형식 안정성**(JSON 파싱 성공률·소형 모델이 스키마 지키나).
- **정직성**: 「정확도(실고객 ground truth) 아님 — 룰 일관성·형식 안정성=채택 프록시」·실 정확도는 Phase2 전문가 라벨 게이트. 로컬=미터링 0·PII 0·비용 0.
- **검증**: `--selftest`(룰을 로컬로 mock → MAE 0·파싱 100%·PASS)·`--dry-run`(80콜 계획)·미연결 graceful — 3경로 통과. 기존 `roi_golden.json`(10케이스)·`roi_golden.py` 재사용(중복 0).
- **오너 실행**: `python scripts/roi_local_eval.py --model qwen2.5:3b` → 결과 JSON(grade 정합%·평균 MAE·파싱%)이 `_results/`에 적재. **「효과 미측정」 갭의 첫 측정 인프라 = 완성**. 남은 것 = 오너 로컬에서 실제 모델 1회 실행(그 수치가 나오면 채택 가부 판단).

*2026-07-18 · B탭 · 검토층(구현 아님) · 관련: [[external-keynote-citation-gate]](모델·수치 인용 게이트)·Lab 에세이 C4(specialized/eval)·컨셉아키텍처 §3.5.*
