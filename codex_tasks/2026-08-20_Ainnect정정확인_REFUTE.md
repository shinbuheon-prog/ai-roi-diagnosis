# Codex REFUTE — Ainnect §8 정정 확인 (2026-08-20, 경량)

## 역할 (2에이전트 대립)
- A(낙관): 정정이 실제로 원 REFUTE 권고 4건을 반영했는지 최선 근거. B(비판·REFUTE-first): 불완전·재과장이면 반증.

## 배경
`_results/codex_ainnect_candidate_results.md`(closed·corrections_required)의 4건 조치를 Claude가
정정한 커밋이 다시 트리거됨. 새 REFUTE 라운드가 아니라 「변경」 반영 여부만 확인.

## 검증 대상 주장 (전건)
1. §8 제목·서술이 "관측 후보"에서 "아이디어 로그(연락·평가·실행 금지)"로 낮춰졌고, 리퍼럴 구조·선행조건 등
   제안형 서술이 제거됐다.
2. "재사용 가능하나" → "재사용 가능성 미검증 — 오너 조사 전 판단 금지"로 정정됐다.
3. "완전 미접촉·계약 0" → "저장소 내 접촉 기록 미확인(오너 확인 필요), 계약 여부 미확인"으로 정정됐다.
4. Schift "3주 정체" 단정 → "23일 경과, 실제 교신·정체 여부는 오너 확인 필요"로 정정됐고, memory
   파일(`ainnect-geo-partner-referral-candidate.md`)도 동일 내용으로 정정됐다.

## 지시
1. `strategy/2026-07-23_파트너2트랙_수익화구조_Schift_Tiro파일럿.md`의 §8을 직접 읽어 위 4건만 확인(전체 재검증 불요).
2. 반영 안 됐으면 REFUTED 유지, 반영됐으면 PASS로 종결.

## 산출 → `_results/codex_ainnect_candidate_v2_results.md` 커밋 + pending.json 상태 갱신

결과 파일은 `## 주장` `## 반증` `## 판정` `## 변경` 4개 한국어 헤딩을 포함할 것.
상태를 closed로 갱신하기 전에 `python scripts/codex_ledger.py validate` 를 실행해 exit 0 을 확인할 것.
