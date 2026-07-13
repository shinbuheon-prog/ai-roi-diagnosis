/**
 * AI-Scan 1:1 인터뷰 기록 폼 (인터뷰어용·KR/JP·Google Form)
 * ------------------------------------------------------------------
 * 공개 피드백 폼(create_feedback_forms.gs)과 별개. 인터뷰어가 1:1 중 화면에서
 * 객관식을 "선택"하면 응답 시트에 "자동 반영"·시트에서 필터/정렬로 게이트 카운트.
 * 질문 제목 = 인터뷰어가 그대로 읽는 문장. 객관식 = 뜻이 드러나는 라벨(코드 해독 X).
 *
 * 필터(분기): B1에서 「거의 없음(대상 아님)」 → 즉시 종료(비대상 조기 필터).
 * 실행: script.google.com → 붙여넣기 → createAllInterviewForms 실행 → 권한 승인 →
 *       로그에 [응답 시트]·KR/JP [편집]·[응답 입력] URL.
 * 통화: KR=원화 / JP=¥. PII 0(직무·업종·규모밴드만·기업명/개인명 미수집).
 */

function createAllInterviewForms() {
  var ss = SpreadsheetApp.create('AI-Scan 1:1 인터뷰 응답 (KR/JP·자동 집계)');
  var kr = createKrInterviewForm_(ss.getId());
  var jp = createJpInterviewForm_(ss.getId());

  Logger.log('=== 1:1 인터뷰 폼(KR/JP) 생성 완료 ===');
  Logger.log('[응답 시트(필터/정렬)] ' + ss.getUrl());
  Logger.log('[KR 편집] ' + kr.getEditUrl());
  Logger.log('[KR 응답(입력)] ' + kr.getPublishedUrl());
  Logger.log('[JP 편집] ' + jp.getEditUrl());
  Logger.log('[JP 응답(입력)] ' + jp.getPublishedUrl());
  Logger.log('※ 인터뷰마다 해당 언어 응답 URL로 선택·기입→제출. 「유효 창출 신호=예」로 시트 필터=게이트 카운트.');
}

function privacy_(f) {
  try { f.setCollectEmail(false); } catch (e) {}
  try { f.setLimitOneResponsePerUser(false); } catch (e) {}
  try { f.setProgressBar(true); } catch (e) {}
}

