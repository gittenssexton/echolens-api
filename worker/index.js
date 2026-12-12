// EchoLens API on Cloudflare Workers.
// Reproduces app/main.py (FastAPI) over the frozen registry exported by
// scripts/export_worker_assets.py into worker/public/. Read-only; no values recomputed.

const UNITS = { ra: 'deg', dec: 'deg', g_mag: 'mag', bp_rp: 'mag', parallax: 'mas' };
const RELATED = ['observations', 'crossmatches', 'interpretations'];
const SOURCE_ID = /^[0-9]{1,19}$/;

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } });
const detail = (status, msg) => json({ detail: msg }, status);

let indexPromise = null;
const shardCache = new Map();
let relatedPromise = null;

async function asset(env, path) {
  const res = await env.ASSETS.fetch(new Request('https://assets.local/' + path));
  if (!res.ok) throw new RegistryUnavailable();
  return res.json();
}

class RegistryUnavailable extends Error {}

async function loadIndex(env) {
  if (!indexPromise) {
    indexPromise = asset(env, 'registry/index.json').then((idx) => {
      const col = Object.fromEntries(idx.columns.map((c, i) => [c, i]));
      const position = new Map(idx.rows.map((r, i) => [r[col.source_id], i]));
      return { ...idx, col, position };
    });
    indexPromise.catch(() => { indexPromise = null; });
  }
  return indexPromise;
}

async function loadShard(env, n) {
  if (!shardCache.has(n)) {
    const p = asset(env, `registry/shard-${String(n).padStart(3, '0')}.json`);
    shardCache.set(n, p);
    p.catch(() => shardCache.delete(n));
  }
  return shardCache.get(n);
}

async function loadRelated(env) {
  if (!relatedPromise) {
    relatedPromise = asset(env, 'registry/related.json');
    relatedPromise.catch(() => { relatedPromise = null; });
  }
  return relatedPromise;
}

// --- query validation mirroring FastAPI/pydantic v2 (lax string -> number) ---

