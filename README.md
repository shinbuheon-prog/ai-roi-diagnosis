# AI 도입 ROI 진단 · 리드 너처링 — 워크스페이스

> Classmethod Korea 신규사업 후보 · **CAC2 C부문(창출)**. K-Beauty 속마음 리뷰에서 법무 5리스크로 피봇해 분기한 독립 프로젝트.

## 0. 정체성 · 북극성
- **제품명**: **AI-Scan**(AI 스캔·**확정 2026-07-01**) — 「Scan, then Start」. 본사 AI-Starter 앞에 서는 무료 진단 입구([네이밍](strategy/2026-07-01_제품네이밍_해외법인영업확장.md)).
- **무엇**: 기업이 자기 AI 활용 현황을 8원칙으로 30초 진단(무료 입구)하고, 약점을 비용대책~기술 개선으로 너처링해, 클래스메소드 본업(AWS·생성AI·클라우드 컨설팅)으로 잇는다.
- **이중 목적**: 🚀 신규사업 창출 ∩ 🤝 본업 비즈니스 기여(리드 너처링).
- **독자 엣지(가설)**: 「AI 운영 거버넌스 OS」(8원칙 진단 + 교차벤더 검증 + 정직성 루프)의 제품화 — 본업 AWS 구축과 별개 신규 자산. ※ 검증 중(아래 §2).
- **AI 활용**: 진단·제안에 최소 Claude 활용. Claude Enterprise 세일즈·AWS Bedrock 인에이블먼트와 시너지.

## 1. 자산 맵
| 폴더 | 내용 |
|------|------|
| `demo/` | 동작 데모 4쌍(KR/JP·noindex·API 0·무비용) — 진단 입구·수요 LP·깔때기·데이터엔진 |
| `prompts/` | 진단 엔진 프롬프트 v1(8원칙 SYSTEM·JSON 스키마·정직성 규칙) |
| `strategy/` | 사업구조 고도화(§9 v2·§9-7 R2 검증종합) + AI ROI 관점 구조화(heritage) + **데이터 가치사슬**(무엇→누구→값매김·P1→P3 등반) |
| `product/` | 데이터엔진 누적 DB 스케치(린 구현·k-익명성) |
| `cac2/` | CAC2 재프레임 제안(미용 검증→AI 운영 ROI 도구) |
| `codex_tasks/` | Codex 교차벤더 검증 태스크 2종(REFUTE-first) |
| `gas/` | 진단 익명 적재 백엔드 의존(공유 collector type 10) — [gas/README](gas/README.md) |
| `heritage/` | 피봇 근거(김앤장 5리스크 살죽매핑) |

### 데모 4쌍
1. `ai_roi_diagnosis_{kr,jp}` — 8축 진단 입구. **비용가드 4종**(일일한도·캐시·경량디폴트·고위험승급=8원칙 자기적용 도그푸딩) + **BANT 진성 게이트**(SQL/MQL 자동판정) + 익명 적재 훅.
2. `business_lp_{kr,jp}` — **Fake-door 수요 선검증**. 헤드라인 A/B/C + 측정 3지표 + 유료 의향(PII 미수집).
3. `business_funnel_{kr,jp}` — 5단 너처링 깔때기. **①②④ 단독 P&L vs ③ 본업 매출(미계상)** + 핸드오프 0번 게이트 + 엣지 재정의.
4. `data_engine_dashboard_{kr,jp}` — AI 도입 동향 대시보드(전 수치 샘플·데이터 복리 시연).

## 2. 현황 — 「게이트 진입 전」 (정직)
5팀 검증(R2: finance·dev·marketing·strategy·sales)이 **GO/NO-GO 판정 불가**로 판정. v2가 회계 프레임(단독 P&L 분리)은 풀었으나 **3대 실측이 전부 0**:

| 공백 | 상태 |
|------|------|
| ① 수익 입력 **1/6** (토큰비 $0.02087 ✅실측 2026-07-01 · 단가·CVR·churn 등 5 📐) | 🟡 부분 실측 |
| ② 고객 수요 N=0 | 🟢 측정 도구 구현(LP) / 실 집행은 게이트 |
| ③ 코드 자산 0 | 🟢 비용가드·BANT·누적 DB 구현 / 실 엔진·DB 배포는 게이트 |

> **이것은 정직한 현 단계다.** v2의 "해소"는 프레임상 해소이며, **실측 전까지 "해소"라 단정하지 않는다.**

## 3. 게이트(선결) — 외부/오너 의존
1. ~~토큰비 실측~~ **✅ 통과(2026-07-01·$0.02087/건)** — 첫 게이트(토큰비만). 마진/BEP는 ARPA·빈도 가정 📐. 나머지 ① 5종(단가·CVR·churn 등)은 여전히 📐.
2. LP 실 트래픽 소액 집행 (DevelopersIO·링크드인·검색) — ②수요 신호.
3. ②AI 운영 거버넌스 구독 ARPA/churn 1차 청취 — 단독 매출 주축.
4. GAS 배포(`SPREADSHEET_ID`·`clasp push`·`GAS_URL`) · Codex v2스위트 실행 · 응모서 본체 반영 — 오너 액션.

## 4. 데모 가동
```bash
python -m http.server 8765     # 프로젝트 루트에서
# http://localhost:8765/demo/ai_roi_diagnosis_kr.html
```
모든 데모 = 정적 HTML, 외부 API 0(기본). 진단 적재는 `GAS_URL` 주입 시에만 네트워크 사용.

## 5. K-Beauty와의 관계
- **모태**: K-Beauty 속마음 리뷰(`../기획안_韓国美容_本音レビュー_workspace`). 그 8팀×Codex 검증 운영·정직성 루프·비용 거버넌스 8원칙이 이 프로젝트의 **도그푸딩 시드**.
- **분리 이유**: 법무 5리스크로 BM 원점 재설계 → 별개 사업 정체성.
- ✅ **경로 정리(2026-06-29)**: 워크스페이스 문서의 `_handoff/`·`scripts/`·`../../AGENTS.md` 상대링크를 이 폴더 기준으로 정규화. 누락 4파일(PoC스펙·8원칙원천 `ai_cost_governance`·`scripts/w2_ai_test.py`·`AGENTS.md`)은 원본에서 복사해 자기완결화.
- ✅ **heritage 링크 repoint(2026-06-30)**: 복사한 K-Beauty 원천문서(`ai_cost_governance`·`AGENTS.md`) 내 K-Beauty 전용 자산(`PRODUCT.md`·`team_operating_manual`·`c-6_model_router`·`ai_ops_structure_jp.html`·`codex_외부검증_설계`) 교차링크를 모태 워크스페이스(`../기획안_韓国美容_本音レビュー_workspace/…`) 상대참조로 정리. 5종 모두 타깃 존재 확인. 보존경계 준수(콘텐츠 무변경).

— 2026-06-29 분기 v1