/* ===================== 한국어 ===================== */
function createKrInterviewForm_(ssId) {
  var f = FormApp.create('AI-Scan 1:1 인터뷰 기록 — 한국어 (인터뷰어용)');
  f.setDescription('인터뷰마다 1회 제출 · 객관식 선택=자동 집계 · PII 0(직무/업종/규모밴드만) · 원칙: 팔지 말고 「산다」는 증거·유도 금지·침묵 3초');
  privacy_(f);

  // 페이지1: 식별·속성·B1(필터)
  f.addMultipleChoiceItem().setTitle('채널').setChoiceValues(['콜드(초면)', '웜(지인)']).setRequired(true);
  f.addTextItem().setTitle('업종').setRequired(true);
  f.addMultipleChoiceItem().setTitle('규모(임직원 수)')
    .setChoiceValues(['~10명', '11~50명', '51~300명', '301~1000명', '1000명+']).setRequired(true);
  f.addMultipleChoiceItem().setTitle('응답자 직무')
    .setChoiceValues(['경영/임원', 'IT·인프라', '재무·FinOps', 'AI 컨설팅·교육', '기타']).setRequired(true);

  var b1 = f.addMultipleChoiceItem();
  f.addParagraphTextItem().setTitle('B1 근거 — 지금의 판단 방법·최근 계기 (주관식)');

  var page2 = f.addPageBreakItem().setTitle('진단 (B2 ~ 다음 단계)');

  f.addMultipleChoiceItem()
    .setTitle('B2. 「지금 방식(감·벤더 문의·내부 추정)의 한계는? 그로 인해 틀린 결정을 한 적은?」')
    .setChoiceValues(['특별한 불편 없음', '불편하지만 감내', '실제로 틀린 결정까지 유발']).setRequired(false);
  f.addParagraphTextItem().setTitle('B2 예시 — 틀린 결정·낭비 사례 (주관식)');

  f.addMultipleChoiceItem()
    .setTitle('B3. 「동종 대비 위치 + 낭비 상위 유형을 분기마다 받으면, 어떤 결정이 실제로 달라지나요?」')
    .setChoiceValues(['달라질 것 없음', '일부 참고', '명확히 달라짐']).setRequired(false);
  f.addParagraphTextItem().setTitle('B3 어떤 결정이 달라지나 (주관식)');

  f.addMultipleChoiceItem()
    .setTitle('B4. 「이 벤치 리포트를 유상으로 쓰실 의향이 있나요?」')
    .setChoiceValues(['무료면 쓴다(유상 X)', '조건에 따라', '유상이라도 쓸 의향']).setRequired(false);
  f.addMultipleChoiceItem()
    .setTitle('B4-1. 업종 벤치 리포트(분기 1회) — 「분기 회당 얼마까지 합당한가요?」')
    .setChoiceValues(['무료만', '~30만원', '30~80만원', '80~150만원', '150만원 이상']).setRequired(false);
  f.addMultipleChoiceItem()
    .setTitle('B4-2. 상시 거버넌스(월 구독) — 「월 얼마까지 합당한가요?」')
    .setChoiceValues(['무료만', '~30만원', '30~80만원', '80~150만원', '150만원 이상']).setRequired(false);
  f.addMultipleChoiceItem()
    .setTitle('B4. 예산 출처 — 「어느 예산에서 집행되나요?」')
    .setChoiceValues(['IT·인프라 예산', '부서 운영비', '신규·혁신 예산', '아직 없음·미정']).setRequired(false);
  f.addTextItem().setTitle('B4. 결재선 — 「누구 승인까지 필요한가요?」 (예: 팀장 / 임원 / 대표)');

  f.addMultipleChoiceItem()
    .setTitle('B5. 「이 구매가 AWS 구축·리셀 계약과 무관하게, 리포트만으로도 성립하나요?」')
    .setChoiceValues(['네, 리포트만으로 독립 구매', '아니오, 구축 계약과 함께여야']).setRequired(false);
  f.addMultipleChoiceItem()
    .setTitle('B5. 「데이터·리포트 자체가 목적인가요, 후속 구축을 기대해서인가요?」')
    .setChoiceValues(['데이터·리포트 자체가 목적', '후속 구축을 기대']).setRequired(false);

  f.addMultipleChoiceItem()
    .setTitle('다음 단계 — 이 인터뷰의 결과 (하나)')
    .setChoiceValues(['관심 없음(종료)', '고도화되면 재접촉 희망', '무상 베타·파일럿 참여 의향', '유상 PoC 논의 의향']).setRequired(false);
  f.addMultipleChoiceItem().setTitle('고도화 후 협업 의향').setChoiceValues(['있음', '없음', '미정']).setRequired(false);
  f.addMultipleChoiceItem().setTitle('발언 인용 동의 (익명 처리 후 문구 인용 시·집계 통계는 동의 불요)').setChoiceValues(['동의', '비동의']).setRequired(false);
  f.addParagraphTextItem().setTitle('약점·핵심 인용 — 가장 약한 점·기억에 남는 말 (주관식)');

  f.addMultipleChoiceItem()
    .setTitle('★ 유효 창출 신호 (인터뷰어 판정)')
    .setHelpText('「유상 의향」 + 「리포트만으로 독립 구매」 + 「데이터 자체가 목적」 — 셋 다인가?')
    .setChoiceValues(['예 (게이트 카운트)', '아니오']).setRequired(false);

  b1.setTitle('B1. 「AI 운영비가 동종 대비 정상인지, 지금 어떻게 판단하시나요?」 (최근 필요했던 순간·빈도도 확인)')
    .setHelpText('필터: 「거의 없음」 선택 시 대상 아님으로 즉시 종료됩니다.')
    .setChoices([
      b1.createChoice('거의 없음(대상 아님)', FormApp.PageNavigationType.SUBMIT),
      b1.createChoice('가끔·약하게', page2),
      b1.createChoice('자주·강하게', page2)
    ]).setRequired(true);

  f.setDestination(FormApp.DestinationType.SPREADSHEET, ssId);
  return f;
}

