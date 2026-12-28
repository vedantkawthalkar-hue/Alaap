// Temporary. Made-up entries only.
import { think } from '../lib/think.mjs';
const L = ['Mon, 30 Nov 2026, 9 pm: I went for a walk after dinner and my head felt clear.', 'Tue, 1 Dec 2026, 10 pm: I said yes to working on Sunday when I wanted to say no.', 'Thu, 3 Dec 2026, 8 pm: Nobody asked me to lunch today. I told them I was busy anyway.', 'Fri, 4 Dec 2026, 3 am: I was awake until 3 am thinking about the meeting.', 'Sat, 5 Dec 2026, 9 pm: I took a long walk by the lake and forgot about my phone.', 'Mon, 7 Dec 2026, 11 pm: I snapped at my brother on the phone. I should have said I was tired.', 'Thu, 10 Dec 2026, 9 pm: A friend joined my evening walk, and we laughed the whole way.', 'Mon, 14 Dec 2026, 8 pm: Someone was cooking dinner downstairs, and I missed home.', 'Tue, 15 Dec 2026, 9 pm: It rained on my walk, and I came home soaked and happy.', 'Thu, 17 Dec 2026, 1 am: Again could not sleep, tomorrow is the review.', 'Sun, 20 Dec 2026, 10 pm: We fought about the dishes, but I was upset about something else.'];
const Q = ['When was I happiest?', 'What keeps coming back?', 'What am I not noticing?', 'why can i not sleep'];
export async function GET(req) {
  const u = new URL(req.url); if (u.searchParams.get('t') !== '8efb7c87cc304154b8eeadee') return new Response('Not found', { status: 404 });
  const out = []; for (const q of Q) out.push({ q, ...await think(q, 'Mon, 28 Dec 2026, 9 am', L) });
  return Response.json(out, { headers: { 'cache-control': 'no-store' } });
}
