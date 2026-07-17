# C부문 이관 안내 (2026-07-17)

> CAC2 **C부문(業務改善·Claude Enterprise 도입 컨설팅 문서 자동화 세팅)** 자산은 전용 저장소로 이관됨.
> **정본**: https://github.com/shinbuheon-prog/cac2-c-workspace (private)
> 로컬: `../CAC2_C_워크스페이스/`

## 이관 사유
B/C 탭이 이 저장소의 워킹트리 하나를 공유하다 **브랜치 전환 경합**으로 커밋이 상대 브랜치에 실리는 사고 발생(2026-07-17·PR #57에서 worktree cherry-pick으로 복구) → 저장소 분리로 구조적으로 차단.

## 이관된 파일 (이 저장소에서 삭제·git 히스토리는 보존)
| 구 경로 | 신 경로(cac2-c-workspace) |
|---|---|
| `cac2/2026-07-14_응모서초안_Claude도입컨설팅자동화_C부문.md` | 동일 경로 |
| `cac2/2026-07-17_C_실물게이트_실행킷.md` | 동일 경로 |
| `cac2/2026-07-17_C_품질컨설팅_통합태스크.md` | 동일 경로 |
| `cac2/appendix_C_setting_architecture_kr.html` | 동일 경로 |
| `product/ce_security_qa_kit/` (6→7파일·手順書 추가) | 동일 경로 |
| `blog/C/` (2파일) | 동일 경로 |

## 이 저장소에 남는 것 (정본 유지)
- `strategy/2026-07-14_3부문분리_응모설계_1인3안.md` · `strategy/2026-07-14_매거진_차용검수_도그푸딩증거_죽음의계곡프레임.md` — C 쪽에는 **스냅샷 사본**(`reference/`)만 있음. 갱신은 여기서.
- B부문·데모·deploy_pages·공용 전략 전부.

## 운영 규칙 (bc-session-split-operation 메모리 갱신됨)
- B탭 = 이 저장소(`ai-roi-diagnosis`) / C탭 = `cac2-c-workspace`. 워킹트리 공유 없음 → 브랜치 경합 원천 차단.
- C부문 파일을 이 저장소에 재생성하지 말 것(이중 소스 드리프트 방지).
