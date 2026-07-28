검증 대상 커밋: 81b7d7b80536002e43b2be692bd33ef119e03c3a

## 주장

PR #197은 인트로의 보강 정보 5요소를 STEP 1 아래 접이식으로 옮기고 과제 카드 배치를 정돈하면서, 내용·정직 라벨·반응형 동작을 보존한다.

## 반증

- 부모 커밋과 6개 demo/deploy 파일의 diff를 대조했다. 이동된 5요소인 ①가설 시산 예시, ②Flexera 2026 근거와 29%·15~30%·실측 아님 라벨, ③무료 운영 이유, ④8원칙 자기적용 설명, ⑤「데모=샘플 진단 로직」 및 정밀진단 Phase 라벨은 문구 유실 없이 `details.intro-more` 안에 보존됐다. 삭제된 것은 flow strip의 중복 시작 링크뿐이다.
- 접이식은 기본적으로 닫혀 있으나 STEP 1 제목 직후, 업종 선택·진단 입력보다 앞에 summary가 실제 렌더링된다. 상단 lead에도 자기응답 기반 추정 라벨이 노출되고, 결과 화면 `trustLine`은 자기응답 기반 1차 스크리닝·추정·실측진단 필요성을 다시 고지한다. 따라서 핵심 정직성이 사라졌다고 보기는 어렵다. 다만 「데모=샘플 진단 로직」의 정확한 문장은 사용자가 접이식을 열어야 보이는 점은 투명성 강도의 경미한 하향이다.
- Chrome DevTools 실측:
  - 375px: grid `294px` 1열, 카드 우측 327px, 문서 scrollWidth 360px로 가로 오버플로 0.
  - 768px: `225px × 3열`, 두 행 정렬, 문서 scrollWidth 753px로 오버플로 0.
  - 1280px: 약 `280.66px × 3열`, 두 행 정렬, 문서 scrollWidth 1265px로 오버플로 0.
  - 세 해상도 모두 summary 노출, 기본 접힘, JavaScript exception/log error 0.
- JP summary의 `試算の例`과 `なぜ無料か`는 자연스럽고 의미가 명확하다. 반면 `この診断自身への8原則の適用`은 무생물인 `診断`에 `自身`을 붙인 직역투·내부 설계 문체로 읽힌다. 고객용 문안으로는 `この診断における8原則の実践` 또는 간결하게 `この診断への8原則の適用`이 자연스럽다.
- `demo`와 `deploy_pages`의 KR/KR_sec/JP 세 쌍은 각각 blob hash가 완전히 일치한다.

## 판정

**FAIL / corrections_required.** 기능·정보 보존·정직성·반응형·동기·콘솔 항목은 통과했으나, 요청된 JP 네이티브 문안 게이트에서 `この診断自身への8原則の適用` 1건이 남았다. 이 표현을 자연스러운 고객용 일본어로 교정한 뒤 재검증해야 한다.

## 변경

- 검증 결과 `_results/codex_pr197_results.md`를 추가했다.
- FAIL이므로 `codex_tasks/pending.json`을 `closed/accepted`로 갱신하지 않았다.
- 제품 코드와 제출·배포 파일은 변경하지 않았다.

검증:

- `python scripts/codex_ledger.py validate` → exit 0
- Chrome CDP 375/768/1280px → 레이아웃·오버플로·summary 노출 확인, JS 오류 0
- demo/deploy 3쌍 `git hash-object` → 전부 일치
