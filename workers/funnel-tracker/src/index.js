/**
 * AI-Scan 무료 진단 퍼널 계측 수신기 (2026-08-16, Cloudflare Workers 버전)
 * GAS가 조직 정책(익명 웹앱 접근 금지)에 막혀 전환. demo/ai_roi_diagnosis_{kr,jp}.html 의
 * TRACK_URL fetch(POST) 수신 전용. PII 0 — 클라이언트는 enum/band/session_id(무작위)만 보낸다.
 *
 * Phase 0(현재 커밋): 배포 가능 여부 자체를 먼저 확인하는 최소 probe.
 * D1 바인딩이 있으면 events 테이블에 기록, 없으면 무해하게 'ok'만 반환(0원·비차단 원칙).
 */
export default {
  async fetch(request, env) {
    if (request.method !== 'POST') {
      return new Response('AI-Scan funnel tracker — POST only', { status: 200 });
    }
    try {
      const body = await request.json();
      const type = body.type || 'unknown';
      const p = body.payload || {};
      const stepOrMetric = p.step || (p.total_pct !== undefined ? ('score:' + p.total_pct) : (p.kind || ''));
      if (env.FUNNEL_DB) {
        await env.FUNNEL_DB
          .prepare('INSERT INTO events (ts, type, src, step_or_metric, session_id, payload_json) VALUES (?, ?, ?, ?, ?, ?)')
          .bind(Date.now(), type, p.src || '', stepOrMetric, p.session_id || p.id || '', JSON.stringify(p))
          .run();
      }
    } catch (err) {
      // 텔레메트리 실패가 클라이언트에 영향을 주면 안 된다 — 흡수만 하고 200 반환.
    }
    return new Response('ok', { status: 200 });
  },
};
