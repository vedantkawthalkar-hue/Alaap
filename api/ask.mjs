// Answers a question about the entries that the person's own device sends with it. The database only holds locked entries, so this
// service cannot fetch them itself. Nothing here is saved, and only error codes are logged.
import { think } from '../lib/think.mjs';

const DB = 'https://asboepbiwxxxxbpvwyxm.supabase.co', PUB = 'sb_publishable_V1fFzHM9KwcWyELF9YVv0g_odkAg1aM';
const ROOM = 18000; // letters of diary per question, so it fits the free plan's limit per minute
const seen = new Map();

const no = (status, error) => Response.json({ error }, { status, headers: { 'cache-control': 'no-store' } });

export async function POST(req) {
  const auth = req.headers.get('authorization') || '';
  if (!/^Bearer [\w-]+\.[\w-]+\.[\w-]+$/.test(auth)) return no(401, 'signin');
  let q, now, lines;
  try {
    const raw = await req.text(); if (raw.length > 80000) return no(413, 'question');
    const b = JSON.parse(raw), one = (t, n) => String(t ?? '').replace(/\s+/g, ' ').trim().slice(0, n);
    q = one(b.q, 300); now = one(b.now, 60); lines = (Array.isArray(b.lines) ? b.lines : []).slice(-500).map(t => one(t, 1600)).filter(Boolean);
  } catch { return no(400, 'question'); }
  if (!q) return no(400, 'question');
  if (lines.length < 2) return no(422, 'few');
  if (lines.reduce((n, t) => n + t.length, 0) > ROOM) return no(413, 'question');
  if (!process.env.GROQ_API_KEY) return no(503, 'off');

  // Only someone who is signed in can ask.
  let me;
  try {
    const r = await fetch(DB + '/auth/v1/user', { headers: { apikey: PUB, authorization: auth }, signal: AbortSignal.timeout(8000) });
    if (r.status === 401 || r.status === 403) return no(401, 'signin');
    if (!r.ok) throw r.status;
    me = (await r.json()).id; if (!me) return no(401, 'signin');
  } catch (e) { console.error('sign in', typeof e === 'number' ? e : e?.name); return no(502, 'net'); }
  const t0 = Date.now(), mine = (seen.get(me) || []).filter(t => t0 - t < 36e5);
  if (mine.length >= 25) return no(429, 'slow');
  if (seen.size > 5000) seen.clear();
  seen.set(me, [...mine, t0]);

  const { error, status, ...answer } = await think(q, now, lines);
  return error ? no(status, error) : Response.json(answer, { headers: { 'cache-control': 'no-store' } });
}
