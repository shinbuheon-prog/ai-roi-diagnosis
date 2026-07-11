/**
 * AI-Scan 아웃리치 피드백 폼 자동 생성 (KR/JP)
 * ------------------------------------------------------------------
 * 실행 방법 (택1):
 *  (A) 빠름 — script.google.com → 새 프로젝트 → 본 코드 붙여넣기 →
 *      함수 createAllForms 선택 → 실행 → 권한 승인 1회 → 로그에 URL 출력
 *  (B) 버전관리 — clasp push 후 웹에서 createAllForms 실행
 *
 * 산출물:
 *  - 응답 수집 스프레드시트 1개 (KR/JP 응답이 탭으로 누적 = 개선 루프 Sheet)
 *  - KR 폼 · JP 폼 (각 편집/공개 URL은 실행 로그에 출력)
 *
 * 정직성/PII 0:
 *  - 이메일 미수집(setCollectEmail(false)) · 로그인 불요(익명·setRequireLogin(false))
 *  - 배경설명은 폼에 안 넣음(아웃리치 메시지가 나름) · 폼=경량 5문항
 *  - 상세 가격/WTP는 폼 아님(1:1 인터뷰) → 폼은 '관심 여부'만
 * (Workspace 정책상 익명/이메일 설정이 막히면 try/catch로 건너뛰고 계속)
 */

function createAllForms() {
  var ss = SpreadsheetApp.create('AI-Scan 피드백 회수 (KR/JP)');
  var kr = createKrForm_(ss.getId());
  var jp = createJpForm_(ss.getId());

  Logger.log('=== 생성 완료 ===');
  Logger.log('[응답 시트]   ' + ss.getUrl());
  Logger.log('[KR 폼 편집]  ' + kr.getEditUrl());
  Logger.log('[KR 폼 공개]  ' + kr.getPublishedUrl());
  Logger.log('[JP 폼 편집]  ' + jp.getEditUrl());
  Logger.log('[JP 폼 공개]  ' + jp.getPublishedUrl());
  Logger.log('※ 공개 URL을 아웃리치 메시지/원페이저의 [폼 링크] 자리에 삽입');
}

/** 폼 공통 안전 설정(정책상 막히면 건너뜀) */
function applyPrivacy_(f) {
  try { f.setCollectEmail(false); } catch (e) { Logger.log('setCollectEmail 스킵: ' + e); }
  try { f.setRequireLogin(false); } catch (e) { Logger.log('setRequireLogin 스킵(Workspace 정책일 수 있음): ' + e); }
  try { f.setLimitOneResponsePerUser(false); } catch (e) {}
  try { f.setProgressBar(true); } catch (e) {}
  try { f.setAllowResponseEdits(false); } catch (e) {}
}

