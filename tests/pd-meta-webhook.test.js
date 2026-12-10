// Run: node --test tests/pd-meta-webhook.test.js
// No network: https.request is replaced with a fake that records Pipedrive
// and Meta calls and answers them from in-memory fixtures.
const test = require('node:test');
const assert = require('node:assert');
const https = require('https');
const { EventEmitter } = require('events');

process.env.PIPEDRIVE_TOKEN = 'test';
process.env.META_CAPI_TOKEN = 'test';
delete process.env.META_TEST_EVENT_CODE;
delete process.env.PD_WEBHOOK_SECRET;

const handler = require('../api/pd-meta-webhook.js');
const { pdTimeToEventTime, eventIdFor } = handler._internal;

const SENT = '1089106fb5b00013626baad5c3a4dfafc4846bef';
const PERSON = { id: 7, first_name: 'A', email: [{ value: 'a@example.com' }] };

let calls;
let metaStatus;
function installFake() {
  calls = { meta: [], pdPut: [], pdGet: [] };
  metaStatus = 200;
  https.request = (urlOrOpts, opts, cb) => {
    const isMeta = typeof urlOrOpts === 'object' && urlOrOpts.hostname === 'graph.facebook.com';
    const method = isMeta ? 'POST' : opts.method;
    const callback = isMeta ? opts : cb;
    const req = new EventEmitter();
    let body = '';
    req.write = (d) => { body += d; };
    req.end = () => {
      const res = new EventEmitter();
      let out;
      if (isMeta) {
        calls.meta.push(JSON.parse(body));
        res.statusCode = metaStatus;
        out = metaStatus === 200 ? { events_received: 1 } : { error: { message: 'boom' } };
      } else if (method === 'GET') {
        calls.pdGet.push(urlOrOpts);
        out = { data: PERSON };
      } else {
        calls.pdPut.push({ url: urlOrOpts, body: body ? JSON.parse(body) : null });
        out = { success: true };
      }
      callback(res);
      res.emit('data', JSON.stringify(out));
      res.emit('end');
    };
    return req;
  };
}

async function run(current, previous) {
  const req = { method: 'POST', headers: {}, body: { meta: { object: 'deal' }, current, previous } };
  const res = { statusCode: 0, end(b) { this.body = JSON.parse(b); } };
  await handler(req, res);
  return res;
}

const nowPd = (offsetSec = 0) => new Date(Date.now() + offsetSec * 1000).toISOString().replace('T', ' ').slice(0, 19);
const sentNames = () => calls.meta.map((p) => p.data[0].event_name);

test.beforeEach(installFake);

test('won with value 0 holds Purchase and sends nothing', async () => {
  const res = await run({ id: 1338, status: 'won', value: 0, stage_id: 4, person_id: 7, won_time: nowPd() },
    { id: 1338, status: 'open', value: 0, stage_id: 4 });
  assert.equal(res.statusCode, 200);
  assert.equal(calls.meta.length, 0);
  assert.match(res.body.skipped, /Purchase held/);
  assert.equal(calls.pdPut.length, 0);
});

test('won with value missing holds Purchase', async () => {
  const res = await run({ id: 1, status: 'won', stage_id: 4, person_id: 7 }, { id: 1, status: 'open', stage_id: 4 });
  assert.equal(calls.meta.length, 0);
  assert.match(res.body.skipped, /Purchase held/);
});

test('won with value > 0 sends Purchase with event_id, won_time, and records it', async () => {
  const wonTime = nowPd(-3600);
  const res = await run({ id: 55, status: 'won', value: 12000, stage_id: 10, person_id: { value: 7 }, won_time: wonTime },
    { id: 55, status: 'open', value: 12000, stage_id: 10 });
  assert.equal(res.statusCode, 200);
  assert.deepEqual(sentNames(), ['Purchase']);
  const ev = calls.meta[0].data[0];
  assert.equal(ev.event_id, 'purchase-55');
  assert.equal(ev.custom_data.value, 12000);
  assert.equal(ev.custom_data.currency, 'USD');
  assert.equal(ev.event_time, Math.floor(Date.parse(wonTime.replace(' ', 'T') + 'Z') / 1000));
  assert.ok(ev.user_data.em[0].length === 64, 'email hashed');
  const rec = calls.pdPut.find((p) => p.body && p.body[SENT]);
  assert.equal(rec.body[SENT], 'Purchase');
});

