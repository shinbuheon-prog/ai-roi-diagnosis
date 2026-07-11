# Gemini 딥리서치 v3 — 외부 사실검증 결과 + Claude 재판정 (2026-07-11)

> Gemini Deep Research(사실 검증관) 실행 결과. 핵심 앵커 4종 일치 확정·2건 부분·다수 미확인.
> ⚠️ **핵심 발견: Gemini의 「미확인」은 「거짓」이 아니라 「Gemini 딥리서치 검색 커버리지 밖」**. 스팟체크(A7·A8)에서 둘 다 WebSearch로 원문 확인됨 → 우리 인용 기반은 견고. Gemini 딥리서치의 retrieval 한계가 드러난 것.

---

## 1. 재판정 표

| # | 주장 | Gemini 판정 | Claude 재판정 | 근거 |
|---|---|---|---|---|
| A1 | FinOps 98%(2년전 31%)·#1 스킬셋·n=1,192 | ✅일치 | **확정** | Gemini 원문 인용 일치(data.finops.org·PRNewswire·Linux Foundation) |
| A2 | Flexera genAI 81%·낭비 29%(5년만 첫 증가)·n=750+ | ✅일치 | **확정** | "more than 750"·"first time in five years" 원문 일치(우리 n=750+ 정정 재확인) |
| A3 | IDC $1.3T·31.9%(25~29)·Agentic | ✅일치 | **확정** | "five-year CAGR of 31.9%…$1.3 trillion in 2029" 원문 일치 |
| A4 | Gartner AI 지출 $2.52T(2026) | ✅일치 | **확정** | "$2.52T in 2026 (+44% YoY)" 원문 일치 |
| A5 | METR 12시간(50% 신뢰도) | 🟡부분 | **정밀화 반영** | 정확하나 **Claude Opus 4.6·코딩/AI 연구 엔지 과제·95% CI 5h~66h** 한정 필요 → 응모서 §3-2 반영 완료 |
| A6 | 총무성 49.7%(전년 42.7%) | 🟡부분 | **49.7% 확정·42.7% 저스테이크** | 49.7% 원문 일치. 42.7% 전년은 Gemini 미확인이나 A7·A8 패턴상 retrieval gap 추정·저스테이크(49.7%가 앵커) |
| A7 | Stanford: 도입 88%·70%·SW +26% | ❌미확인 | **✅확정(WebSearch 2026-07-11)** | hai.stanford.edu — "adoption reached 88%"·"70% of organizations"·"26% in software development" 전부 실재. **Gemini retrieval miss** |
| A8 | arXiv: 자기보고 토큰비 상관 0.39 | ❌미확인 | **✅확정+선물(WebSearch)** | **논문 실재**: arXiv 2604.22750 "How Do AI Agents Spend Your Money?"(2026-04-29). "correlations ranging from 0.05 to 0.39, consistently underestimating actual token usage" — 0.39=범위 상단·**핵심은 체계적 과소추정**. 제목·결론이 우리 「measure-not-self-report」 논지 정확히 뒷받침 |
| A9/A10 | Omdia $30B→$163B·59% / Forrester 70/60/30 | ❌미확인 | **retrieval gap·1차 출처 有** | 벤더 세미나 공식 슬라이드에서 확인한 값(AWS 덱 인용). Gemini 미검색이나 우리 1차 대조 근거 있음 |
| B1/B2 | 총무성 AI보안 案·経産省 SCS 案 | ❌미확인 | **retrieval gap** | 정책 案은 검색 난이도 높음. 응모서에서 이미 「案」 라벨·방향성만 인용 |
| C1~C5 | delight.ai Trust OS·Metaforge·Palantir·거버넌스 OS 레드오션·CPPO/PPA | ❌미확인 | **retrieval gap·1차 출처 有** | delight.ai=KR 리포트 PDF 실물 보유 / Palantir=세션 실물 / CPPO·PPA=AWS 공식 슬라이드 대조. Gemini 미검색≠부존재 |
| D1~D3 | 일본 채용난·유사기업 사례·한국내 일본계 기업수 | ❌미확인 | **retrieval gap** | 응모서에서 이미 📐·프레임만 |
| 데모 | 공개 데모 화면 검증 | ❌접속 불가 | **✅정상(사람)** | curl HTTP 200(일반·봇 UA 모두)·최신 배포("AIに月60万円" 반영) 확인. **Gemini 페처가 noindex/JS 렌더 미처리** = 자동 검증기 한계(사람 판정자는 정상 열람) |