/* ===================== 日本語 ===================== */
function createJpInterviewForm_(ssId) {
  var f = FormApp.create('AI-Scan 1:1 インタビュー記録 — 日本語 (インタビュアー用)');
  f.setDescription('インタビューごとに1回送信 · 選択式=自動集計 · PII 0(職務/業種/規模帯のみ) · 原則: 売らずに「買う」証拠を探す・誘導禁止・沈黙3秒');
  privacy_(f);

  f.addMultipleChoiceItem().setTitle('チャネル').setChoiceValues(['コールド(初対面)', 'ウォーム(面識あり)']).setRequired(true);
  f.addTextItem().setTitle('業種').setRequired(true);
  f.addMultipleChoiceItem().setTitle('規模(従業員数)')
    .setChoiceValues(['～10名', '11～50名', '51～300名', '301～1000名', '1000名+']).setRequired(true);
  f.addMultipleChoiceItem().setTitle('回答者の職務')
    .setChoiceValues(['経営/役員', 'IT・インフラ', '財務・FinOps', 'AIコンサル・教育', 'その他']).setRequired(true);

  var b1 = f.addMultipleChoiceItem();
  f.addParagraphTextItem().setTitle('B1 根拠 — 今の判断方法・直近のきっかけ (自由記述)');

  var page2 = f.addPageBreakItem().setTitle('診断 (B2 ～ 次のステップ)');

  f.addMultipleChoiceItem()
    .setTitle('B2. 「今の方法(勘・ベンダー問い合わせ・社内推定)の限界は? それで誤った判断をしたことは?」')
    .setChoiceValues(['特に不便なし', '不便だが我慢', '実際に誤判断まで誘発']).setRequired(false);
  f.addParagraphTextItem().setTitle('B2 例 — 誤判断・無駄の事例 (自由記述)');

  f.addMultipleChoiceItem()
    .setTitle('B3. 「同業比の位置 + 無駄の上位類型を四半期ごとに受け取れたら、どの判断が実際に変わりますか?」')
    .setChoiceValues(['変わらない', '一部参考', '明確に変わる']).setRequired(false);
  f.addParagraphTextItem().setTitle('B3 どの判断が変わるか (自由記述)');

  f.addMultipleChoiceItem()
    .setTitle('B4. 「このベンチレポートを有償で使う意向はありますか?」')
    .setChoiceValues(['無料なら使う(有償×)', '条件次第', '有償でも使う意向']).setRequired(false);
  f.addMultipleChoiceItem()
    .setTitle('B4-1. 業種ベンチレポート(四半期1回) — 「1回あたりいくらまで妥当ですか?」')
    .setChoiceValues(['無料のみ', '～3万円', '3～8万円', '8～15万円', '15万円以上']).setRequired(false);
  f.addMultipleChoiceItem()
    .setTitle('B4-2. 常時ガバナンス(月額) — 「月いくらまで妥当ですか?」')
    .setChoiceValues(['無料のみ', '～3万円', '3～8万円', '8～15万円', '15万円以上']).setRequired(false);
  f.addMultipleChoiceItem()
    .setTitle('B4. 予算の出所 — 「どの予算から執行されますか?」')
    .setChoiceValues(['IT・インフラ予算', '部門運営費', '新規・革新予算', 'まだない・未定']).setRequired(false);
  f.addTextItem().setTitle('B4. 決裁ライン — 「どこまでの承認が必要ですか?」 (例: 課長 / 役員 / 代表)');

  f.addMultipleChoiceItem()
    .setTitle('B5. 「この購入がAWS構築・再販契約と無関係に、レポート単体で成立しますか?」')
    .setChoiceValues(['はい、レポート単体で独立購入', 'いいえ、構築契約と一緒でないと']).setRequired(false);
  f.addMultipleChoiceItem()
    .setTitle('B5. 「データ・レポート自体が目的ですか、後続の構築を期待してですか?」')
    .setChoiceValues(['データ・レポート自体が目的', '後続構築を期待']).setRequired(false);

  f.addMultipleChoiceItem()
    .setTitle('次のステップ — 本インタビューの結果 (一つ)')
    .setChoiceValues(['関心なし(終了)', '高度化後に再接触希望', '無償ベータ・パイロット参加の意向', '有償PoC協議の意向']).setRequired(false);
  f.addMultipleChoiceItem().setTitle('高度化後の協業意向').setChoiceValues(['あり', 'なし', '未定']).setRequired(false);
  f.addMultipleChoiceItem().setTitle('発言引用の同意 (匿名化のうえ文言引用する場合・集計統計は同意不要)').setChoiceValues(['同意', '非同意']).setRequired(false);
  f.addParagraphTextItem().setTitle('弱点・キー引用 — 最も弱い点・印象的な発言 (自由記述)');

  f.addMultipleChoiceItem()
    .setTitle('★ 有効な創出シグナル (インタビュアー判定)')
    .setHelpText('「有償意向」 + 「レポート単体で独立購入」 + 「データ自体が目的」 — 3つ揃ったか?')
    .setChoiceValues(['はい (ゲートカウント)', 'いいえ']).setRequired(false);

  b1.setTitle('B1. 「AI運用コストが同業比で妥当か、今どう判断していますか?」 (最近必要だった場面・頻度も)')
    .setHelpText('フィルタ: 「ほぼない」選択時は対象外として即終了します。')
    .setChoices([
      b1.createChoice('ほぼない(対象外)', FormApp.PageNavigationType.SUBMIT),
      b1.createChoice('たまに・弱く', page2),
      b1.createChoice('頻繁に・強く', page2)
    ]).setRequired(true);

  f.setDestination(FormApp.DestinationType.SPREADSHEET, ssId);
  return f;
}
