/**
 * AI-Scan 1:1 인터뷰 기록 폼 (인터뷰어용·Google Form)
 * ------------------------------------------------------------------
 * 공개 피드백 폼(create_feedback_forms.gs)과 별개. 인터뷰어가 1:1 중 화면에서
 * 객관식을 "선택"하면 응답 시트에 "자동 반영"되고, 시트에서 필터/정렬 가능.
 *
 * 필터(분기): B1에서 「그런 고민 없음(대상 아님)」 선택 시 → 즉시 종료(SUBMIT)로
 *             비대상 조기 필터링. 그 외는 B2~클로징 진행.
 *
 * 실행: script.google.com → 붙여넣기 → createInterviewForm 실행 → 권한 승인 →
 *       로그에 [응답 시트]·[편집 URL]·[응답(입력) URL] 출력.
 * 사용: 인터뷰마다 응답 URL 열어 선택·기입 → 제출(1인 1응답). 시트에서
 *       「유효 창출 신호=Y」·「B1=자주·강함」 등으로 필터.
 * PII 0: 기업명/개인명 미수집(직무·업종·규모밴드만). 통화=만엔(JP 제시는 ¥ 환산).
 */

function createInterviewForm() {
  var ss = SpreadsheetApp.create('AI-Scan 1:1 인터뷰 응답 (자동 집계)');
  var form = FormApp.create('AI-Scan 1:1 인터뷰 기록 (인터뷰어용)');
  form.setDescription(
    '인터뷰마다 1회 제출 · 객관식 선택=자동 집계 · PII 0(직무/업종/규모밴드만·기업명/개인명 미기재) · ' +
    '원칙: 팔지 말고 「산다」는 증거·유도 금지·침묵 3초 허용'
  );
  try { form.setCollectEmail(false); } catch (e) {}
  try { form.setLimitOneResponsePerUser(false); } catch (e) {}
  try { form.setProgressBar(true); } catch (e) {}

  // ── 페이지1: 식별·속성·B1(필터) ──
  form.addMultipleChoiceItem().setTitle('채널').setChoiceValues(['콜드(초면)', '웜(지인)']).setRequired(true);
  form.addTextItem().setTitle('업종').setRequired(true);
  form.addMultipleChoiceItem().setTitle('규모밴드')
    .setChoiceValues(['~10명', '11~50', '51~300', '301~1000', '1000명+']).setRequired(true);
  form.addMultipleChoiceItem().setTitle('직무')
    .setChoiceValues(['경영/임원', 'IT·인프라', '재무·FinOps', 'AI 컨설팅·교육', '기타']).setRequired(true);

  var b1 = form.addMultipleChoiceItem();            // 네비게이션은 뒤에서 설정
  form.addParagraphTextItem().setTitle('B1 근거(주관식) — 어떻게 판단/최근 순간/빈도');

  // ── 페이지2: 진단 블록 (B2~클로징) ──
  var page2 = form.addPageBreakItem().setTitle('진단 블록 (B2 ~ 클로징)');

  form.addMultipleChoiceItem().setTitle('B2. 현 대안의 고통')
    .setChoiceValues(['불편 없음', '있지만 감내', '틀린 결정까지 유발']).setRequired(false);
  form.addParagraphTextItem().setTitle('B2 예시(주관식)');

  form.addMultipleChoiceItem().setTitle('B3. 가치 = 결정 변경')
    .setChoiceValues(['안 바뀜', '일부 바뀜', '명확히 바뀜']).setRequired(false);
  form.addParagraphTextItem().setTitle('B3 바뀌는 결정(주관식)');

  form.addMultipleChoiceItem().setTitle('B4. 지불 의향')
    .setChoiceValues(['무료만', '조건부', '유상 의향']).setRequired(false);
  form.addMultipleChoiceItem().setTitle('B4. 수용 상한(월)')
    .setChoiceValues(['무료', '~3만엔', '3~8만엔', '8~15만엔', '15만엔 이상']).setRequired(false);
  form.addTextItem().setTitle('B4 승인자·예산 항목(주관식)');

  form.addMultipleChoiceItem().setTitle('B5. 본업 분리')
    .setChoiceValues(['본업과 분리 성립', '본업에 딸림']).setRequired(false);
  form.addMultipleChoiceItem().setTitle('B5. 구매 이유')
    .setChoiceValues(['데이터 자체 가치', '후속 구축 기대']).setRequired(false);

  form.addMultipleChoiceItem().setTitle('클로징: 상태')
    .setChoiceValues(['폼만', '1:1 완료', '유상 PoC', 'LOI', '거절']).setRequired(false);
  form.addMultipleChoiceItem().setTitle('협업 관심').setChoiceValues(['Y', 'N']).setRequired(false);
  form.addMultipleChoiceItem().setTitle('인용 동의').setChoiceValues(['Y', 'N']).setRequired(false);
  form.addParagraphTextItem().setTitle('약점·핵심 인용(주관식)');

  form.addMultipleChoiceItem()
    .setTitle('★ 유효 창출 신호 — B4 「유상 의향」 & B5 「본업 분리 성립」 & 「데이터 자체 가치」 셋 다?')
    .setChoiceValues(['Y (게이트 카운트)', 'N']).setRequired(false);

  // ── B1 네비게이션(필터): 대상 아님 → 즉시 종료 / 그 외 → 페이지2 ──
  b1.setTitle('B1. 문제 실재 — AI 운영비 동종 대비 어떻게 판단? / 최근 순간? / 빈도?')
    .setHelpText('필터: 「그런 고민 없음」 선택 시 대상 아님으로 즉시 종료됩니다.')
    .setChoices([
      b1.createChoice('그런 고민 없음(대상 아님)', FormApp.PageNavigationType.SUBMIT),
      b1.createChoice('가끔·약함', page2),
      b1.createChoice('자주·강함', page2)
    ]).setRequired(true);

  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  Logger.log('=== 1:1 인터뷰 폼 생성 완료 ===');
  Logger.log('[응답 시트(필터/정렬)] ' + ss.getUrl());
  Logger.log('[폼 편집] ' + form.getEditUrl());
  Logger.log('[폼 응답(인터뷰 중 입력)] ' + form.getPublishedUrl());
  Logger.log('※ 인터뷰마다 응답 URL로 선택·기입→제출. 시트에서 「유효 창출 신호=Y」 등 필터.');
}