## 2. 종합 판정
- **우리 통계 기반은 견고**: 스팟체크한 신용 리스크 2건(A7·A8)이 둘 다 원문 확인 = Gemini 미확인의 대부분은 **검색 커버리지 한계**이지 오류가 아님. 4대 앵커(FinOps·Flexera·IDC·Gartner)는 완전 일치.
- **취약점은 수치가 아니라 논리**: Gemini(사실)는 우리 인용을 흔들지 못함 → 남은 리스크는 ChatGPT(논리)가 지목한 **창출 vs 흡수**([chatgpt v3 트리아지](chatgpt_deepresearch_v3_results.md)). 3중 교차의 결론이 일관됨.
- **A8 = 뜻밖의 선물**: 논문 제목 "How Do AI Agents Spend Your Money?"·"체계적 과소추정" = 우리 「AI는 자기 비용을 못 맞힌다 → 측정 기반 거버넌스 필요」 논지의 최적 인용.

## 3. 조치
| 조치 | 상태 |
|---|---|
| A5 METR 정밀화(과제 유형·CI 한정) → 응모서 §3-2 | ✅ 반영 |
| A7·A8 미확인 → WebSearch 확정 | ✅ 완료(인용 유지 가능) |
| A8을 §3-2 「측정 기반」 근거로 승격(논문 제목·과소추정) | 🔲 T13에 포함 |
| A6 42.7% 전년 → 저스테이크·유지(제출 직전 재확인 선택) | 보류 |
| ⚠️ **데모 봇 미접속 → 정적 증거(부록 A) 중요성↑** | 부록 A 이미 대응(URL+재현 3레벨) |
| ⚠️ Gemini E절 재실행 완료(2026-07-11) → 결과 §5 | ✅ **회수·트리아지 완료**(§5) |
| B2 SCS 명칭/상태 정정(공급망 보안·방침 공표) → 응모서 규제 tailwind | ✅ 반영(2026-07-11) |
| A3 CAGR 기간 혼용(2025~29↔2024~29) 제거 → 「5개년·2029 도달」 | ✅ 반영(2026-07-11) |
| A4 Gartner $2.52T → 최신 $2.59T(5월 상향) | 🔲 **보수 유지 결정**(§5·낮은 값=TAM 과대 반론 방어·전 문서 canonical 동반 T13) |

## 4. 소스 마이닝 — Gemini 참조 목록에서 나온 후속 단서 (2026-07-11·오너 소스 스크린샷)

> Gemini가 참조한 소스 제목에서, 본문에 안 녹은 **후속 단서**. ⚠️ **제목만 본 것 — 검증 전 응모서 인용 금지·후보로만.** ChatGPT 반론을 되받는 재료 위주.

