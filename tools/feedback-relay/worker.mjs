// Feedback relay: a Cloudflare Worker that turns the site's feedback form into a GitHub issue.
// It needs one secret, GITHUB_TOKEN: a fine-grained token for this repository only, with "Issues: Read and write".
// It stores nothing, and does not pass on the visitor's address or browser.
const REPO = 'ryanmark1867/dominion-cars', ORIGIN = 'https://lookforthe2.ca', PER_HOUR = 20, MAX = 3000;
const TYPES = { error: ['Error', 'bug'], idea: ['Suggestion', 'enhancement'], other: ['Feedback', null] };
const CATS = ['Vehicle list', 'VIN checker', 'Tariffs and facts', 'Media kit', 'Site design', 'LOVE IT!!', 'Other'];
const word = (s, n) => String(s ?? '').replace(/[^\w .-]/g, '').slice(0, n) || 'unknown';

export default {
  async fetch(req, env) {
    const cors = { 'Access-Control-Allow-Origin': ORIGIN, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Content-Type', Vary: 'Origin' };
    const out = (status, ok) => new Response(JSON.stringify({ ok }), { status, headers: { ...cors, 'Content-Type': 'application/json' } });
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    if (req.method !== 'POST') return out(405, false);
    if (req.headers.get('Origin') !== ORIGIN) return out(403, false);
    if (!env.GITHUB_TOKEN) return out(503, false);

    let b;
    try { const raw = await req.text(); if (raw.length > 20000) return out(413, false); b = JSON.parse(raw); } catch (e) { return out(400, false); }
    if (!b || typeof b !== 'object' || !Object.hasOwn(TYPES, b.type)) return out(400, false);
    if (b.website) return out(201, true); // a hidden box that only robots fill in
    const cats = CATS.filter(c => Array.isArray(b.categories) && b.categories.includes(c));
    const text = String(b.details ?? '').replace(/\r/g, '').trim().slice(0, MAX);
    if (!cats.length && !text) return out(400, false);

    const gh = (path, o = {}) => fetch(`https://api.github.com/repos/${REPO}/${path}`, { ...o,
      headers: { Authorization: `Bearer ${env.GITHUB_TOKEN}`, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'site-feedback-relay' } });
    // Flood guard: count what has arrived in the last hour, from all visitors together.
    const recent = await gh(`issues?state=all&labels=site-feedback&sort=created&direction=desc&per_page=${PER_HOUR}`);
    if (!recent.ok) return out(502, false);
    const list = await recent.json();
    if (list.length >= PER_HOUR && Date.now() - Date.parse(list[PER_HOUR - 1].created_at) < 36e5) return out(429, false);

    const [name, label] = TYPES[b.type], c = b.context || {};
    const first = text.split('\n')[0].replace(/[@#`<>\[\]]/g, '').trim();
    const title = `${name}: ${first ? first.slice(0, 70) + (first.length > 70 ? '...' : '') : cats.join(', ') || 'see details'}`;
    // Inside a code block, mentions, links and pictures stay plain text. The fence must outrun any backticks in the text.
    const fence = '`'.repeat(Math.max(3, ...(text.match(/`+/g) || []).map(x => x.length + 1)));
    const body = `**Type:** ${name}\n**About:** ${cats.join(', ') || 'not specified'}\n\n${text ? `${fence}text\n${text}\n${fence}` : '_No details given._'}\n\n<sub>Sent anonymously from the site. Page: ${word(c.page, 20)}, screen: ${word(c.screen, 12)}</sub>`;
    const r = await gh('issues', { method: 'POST', body: JSON.stringify({ title, body, labels: ['site-feedback', ...(label ? [label] : [])] }) });
    return r.ok ? out(201, true) : out(502, false);
  }
};
