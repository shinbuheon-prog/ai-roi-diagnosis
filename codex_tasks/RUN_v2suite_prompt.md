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

- 항목2·12 「코드자산 0」: `CLAUDE.md §2` · `strategy/2026-06-29_사업구조_고도화_AI디지털지원_리드너처링.md:221` · `cac2/2026-06-30_응모서초안_AI운영ROI진단_C부문.md`(§8 P0)가 **「검증된 코드자산 0(스캐폴드 有·정확도/실고객/본실행 0)」** 으로 일관 정정됐나? 단정 「코드자산 0」 잔존·스캐폴드와 충돌 남았나?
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

## 끝나면
결과 전문을 Claude Code 세션에 붙여넣으면 — REFUTED 항목은 그 자리에서 정정, PASS는 PROJECT_CONTEXT §3에 로깅(감사 루프).

— 2026-06-30 (오너 실행용 핸드오프)