const FLOAT_RE = /^[+-]?(?:\d[\d_]*(?:\.[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d+)?$|^[+-]?(?:inf|infinity|nan)$/i;
const INT_RE = /^[+-]?\d[\d_]*(?:\.0*)?$/;

function lastParam(params, name) {
  const all = params.getAll(name);
  return all.length ? all[all.length - 1] : undefined;
}

function parseFloatParam(errors, name, raw, bounds = {}) {
  if (raw === undefined) return null;
  const s = raw.trim();
  if (!FLOAT_RE.test(s) || /__|_$|^[+-]?_|_\.|\._/.test(s)) {
    errors.push({ type: 'float_parsing', loc: ['query', name],
      msg: 'Input should be a valid number, unable to parse string as a number', input: raw });
    return null;
  }
  const v = Number(s.replace(/_/g, '').replace(/^([+-]?)inf(inity)?$/i, '$1Infinity').replace(/^[+-]?nan$/i, 'NaN'));
  if (!Number.isFinite(v)) {
    errors.push({ type: 'finite_number', loc: ['query', name], msg: 'Input should be a finite number', input: raw });
    return null;
  }
  return checkBounds(errors, name, raw, v, bounds);
}

function parseIntParam(errors, name, raw, dflt, bounds) {
  if (raw === undefined) return dflt;
  const s = raw.trim();
  if (!INT_RE.test(s) || /__|_$|^[+-]?_/.test(s)) {
    errors.push({ type: 'int_parsing', loc: ['query', name],
      msg: 'Input should be a valid integer, unable to parse string as an integer', input: raw });
    return null;
  }
  return checkBounds(errors, name, raw, Number(s.replace(/_/g, '').replace(/\.0*$/, '')), bounds);
}

function checkBounds(errors, name, raw, v, { ge, gt, lt, le }) {
  const fail = (type, word, key, lim) => {
    errors.push({ type, loc: ['query', name], msg: `Input should be ${word} ${lim}`, input: raw, ctx: { [key]: lim } });
    return null;
  };
  if (ge !== undefined && !(v >= ge)) return fail('greater_than_equal', 'greater than or equal to', 'ge', ge);
  if (gt !== undefined && !(v > gt)) return fail('greater_than', 'greater than', 'gt', gt);
  if (lt !== undefined && !(v < lt)) return fail('less_than', 'less than', 'lt', lt);
  if (le !== undefined && !(v <= le)) return fail('less_than_equal', 'less than or equal to', 'le', le);
  return v;
}

// --- routes ---

async function searchStars(env, params) {
  const errors = [];
  const sid = lastParam(params, 'source_id');
  if (sid !== undefined && !SOURCE_ID.test(sid)) {
    errors.push({ type: 'string_pattern_mismatch', loc: ['query', 'source_id'],
      msg: "String should match pattern '^[0-9]{1,19}$'", input: sid, ctx: { pattern: '^[0-9]{1,19}$' } });
  }
  const f = (n, b) => parseFloatParam(errors, n, lastParam(params, n), b);
  const q = {
    g_min: f('g_min'), g_max: f('g_max'), color_min: f('color_min'), color_max: f('color_max'),
    parallax_min: f('parallax_min'), parallax_max: f('parallax_max'),
    ra_min: f('ra_min', { ge: 0, lt: 360 }), ra_max: f('ra_max', { ge: 0, lt: 360 }),
    dec_min: f('dec_min', { ge: -90, le: 90 }), dec_max: f('dec_max', { ge: -90, le: 90 }),
  };
  const limit = parseIntParam(errors, 'limit', lastParam(params, 'limit'), 50, { ge: 1, le: 200 });
  const offset = parseIntParam(errors, 'offset', lastParam(params, 'offset'), 0, { ge: 0, le: 100000 });
  if (errors.length) return json({ detail: errors }, 422);

  const ranges = [['g_mag', q.g_min, q.g_max], ['bp_rp', q.color_min, q.color_max],
    ['parallax', q.parallax_min, q.parallax_max], ['ra', q.ra_min, q.ra_max], ['dec', q.dec_min, q.dec_max]];
  for (const [column, low, high] of ranges) {
    if (low !== null && high !== null && low > high) {
      return detail(422, `${column}: minimum exceeds maximum; split RA wraparound into two searches`);
    }
  }
  const idx = await loadIndex(env);
  const { col } = idx;
  const active = ranges.filter(([, lo, hi]) => lo !== null || hi !== null).map(([c, lo, hi]) => [col[c], lo, hi]);
  // SQL comparisons exclude NULL values; rows are already in source_id order.
  const matches = idx.rows.filter((r) => {
    if (sid !== undefined && r[col.source_id] !== sid) return false;
    for (const [i, lo, hi] of active) {
      const v = r[i];
      if (v === null || (lo !== null && !(v >= lo)) || (hi !== null && !(v <= hi))) return false;
    }
    return true;
  });
  const stars = matches.slice(offset, offset + limit)
    .map((r) => Object.fromEntries(idx.columns.map((c, i) => [c, r[i]])));
  return json({ total: matches.length, limit, offset, units: UNITS, stars, detail_endpoint: '/stars/{source_id}' });
}

async function starStats(env) {
  const idx = await loadIndex(env);
  return json({ database_loaded: true, star_count: idx.rows.length, ingestion_runs: idx.imports.length,
    catalogs: idx.imports.map((i) => ({ import_id: i.id, catalog: i.manifest.catalog, release: i.manifest.release })) });
}

async function inspectStar(env, sourceId) {
  if (!/^[0-9]{1,19}$/.test(sourceId)) return detail(422, 'Expected exact decimal Gaia source ID');
  const idx = await loadIndex(env);
  const pos = idx.position.get(sourceId);
  if (pos === undefined) return detail(404, 'Star not in this registry snapshot');
  const row = idx.rows[pos];
  const shard = await loadShard(env, Math.floor(pos / idx.shard_size));
  const raw = shard[sourceId];
  const imp = idx.imports.find((i) => i.id === row[idx.col.import_id]);
  const measurements = {}, catalog_inferences = {};
  for (const [name, value] of Object.entries(raw)) {
    // Gaia pipeline estimates, not direct measurements or EchoLens AI.
    const target = (name.includes('gspphot') || name.startsWith('classprob_') || name.startsWith('rv_template_'))
      ? catalog_inferences : measurements;
    target[name] = { value, ...imp.fields[name] };
  }
  const related = (await loadRelated(env))[sourceId] || {};
  const out = { source_id: sourceId, catalog: 'Gaia DR3', measurements, catalog_inferences, provenance: imp.manifest };
  for (const t of RELATED) out[t] = related[t] || [];
  return json(out);
}

async function catalogs(env) {
  const idx = await loadIndex(env);
  return json({ catalogs: idx.imports.map((i) => ({ provenance: i.manifest, fields: i.fields })) });
}

const DOCS_HTML = `<!DOCTYPE html>
<html><head>
<link type="text/css" rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css">
<title>EchoLens API - Swagger UI</title>
</head><body><div id="swagger-ui"></div>
<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url:'/openapi.json',dom_id:'#swagger-ui',layout:'BaseLayout',deepLinking:true,
presets:[SwaggerUIBundle.presets.apis,SwaggerUIBundle.SwaggerUIStandalonePreset]})</script>
</body></html>`;

async function route(request, env) {
  const url = new URL(request.url);
  const path = url.pathname;
  const known = ['/', '/health', '/stars', '/stars/stats', '/catalogs', '/docs', '/openapi.json'];
  const starMatch = path.match(/^\/stars\/([^/]+)$/);
  if (path !== '/' && path.endsWith('/') && (known.includes(path.slice(0, -1)) || /^\/stars\/[^/]+\/$/.test(path))) {
    url.pathname = path.slice(0, -1);
    return Response.redirect(url.toString(), 307);
  }
  if (!known.includes(path) && !starMatch) return detail(404, 'Not Found');
  if (request.method !== 'GET') return detail(405, 'Method Not Allowed');

  switch (path) {
    case '/': return json({ service: 'EchoLens API', status: 'online', docs: '/docs' });
    case '/health': return json({ status: 'ok' });
    case '/docs': return new Response(DOCS_HTML, { headers: { 'content-type': 'text/html; charset=utf-8' } });
    case '/openapi.json': return env.ASSETS.fetch(new Request('https://assets.local/openapi.json'));
    case '/stars': return searchStars(env, url.searchParams);
    case '/stars/stats': return starStats(env);
    case '/catalogs': return catalogs(env);
  }
  return inspectStar(env, decodeURIComponent(starMatch[1]));
}

export default {
  async fetch(request, env) {
    try {
      return await route(request, env);
    } catch (err) {
      if (err instanceof RegistryUnavailable) {
        return detail(503, 'Stellar registry unavailable; run the offline importer');
      }
      throw err;
    }
  },
};
