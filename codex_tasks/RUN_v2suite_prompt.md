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

## 끝나면
결과 전문을 Claude Code 세션에 붙여넣으면 — REFUTED 항목은 그 자리에서 정정, PASS는 PROJECT_CONTEXT §3에 로깅(감사 루프).

— 2026-06-30 (오너 실행용 핸드오프)