function createKrForm_(ssId) {
  var f = FormApp.create('AI-Scan 데모 피드백 (5분·익명 가능)');
  f.setDescription(
    'AI 도입 후 「운영비·거버넌스」를 30초에 진단하는 도구입니다.\n' +
    '먼저 데모를 30초 체험하신 뒤 답해 주세요 → https://ai-scan-402.pages.dev/ai_roi_diagnosis_kr\n' +
    '비판적인 의견일수록 가장 도움이 됩니다.'
  );
  applyPrivacy_(f);

  f.addMultipleChoiceItem()
    .setTitle('어떤 업무를 하십니까?')
    .setChoiceValues(['경영/임원', 'IT·인프라', '재무·FinOps', 'AI 컨설팅·교육', '기타'])
    .setRequired(true);

  f.addScaleItem()
    .setTitle('이 진단이 실제 현장 문제를 겨냥한다고 느끼셨나요?')
    .setBounds(1, 5).setLabels('전혀', '매우 그렇다')
    .setRequired(true);

  f.addParagraphTextItem()
    .setTitle('가장 약하거나 의심스러운 점을 하나만 짚어 주세요.')
    .setRequired(true);

  f.addMultipleChoiceItem()
    .setTitle('이런 리포트가 유상이라면 관심이 있으실까요?')
    .setHelpText('※ 관심 청취 목적입니다(지금 판매/계약 아님). 상세는 개별 대화로.')
    .setChoiceValues(['관심 있다', '조건에 따라', '없다'])
    .setRequired(false);

  f.addMultipleChoiceItem()
    .setTitle('관심 있으시다면, 이 리포트에 지불이 합당하다고 느끼는 월 금액대는?')
    .setHelpText('※ 가격 감각 참고용 조사입니다(지금 판매 아님). 관심 있으신 경우에만.')
    .setChoiceValues(['무료만', '~30만원', '30~80만원', '80~150만원', '150만원 이상'])
    .setRequired(false);

  f.addMultipleChoiceItem()
    .setTitle('괜찮으시면, 다음 중 어디에 가까우신가요?')
    .setHelpText('※ 더 이야기 원하시면 받으신 메일에 회신 주세요(폼은 익명이라 따로 연락드릴 수 없습니다).')
    .setChoiceValues(['더 자세히 이야기 나누고 싶다', '고도화되면 다시 보고 싶다', '의견만 남긴다'])
    .setRequired(false);

  f.addParagraphTextItem()
    .setTitle('개선 아이디어나 하고 싶은 말이 있으면 자유롭게.')
    .setRequired(false);

  f.setDestination(FormApp.DestinationType.SPREADSHEET, ssId);
  return f;
}

function createJpForm_(ssId) {
  var f = FormApp.create('AI-Scan デモ・フィードバック（5分・匿名可）');
  f.setDescription(
    'AI導入後の「運用コスト・ガバナンス」を30秒で診断するツールです。\n' +
    'まずデモを30秒ご体験のうえご回答ください → https://ai-scan-402.pages.dev/ai_roi_diagnosis_jp\n' +
    '批判的なご意見ほど参考になります。'
  );
  applyPrivacy_(f);

  f.addMultipleChoiceItem()
    .setTitle('どのような業務をされていますか？')
    .setChoiceValues(['経営/役員', 'IT・インフラ', '財務・FinOps', 'AIコンサル・教育', 'その他'])
    .setRequired(true);

  f.addScaleItem()
    .setTitle('この診断は現場の実問題を捉えていると感じましたか？')
    .setBounds(1, 5).setLabels('全くない', '非常にそう思う')
    .setRequired(true);

  f.addParagraphTextItem()
    .setTitle('最も弱い・疑わしい点を一つだけ指摘してください。')
    .setRequired(true);

  f.addMultipleChoiceItem()
    .setTitle('このレポートが有償なら関心はありますか？')
    .setHelpText('※ 関心のヒアリング目的です（今の販売/契約ではありません）。詳細は個別に。')
    .setChoiceValues(['関心あり', '条件次第', 'なし'])
    .setRequired(false);

  f.addMultipleChoiceItem()
    .setTitle('ご関心がある場合、このレポートに妥当と感じる月額帯は？')
    .setHelpText('※ 価格感覚の参考調査です（今の販売ではありません）。ご関心のある場合のみ。')
    .setChoiceValues(['無料のみ', '～3万円', '3～8万円', '8～15万円', '15万円以上'])
    .setRequired(false);

  f.addMultipleChoiceItem()
    .setTitle('よろしければ、次のどれに近いですか？')
    .setHelpText('※ さらにお話しをご希望の場合は受信メールにご返信ください（フォームは匿名のため個別にご連絡できません）。')
    .setChoiceValues(['もっと詳しく話したい', '高度化されたら再度見たい', '意見のみ'])
    .setRequired(false);

  f.addParagraphTextItem()
    .setTitle('改善アイデアやご意見があれば自由に。')
    .setRequired(false);

  f.setDestination(FormApp.DestinationType.SPREADSHEET, ssId);
  return f;
}
