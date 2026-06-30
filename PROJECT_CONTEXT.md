# PROJECT CONTEXT — AI 도입 ROI 진단 · 리드 너처링

> 세션 시작 시 먼저 읽기. 종료 시 §3 현황·§4 이슈·§5 태스크 갱신.
> 분기일 2026-06-29 (K-Beauty 속마음 리뷰에서 피봇).

## 1. 레이어 · 경로 (무엇이 마스터인가)
| 레이어 | 마스터 | 비고 |
|--------|--------|------|
| 사업구조·전략 | `strategy/2026-06-29_사업구조_고도화_AI디지털지원_리드너처링.md` | §9 v2(단독 P&L·핸드오프 0번게이트·엣지 재정의) · §9-7 R2 5팀 검증종합 |
| 진단 엔진 정의 | `prompts/ai_roi_diagnosis_prompt_v1.md` | 8원칙 SYSTEM·JSON 스키마·정직성 규칙 |
| 데모(동작) | `demo/*.html` | HTML이 마스터. 4쌍 KR/JP |
| 데이터엔진 DB | `product/2026-06-29_데이터엔진_누적DB_스케치.md` | Sheets 2탭·k-익명성·린 구현(미배포) |
| CAC2 응모 | `cac2/2026-06-22_재프레임제안_AI운영ROI도구.md`(방향) · `cac2/2026-06-30_응모서초안_AI운영ROI진단_C부문.md`(초안 v0.1·13섹션) | 응모서 본체 반영·양식 매핑=오너 결정 |
| 교차검증 | `codex_tasks/verify-ai-roi-{diagnosis,v2-suite}.md` | REFUTE-first |
| 적재 백엔드 | 공유 collector `~/Desktop/gas-projects/kbeauty-collector`(type 10 `roi_diagnosis`) | [gas/README](gas/README.md) |

## 2. 정합 규칙 (변경 시 전 레이어 동기화)
- **통화**: KR=원화+「N만엔」(¥ 금지) / JP=¥. 데모 수정 후 KR ¥ 잔재 0 점검.
- **단독 P&L 분리**: ①무료진단(수익0)·②구독·④데이터=신규 단독 / **③ 본업전환=본업 매출·신규 P&L 미계상(KR=미계상/JP=未計上)**. 한 곳도 ③을 신규 매출 계상 금지.
- **정직성 표기**: 단가·CVR·ARPA·토큰비 = 전부 📐(미실측). 대시보드·LP 수치 = 샘플(실 트래픽 전).
- **8원칙 라벨**: A~H 순서·명칭 고정(데모·프롬프트·DB 스키마 일치).
- **noindex**: 전 데모 `<meta robots noindex>`.
- **PII 0 / k-익명성**: 적재 band·점수만, 집계 셀 N<5 마스킹.

## 3. 현황 (2026-06-29 · 게이트 진입 전)
- **피봇 완료**: K-Beauty 5리스크 → AI ROI 진단·리드 너처링. 이중목적(창출∩기여).
- **5팀 검증(R2) = GO/NO-GO 판정 불가**: 3대 실측 0(①수익입력 ②수요 ③코드자산). §9-7 반영, 9-6=「PoC 게이트 진입 조건」으로 강등, 0순위 수요 트리거(Fake-door) 추가.
- **구현 완료(정적·내부)**: 데모 4쌍 / 진단 비용가드 4종+BANT SQL 게이트(도그푸딩) / Fake-door 수요검증 LP / 데이터엔진 누적 DB 린 구현(GAS type 10·k-익명성 집계·익명 적재 훅·PII 0·네트워크 0 기본) / Codex v2스위트 검증 태스크.
- **검증 통과**: 전 데모 오버플로 0(1280·390)·콘솔 0·KR 통화 클린·noindex 8/8·적재 PII 0.
- **Codex 교차검증 통과(2026-06-30·2회)**: v2스위트 **13항목 verdict PASS**(단독 P&L·비용가드·PII·k-익명·Fake-door·§9-7·enum·A2·응모서·**13 컨셉 무인·무build·확장성 + 코드 대 주장**). 항목 13-e는 Codex가 **코드 직접 실행**으로 확인(rules low0/mid48/high85%·0토큰, auto 라우팅, multi 9콜, 진단→교육 체이닝). 정직성 3계층 「사실값(Codex)」 충족. **Codex 지적 정정**: ①9-6 「조건부 GO」→「PoC 게이트 진입 조건」 강등 ②컨셉 「멀티에이전트 코드 0」 잔재 표현 → 「실증 0·스캐폴드 있음」 통일 ③「풀 파이프 검증」 → 「dry-run 체이닝 검증」. 미정정 리스크(게이트) = SPREADSHEET_ID/GAS_URL placeholder·샘플 엔진·본실행 품질/비용 미실측.

