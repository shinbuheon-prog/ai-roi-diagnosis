검증 대상 커밋: `5d42aa2` (`feat: 축별 개선폭 표시 추가 + JP 데모 icpFit 크래시 버그 수정`)

## 주장

검증 대상은 (1) JP `icpFit()`이 KR의 조건·임계값·반환 구조를 동일하게 이식하고 일본어 문구가 의미를 보존했는지, (2) 축별 개선폭 산식이 총점 산식과 일치하고 단일 축 가정이 명시됐는지, (3) KR·JP 기능 및 demo/deploy 미러가 동기화됐는지의 세 주장이다.

## 반증

1. **주장 1 — CONFIRMED.** `demo/ai_roi_diagnosis_kr.html:951-964`와 JP `:769-780`을 정규화 비교했다. `why` 문자열과 주석만 제거한 함수 구조는 byte-equivalent였고, 반환 순서도 양쪽 모두 `out,out,starter,core,near,near`였다. 조건은 공공 제외, 규모 `>=5` 제외, `aws==='none_plan'`이며 지출이 빈 값 또는 `s1`일 때 starter, 규모 `2|3`과 지출 `s2|s3|s4` 조합에 따른 core/near로 동일하다. JP 문구도 각각 공공·입찰, 대규모 전담조직, 도입 초기 휴리스틱, 코어 조건 일치, 일부 조건 일치라는 KR 의미를 보존한다.
2. **주장 2 — CONFIRMED.** 실제 총점은 양쪽 모두 `Math.round(sum/40*100)`이다(KR `:1373-1374`, JP `:1075-1076`). 한 축만 `x.s`에서 5로 올릴 때 총점 변화는 `(5-x.s)/40*100`이므로 코드의 `Math.round((5-x.s)/40*100)`과 일치한다(KR `:1592`, JP `:1295`). 표시 문구는 KR “다른 축 불변 가정”, JP “他の軸は不変と仮定”을 명시하며 실제 폭이 나머지 답변에 따라 달라진다는 한계도 포함한다.
3. **주장 3 — CONFIRMED.** `python scripts/roi_contract_check.py`는 23건 통과·위반 0으로 C1 동기화를 확인했다. SHA-256은 KR demo/deploy 쌍이 동일하고 JP demo/deploy 쌍도 동일했다. KR·JP 모두 동일 개선폭 수식과 불변 가정 라벨을 포함한다.

브라우저 런타임 검증:

- Chrome headless에서 원본의 임시 복사본에 답변 `[0,2,2,3.5,3.5,5,5,5]`와 동일 컨텍스트(`IT_NET`, size 2, AWS direct, spend s2)를 넣고 양쪽 `diagnose()`를 실제 호출했다.
- KR: 예외 없음, 총점 65%, Top3 3건, 개선폭 `+13,+8,+8%p`.
- JP: 예외 없음, 총점 65%, Top3 3건, 개선폭 `+13,+8,+8%p`.
- 재계산: 합계 26/40=65%; `0→5`는 12.5%p를 반올림해 13, `2→5`는 7.5%p를 반올림해 8. 양 언어 렌더와 일치했다.
- JP는 `renderJourney()`에서 `icpFit()` 호출을 포함한 전체 `diagnose()` 경로를 ReferenceError 없이 완료했다.

## 판정

verdict: PASS

근거(파일:라인 인용):

- KR `icpFit()`: `demo/ai_roi_diagnosis_kr.html:951-964`
- JP `icpFit()`: `demo/ai_roi_diagnosis_jp.html:769-780`
- 총점: KR `:1373-1374`, JP `:1075-1076`
- 개선폭·한계 라벨: KR `:1589-1596`, JP `:1293-1300`
- 미러: KR 및 JP 각각 demo/deploy SHA-256 동일, `roi_contract_check.py` C1 통과
- 런타임: 동일 입력으로 KR·JP 모두 `{ok:true, todoCount:3}`, 개선폭 `13,8,8`

## 변경

- `_results/codex_jp_bugfix_delta_results.md`에 정적 구조 비교, 수학 재계산, 미러 해시 및 실제 브라우저 실행 결과를 기록했다.
- 데모 원문은 변경하지 않았다.
- 원장 검증 exit 0 확인 후 `codex_tasks/pending.json`의 대상 태스크를 `closed / accepted`로 갱신한다.