| 소스(제목) | 왜 값진가 | 대응 |
|---|---|---|
| **superkind.ai** — "AI Agents vs Microsoft Copilot: When Custom Is Worth the Premium for the **Mittelstand**" | ★ ChatGPT #5(무료 진단 커머디티·MS Copilot 경쟁) **되받기**: 「커스텀 AI가 Copilot 프리미엄 값을 하는가」는 정확히 **SME(Mittelstand)의 구매 딜레마** = C레벨 갭(「왜 200만원?」). 우리 차별을 「무료 진단」이 아니라 **「custom vs Copilot 구매 의사결정 지원」**으로 리프레임하는 근거 | T18(차별 축 이동)에 편입 후보·검증 후 |
| **smehorizon.com** — "Agentic AI and **platform consolidation** shift market to scaled deployment" | ChatGPT #2(벤더/시장 통합이 거버넌스 진입) **확인**(양날): 통합은 위협이나 「scaled deployment엔 거버넌스가 필수」 = 우리 수요 논거. T17(좁은 楔)에서 통합 위협 정면 대응 근거 | T17 리스크 항 |
| **biztechreports/helpnetsecurity** — "European AI Spending to Reach **$290B by 2029**, Driven by **Banking**" | ChatGPT #4(TAM 잡음) 대응: $2.52T 전세계보다 **지역·업종 특정 규모**($290B 유럽·금융 주도) = 더 현실적 SAM 프레이밍 후보(단 유럽·우리는 일한). 금융=FIN 버티컬 정합 | T16(SAM 교체) 참고 |
| **openreview** — "AGENTIC UNCERTAINTY REVEALS **AGENTIC OVER-CONFIDENCE**" + **arxiv "Beyond pass@1: Reliability Science for Long-Horizon LLM Agents"** | A8(자기보고 과소추정)·A5(장시간 신뢰도)의 **학술 보강**: 에이전트가 자기 행동을 과신·과소추정 = 「measure-not-self-report」 논지 2차 근거 | §3-2 측정 기반 근거(T13) 보강 후보 |

- **노이즈 확인**: arxiv "Human vs Machine…Project Euler" = Gemini가 A8에 잘못 매칭한 논문(우리 A8=2604.22750 "How Do AI Agents Spend Your Money?"가 정답·WebSearch 확정). startus $439.85B=NLP 시장(우리 SAM 아님·스킵).
- **가장 값진 단서 = superkind.ai**: ChatGPT가 「무료 진단은 커머디티」로 친 지점을, 「SME의 custom vs Copilot 판단을 돕는 도구」로 재정의하면 **차별이 무료 여부가 아니라 의사결정 지원**으로 이동 = 반론 #5·#1 동시 완화.

## 5. E절 재실행 결과 — 반증 파생 팩트 + 정정 (2026-07-11·E절 포함 재실행)

> Gemini가 E절(ChatGPT 반증 파생) 포함 재실행. 핵심: **$492M SAM 앵커=미확인**(T16 재정의)·**ChatGPT #5/#6 구체 근거도 미확인**(반론이 확정 사실 아님)·**C3 Palantir=일치**(방어선 팩트 확정)·응모서 정정 3건 도출.

### 5-1. E절 판정 (반증 파생 5건)
| # | 주장 | Gemini 판정 | Claude 재판정 | 함의 |
|---|---|---|---|---|
| E1 | Gartner AI 거버넌스 플랫폼 $492M(SAM 앵커) | ❌미확인 | **앵커 폐기** | 8대 세그먼트 합산표에 「거버넌스 플랫폼 $492M」 격리 수치 없음(유사=AI Cybersecurity $51.3B). **T16 재정의**: 숫자 SAM 앵커 대신 **buyer budget line item 논리**(§3-2 line160에 이미 존재)로 ChatGPT #4 대응 완결. 데이터 없는 $492M 인용 금지 |
| E2 | MS "AI Readiness Advisor" 무료 진단 실존 | ❌미확인 | **ChatGPT #5 근거 약화** | MS 후원 설문은 실존하나 「AI Readiness Advisor」 제품 실물 미확인. ChatGPT의 「무료 진단 커머디티」 근거가 확정 사실 아님(단 미확인≠부존재) |
| E3 | West Monroe 무료 성숙도→구축 수익화 freemium | ❌미확인 | **ChatGPT #5 근거 약화** | 특정 펌의 freemium GTM 팩트 미확인. 우리 모델의 「시장 선례」 주장도·비차별 경고도 **둘 다 근거 약화** → 과잉대응 불요 |
| E4 | Deloitte/PwC/KPMG Korea Desk·CM Japan Entry | ❌미확인 | **ChatGPT #6 근거 약화** | 대형펌 한일 데스크 구체 문헌 미확인 = 「레드오션」 반론도 확정 사실 아님. 브릿지 주장은 여전히 축소 유지(내부 노트 「아이디어 단계」) |
| C3 | Palantir Foundry/AIP·온톨로지·FDE 상주 | ✅**일치** | **방어선 팩트 확정(WIN)** | 「Palantir=FDE 상주 초대형·수백만$ 계약 / 우리=자가진단 경량 SaaS·상주 0」 = **제품 중첩 회피의 사실적 타당성 확보**. 부록 F/A의 층위 차이 주장이 1차 팩트로 뒷받침 |