test('value set after won sends Purchase once', async () => {
  const res = await run({ id: 9, status: 'won', value: 8000, stage_id: 10, person_id: 7, won_time: nowPd(-60) },
    { id: 9, status: 'won', value: 0, stage_id: 10 });
  assert.equal(res.statusCode, 200);
  assert.deepEqual(sentNames(), ['Purchase']);

  installFake();
  const again = await run({ id: 9, status: 'won', value: 9000, stage_id: 10, person_id: 7, [SENT]: 'Purchase' },
    { id: 9, status: 'won', value: 8000, stage_id: 10 });
  assert.equal(calls.meta.length, 0);
  assert.equal(again.statusCode, 200);
});

test('unrelated edit to a won deal without Purchase does not send', async () => {
  const res = await run({ id: 3, status: 'won', value: 5000, stage_id: 10, person_id: 7, title: 'x' },
    { id: 3, status: 'won', value: 5000, stage_id: 10, title: 'y' });
  assert.equal(calls.meta.length, 0);
  assert.equal(res.body.skipped, 'no trigger');
});

test('stage 10 and won in one update sends TermsAgreed then Purchase', async () => {
  const stageTime = nowPd(-120);
  const res = await run({ id: 77, status: 'won', value: 15000, stage_id: 10, person_id: 7, won_time: nowPd(-60), stage_change_time: stageTime },
    { id: 77, status: 'open', value: 15000, stage_id: 4 });
  assert.equal(res.statusCode, 200);
  assert.deepEqual(sentNames(), ['TermsAgreed', 'Purchase']);
  assert.equal(calls.meta[0].data[0].event_id, 'termsagreed-77');
  assert.equal(calls.meta[0].data[0].event_time, Math.floor(Date.parse(stageTime.replace(' ', 'T') + 'Z') / 1000));
  assert.equal(calls.meta[0].data[0].custom_data.value, 5000); // AGREED_VALUE fallback, person unscored
  const recs = calls.pdPut.filter((p) => p.body && p.body[SENT]).map((p) => p.body[SENT]);
  assert.deepEqual(recs, ['TermsAgreed', 'TermsAgreed,Purchase']);
});

test('stage 10 and won at $0 sends TermsAgreed and holds Purchase', async () => {
  const res = await run({ id: 78, status: 'won', value: 0, stage_id: 10, person_id: 7 },
    { id: 78, status: 'open', value: 0, stage_id: 4 });
  assert.deepEqual(sentNames(), ['TermsAgreed']);
  assert.match(res.body.held, /Purchase held/);
});

test('Meta failure returns 502 and does not record the event', async () => {
  metaStatus = 400;
  const res = await run({ id: 5, status: 'won', value: 100, stage_id: 10, person_id: 7 },
    { id: 5, status: 'open', value: 100, stage_id: 10 });
  assert.equal(res.statusCode, 502);
  assert.equal(calls.pdPut.filter((p) => p.body && p.body[SENT]).length, 0);
});

test('existing triggers keep working: Qualified, disqualified, frozen', async () => {
  await run({ id: 2, status: 'open', stage_id: 4, person_id: 7 }, { id: 2, status: 'open', stage_id: 3 });
  assert.deepEqual(sentNames(), ['QualifiedLead']);
  assert.equal(calls.meta[0].data[0].event_id, 'qualifiedlead-2');

  installFake();
  const OUT = 'b8d4eca216e7dd51d1110a9c2ff3c9ef63666bc4';
  await run({ id: 2, status: 'lost', stage_id: 4, person_id: 7, [OUT]: 40 }, { id: 2, status: 'open', stage_id: 4, [OUT]: null });
  assert.deepEqual(sentNames(), ['LeadDisqualified']);
  assert.equal(calls.meta[0].data[0].custom_data.value, 0);

  installFake();
  const r = await run({ id: 2, status: 'open', stage_id: 4, person_id: 7, [OUT]: 42 }, { id: 2, status: 'open', stage_id: 4, [OUT]: null });
  assert.equal(calls.meta.length, 0);
  assert.match(r.body.skipped, /frozen/);
});

test('pdTimeToEventTime parses v1 and ISO, rejects stale and future', () => {
  const now = Math.floor(Date.parse('2026-12-10T12:00:00Z') / 1000);
  assert.equal(pdTimeToEventTime('2026-12-10 11:00:00', now), now - 3600);
  assert.equal(pdTimeToEventTime('2026-12-10T11:00:00Z', now), now - 3600);
  assert.equal(pdTimeToEventTime('2026-11-01 11:00:00', now), null);
  assert.equal(pdTimeToEventTime('2026-12-11 11:00:00', now), null);
  assert.equal(pdTimeToEventTime(null, now), null);
  assert.equal(eventIdFor('LeadQualityScored', 7, 8), 'leadqualityscored-7-8');
  assert.equal(eventIdFor('LeadQualityScored', 7, 'High Score/A+'), 'leadqualityscored-7-high-score-a-');
});