## 4. 열린 이슈
- ~~**복사 스냅샷 경로**~~: ✅ 해소(2026-06-30). 워크스페이스 문서 `_handoff/`·`scripts/`·`../../AGENTS.md` 링크 정규화 + 누락 4파일 복사(자기완결) + 복사 heritage 문서 내 K-Beauty 전용 자산 교차링크 5종을 모태 워크스페이스 상대참조로 repoint(타깃 존재 확인·콘텐츠 무변경).
- **GAS 의존**: 적재 백엔드가 공유 collector(K-Beauty와 동일 GAS 프로젝트). 분리 운영 시 별도 Spreadsheet/배포 결정 필요.
- **진단 실엔진 미구현**: 데모=클라이언트 샘플 스코어링. 실 8원칙 AI 진단(LLM 1콜→JSON)은 토큰비 실측 후 Phase.
- **멀티에이전트 「코드 0」 → 스캐폴드 있음(2026-06-30)**: `scripts/roi_multiagent_diagnose.py`(**provider=rules=Tier-0 토큰비 0원 디폴트**·외부 API 0콜·실측 low0%/mid48%/high85% / provider=api: single·multi·auto=8원칙 자기적용 라우팅·dry-run 통과). §9 「실엔진 0」 비판을 「코드 있음·실행=게이트」로 전환. **단 정확도(일치율) 미검증**(Phase2 골든셋·8팀). 무build 시연: `roi_samples.json` 프로파일만 바꾸면 코드 변경 0.
- **L2 교육 생성 + 체이닝 + Tier-1 로컬(2026-06-30)**: `scripts/roi_education_generator.py` — `--from-diagnosis`로 진단 출력→약축 자동 추출(진단→교육 dry-run 체이닝 검증·본실행 품질 미검증), `--provider ollama`(로컬 0마진 디폴트)/api. **진단 Tier-0(0토큰)→교육 Tier-1(0마진)=외부비용 0** 파이프. 교육 품질 미검증=사람 게이트, ollama 실행=오너 로컬.
- **검증 시뮬레이션 + 임계 최적화(2026-06-30)**: `scripts/roi_simulate.py [--sweep]` — 합성 org 몬테카를로(Tier-0 0토큰). **임계 sweep 결과 라우팅 정책 교체**: 구 OR(44.7%·$119·recall73%) → **점수<40 채택**(15.5%·**$41**·recall100%)=비용 65%↓. `route_mode` 반영. 캐비엇: recall 프록시=점수<40(순환)·비용절감만 robust·정확도/실수요 미검증. 3-렌즈(하이브리드 알고리즘·최적화 프레임워크·검증 시뮬)=컨셉 §8.
- **토큰비 하네스 미비(2026-06-30 발견·VERIFY 처방 실행 중)**: 복사된 `scripts/w2_ai_test.py`는 K-Beauty 미용 일치율(CG-3·골든셋 N=15)용 — `calibration.py`·`p1-1/p1-2` 의존 누락으로 **실행 불가**, 측정 대상도 ROI 8원칙이 아님. ROI 토큰비는 별도 골든셋+러너 어댑트가 선행(기존 `MODEL_PRICING_USD`·`call_anthropic` 로직은 차용 가능). 「토큰비=w2_ai_test 즉시」는 거짓 정합이었음. → ✅ **해소(2026-06-30)**: ROI 전용 `scripts/roi_token_cost.py`(+`roi_samples.json`) 신규 구현 — 의존성 0·dry-run 통과·토큰비는 정확도 무관(골든셋 불요). API키 실행만 게이트.

## 5. 다음 태스크 후보
- **게이트 통과 선결(외부/오너)**: ①토큰비 — ✅ **하네스 구현**(`scripts/roi_token_cost.py`+`roi_samples.json`·의존성 0·dry-run 통과) → **API키 실행만 남음**(오너): `export ANTHROPIC_API_KEY=… && python scripts/roi_token_cost.py` ②LP 실 트래픽 소액 집행 ③②구독 ARPA 청취(大森さん·인터뷰 가이드 `strategy/2026-06-30_ARPA_핸드오프_인터뷰가이드.md` 준비됨) ④GAS 배포(런북=데이터엔진 부록 A)·Codex v2스위트(✅ 12/12 PASS)·응모서 반영.
- **내부(게이트 무관)**: ~~복사 스냅샷 내부경로 정리~~(✅ 2026-06-30) · ~~데이터엔진 배포 스케치 구체화~~(✅ 2026-06-30 v1.1: 런북·계약·enum·체크리스트·임계가설) · ~~enum 정준코드표 확정+데모 반영~~(✅ 2026-06-30 IT_SW|FIN|MFG|RETAIL|MED|PUBLIC|ETC·KR/JP→동일코드 검증) · ~~LP→진단 variant `?v=` 연결~~(✅ 2026-06-30 A2) · ~~응모서 초안~~(✅ 2026-06-30 [cac2/2026-06-30_응모서초안](cac2/2026-06-30_응모서초안_AI운영ROI진단_C부문.md) v0.1·게이트 진입 전 프레임·양식 매핑은 오너).
- **내부 후보 소진** — 다음은 게이트 통과 선결(외부/오너): 토큰비 실측·LP 트래픽·ARPA 청취·GAS 배포·Codex v2스위트.
- **검증**: 데모/문서 변경 시 Codex v2스위트(REFUTE) 재실행.

## 6. 작업 원칙
1. 데모 변경 = HTML 마스터 직접 수정 → 오버플로 0·콘솔 0·KR 통화·noindex 검증 → commit/push.
2. 수치·메시지 변경 시 §2 정합 규칙 전 레이어 동기화.
3. 정직성: 미실측은 📐, 현 단계는 「게이트 진입 전」.
4. 세션 종료 시 §3·§4·§5 갱신.