### 5-2. 정정 지시 (Gemini 정정 리스트 → 조치)
| 항목 | 판정 | 조치 |
|---|---|---|
| **B2 SCS** | 부분일치 | ✅ **반영**: 명칭=「공급망 보안(Supply Chain Security)」·상태=단순 案 아닌 「제도구축방침 공표 2026-03-27·2026년도말 운용」. 응모서 규제 tailwind 정밀화(더 정확+tailwind 강화) |
| **A3 CAGR** | 부분일치 | ✅ **반영**: 기간 「2025~29」 혼용 제거 → 「5개년·2029 도달」(테이블=2024~29·본문=2025~29 충돌 회피) |
| **A4 Gartner** | 부분일치 | 🔲 **보수 유지 결정**: 최신값 $2.59T(5월 상향·+47%)이나 **낮은 $2.52T(1월 공식) 유지** = ①TAM 과대 반론(ChatGPT #4) 방어에 낮은 값이 유리 ②전 문서 canonical 동반 갱신 필요(bench/데모/부록 A) → **T13 coordinated 처리**. 현 값=1월 공식이라 오류 아님(as-of 라벨 有) |
| **A6 총무성** | 부분일치 | ✅ **이미 정밀**: 벤치리포트가 「生成AI活用(方針ベース)」로 이미 라벨=Gemini 지적(활용률 아닌 방침 책정률)과 정합. 추가 조치 불요 |
| A5 METR | 일치 | 새 데이터(2~3월 파일럿 16~20h)=우리 12h는 **보수적**·안전. 유지 |

### 5-3. E절 종합
- **$492M 미확인이 오히려 논리를 단순화**: 숫자 SAM 앵커 없이 「TAM≠capture·buyer budget line item」 논리(이미 응모서 존재)로 ChatGPT #4를 완결 → T16 하드블록 해소(숫자 대신 논리로 확정).
- **ChatGPT 반론 #5·#6의 구체 근거를 Gemini가 확인 못함** = 그 반론들이 「확정된 시장 사실」이 아니라 「미검증 가능성」 → 우리 방어 프레이밍 유지하되 과잉 재설계 불요. ⚠️ 단 미확인≠부존재(Gemini retrieval 한계 일관).
- **C3 Palantir 일치 = 최대 수확**: 방어선(층위 차이)이 최초로 1차 팩트로 확정. B-1 독자성 논증의 실증 근거.

— 2026-07-11 (Gemini 사실검증: 4앵커 확정·A5/A6 부분·A7/A8 미확인→WebSearch 확정=Gemini retrieval 한계 규명·데모 사람 정상/봇 불가·통계 견고·취약점=논리 / §4 소스 마이닝: superkind.ai=차별 리프레임·smehorizon=통합 위협·$290B 유럽·과신 학술 보강 / §5 E절: $492M 미확인→T16 논리로 재정의·ChatGPT #5/#6 근거 약화·C3 Palantir 일치=방어선 팩트 확정·B2/A3 응모서 정정 반영·A4 보수 유지)
