# Metaforge 대조 — 방법론 정합(validation) · 제품 차별(REFUTE) · framing 주의

> 원천: Metaforge(github svy04/metaforge·WebFetch 확인) = **개발자용** AI 실행 거버넌스 프레임. durable goal·Meta(기억/결정)·Orchestra(Claude/Codex 역할 라우팅: planner/critic/implementer/reviewer)·MFH(증거 게이트: 「에이전트 자체 보고를 증거로 취급 말 것」). ❌기업 AI 거버넌스 플랫폼 아님·❌프로덕션 아님·로컬 개발 워크플로.
> 정직성: 아래 방법론 정합=사실(두 구조 대조)·제품 차별=WebFetch 확인. 통화 원화+「N만엔」.

---

## 1. ★ 방법론 정합 — 우리 세션이 독립적으로 같은 패턴에 수렴 (validation)
| Metaforge | 우리 세션 bespoke 구현 |
|-----------|----------------------|
| **Durable Goal**(검증명령·성공기준·롤백 계약) | 북극성·게이트 정의(PROJECT_CONTEXT·CLAUDE.md §1 불변규칙) |
| **Meta**(기억·결정 기록·소스 추적) | PROJECT_CONTEXT §3 감사 로그·증거스냅샷·`memory/` |
| **Orchestra**(역할 라우팅: 플래너/비평/구현/검토) | 정직성 3계층(자가→Codex→오너)·측정/목표 라우팅 분리 |
| **MFH**(증거 게이트·**자체보고≠증거**) | 정직성 가드·재현 러너·Codex REFUTE·📐/게이트 라벨 |
> **핵심**: Metaforge의 MFH 원칙 **「에이전트 자체 보고를 상태 증거로 취급 말 것」 = 이 세션의 뼈대.** 오너가 나(에이전트)의 자기보고를 증거로 안 받고 Codex·가드로 강제 검증한 것이 바로 이것. → 우리 방법이 **인정된 패턴**임을 외부 프레임이 확인(자기검증 SPOF 방지 = 산업 공통 문제).

## 2. 제품 차별 — 다른 도메인 (REFUTE·흡수 아님)
| | Metaforge | **AI-Scan(우리)** |
|---|---|---|
| 타깃 | **개발자**(코딩 에이전트 운용) | **기업 의사결정자**(AI 도입) |
| 대상 | AI 실행 도구(Claude/Codex) 오케스트레이션 | 기업 **AI 운영 비용 거버넌스**(8원칙) |
| 층위 | 개발 워크플로 실행 OS(로컬) | 진단·투자 결정 지원(무료 입구→본사 카탈로그) |
| 고유 | 역할 라우팅·증거 게이트 | **업종 데이터 복리 벤치·비용 렌즈**(Metaforge 미보유) |
> **경쟁·흡수 아님**: Metaforge=AI *빌더*를 거버넌스, AI-Scan=기업의 AI *비용*을 진단. 도메인·타깃 다름.

## 3. ⚠️ framing collision 주의 (정직)
- 우리 북극성 = 「**AI 운영 거버넌스 OS** 제품화(독자 엣지)」. Metaforge도 「AI governance/실행 OS」 용어 사용 → **용어 충돌**.
- → 북극성을 **제네릭 "AI 거버넌스 OS"가 아니라 "기업 AI *비용* 거버넌스 *진단*(+업종 데이터 복리)"로 정밀화**해야 독자성 유지. 「OS」라는 넓은 주장은 이미 남들(Metaforge 등)이 다른 형태로 점유 → 우리 엣지는 **비용 렌즈 + 데이터 복리**라는 *좁고 구체적* 지점.

## 4. 개념 vocabulary 차용 (유효)
- 4-primitive(durable goal·memory·role-routing·evidence-gate)는 **거버넌스 레이어가 갖춰야 할 것의 깔끔한 어휘** → 우리 **②상시 거버넌스 구독** 제품 서술에 차용(구독=고객의 AI 운영에 goal·memory·역할·증거 게이트를 부여).
- MFH 「자체보고≠증거」 = 우리 정직성 core의 외부 언어(응모/설명에 인용 가능).

## 5. 도구 채택? · 정직성
- ⚠️ Metaforge를 **우리 워크플로 도구로 채택할지는 오너 결정**. 우리는 이미 primitive를 bespoke로 구현(가드·Codex·PROJECT_CONTEXT·memory) → 억지 채택 불필요(뚱냥이 교훈). 참고·검증용 대조.
- 방법론 정합=사실. 제품 차별=WebFetch 확인. framing 정밀화=권고(오너 서사 결정).

— 2026-07-01 (Metaforge 대조 · 방법론 독립수렴=validation · 제품 다른 도메인 · governance OS 용어 정밀화 권고)
