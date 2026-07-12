/**
 * AI-Scan 1:1 인터뷰 기록 카드 (Google Docs 템플릿) 생성
 * ------------------------------------------------------------------
 * 실행: script.google.com에 붙여넣기 → createInterviewCardDoc 실행 →
 *       권한 승인 → 로그(Ctrl+Enter)에 Doc URL 출력
 * 사용: 폼에서 「더 이야기」(Q6) 응답자와 10~15분 1:1 시,
 *       [파일 > 사본 만들기]로 인터뷰마다 복제 → 화면 보며 A칸 기입 →
 *       코드(0/1/2·Y/N)만 응답 시트 집계 행으로 옮김.
 * 정직/PII 0: 기업명·개인명 미기재(직무·업종·규모밴드만)·연락처 X.
 * 통화: 가격 밴드=만엔 표기(KR). JP 상대 실제 제시는 ¥ 환산(1엔≈9.5원).
 */

function createInterviewCardDoc() {
  var doc = DocumentApp.create('AI-Scan 1:1 인터뷰 기록 카드 (템플릿)');
  var body = doc.getBody();

  body.appendParagraph('AI-Scan · 1:1 인터뷰 기록 카드')
    .setHeading(DocumentApp.ParagraphHeading.HEADING1);
  body.appendParagraph(
    '※ 인터뷰마다 [파일 > 사본 만들기]로 복제해 사용 · 10~15분 · ' +
    'PII 0(기업명/개인명 미기재·직무/업종/규모밴드만) · ' +
    '원칙: 팔지 말고 「산다」는 증거를 찾기·유도 금지·침묵 3초 허용'
  ).setFontSize(9).setForegroundColor('#64748b');

  // 항목별 Q/A/코드 테이블
  var rows = [
    ['항목', '질문 (Q) — 화면 보며 진행', '응답 (A) / 코드'],
    ['식별', '#___ · 날짜___ · 채널(콜드/웜) · 기록 동의(Y/N)', ''],
    ['속성', '업종___ · 규모밴드___ · 직무___', ''],
    ['0 오프닝', '「팔러 온 게 아니라 배우러 왔습니다·솔직한 비판이 목적」·메모 동의', '(라포)'],
    ['B1 문제 실재', 'AI 운영비가 동종 대비 정상인지 지금 어떻게 판단? / 최근 필요했던 순간? / 얼마나 자주?', '0 · 1 · 2   (0=대상 아님)'],
    ['B2 대안 고통', '지금 방법(감·벤더 문의·내부 추정)의 한계? / 그걸로 틀린 결정 한 적?', '0 · 1 · 2'],
    ['B3 결정 변경', '분기 벤치(동종 위치+낭비 상위)를 받으면 어떤 결정이 실제 달라지나? / 지금은 뭘 근거로?', 'Y · 부분 · N   (N=가치 없음)'],
    ['B4 지불·가격', '유상 의향? / 월 하3·중8·상15만엔 순차 반응? / 구매 승인자·예산 항목?', '지불 Y/N · 상한 ___만엔 · 승인자___ · 예산항목___'],
    ['B5 분리(리드젠 반박)', 'AWS 구축·리셀과 무관하게 성립? / 데이터 자체 가치로? 아니면 후속 구축 기대?', '본업분리 Y/N · 구매이유=데이터자체 Y/N'],
    ['6 클로징', '가장 약한 점 하나 더? / 관심 있으면 고도화 후 협업 방향·전 단계로 유상 PoC·LOI 의향? / 익명 인용 동의?', '상태(폼만/1:1/PoC/LOI) · 협업 Y/N · 인용 Y/N'],
    ['핵심 인용', '기억에 남는 한마디(원문·짧게)', ''],
    ['★ 유효 창출 신호', 'B4 지불 Y  그리고  B5 본업분리 Y  그리고  데이터자체 Y  — 모두 충족?', 'Y → 존재증명 게이트 카운트 / N']
  ];

  var table = body.appendTable(rows);

  // 헤더행 스타일
  var header = table.getRow(0);
  for (var c = 0; c < header.getNumCells(); c++) {
    var cell = header.getCell(c);
    cell.setBackgroundColor('#e6f4f2');
    cell.editAsText().setBold(true).setForegroundColor('#0c7b6e');
  }
  // 유효 신호 행 강조(마지막 행)
  var lastRow = table.getRow(table.getNumRows() - 1);
  for (var k = 0; k < lastRow.getNumCells(); k++) {
    lastRow.getCell(k).setBackgroundColor('#fef9e6');
  }

  body.appendParagraph('').setFontSize(6);
  body.appendParagraph(
    '집계 연동: 위 코드(0/1/2·Y/N·상한가)만 응답 시트의 집계 행으로 옮김 → ' +
    '비관계사에서 「유효 창출 신호」 2곳+ = 존재 증명 게이트 통과(販促·moat·N=0 3반론 동시 반박). ' +
    '상세=deliverables/2026-07-12_아웃리치_실행런북·2026-07-11_beachhead_유상PoC.'
  ).setFontSize(8).setForegroundColor('#64748b');

  Logger.log('[인터뷰 카드 Doc] ' + doc.getUrl());
  Logger.log('※ 이 URL을 원본 템플릿으로 두고, 인터뷰마다 [사본 만들기]로 복제 사용');
}
