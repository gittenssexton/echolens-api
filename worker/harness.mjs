// Runs request paths through worker/index.js with a filesystem-backed ASSETS binding.
// Usage: node worker/harness.mjs <public dir>  (reads a JSON array of paths on stdin,
// prints [{status, body}] to stdout). Used by tests/test_worker_parity.py.
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import worker from './index.js';

const dir = process.argv[2];
const env = {
  ASSETS: {
    async fetch(req) {
      try {
        const data = await readFile(join(dir, new URL(req.url).pathname));
        return new Response(data, { headers: { 'content-type': 'application/json' } });
      } catch {
        return new Response('not found', { status: 404 });
      }
    },
  },
};

let input = '';
for await (const chunk of process.stdin) input += chunk;
const out = [];
for (const path of JSON.parse(input)) {
  const res = await worker.fetch(new Request('https://echolens.test' + path), env);
  const text = await res.text();
  let body;
  try { body = JSON.parse(text); } catch { body = text; }
  out.push({ status: res.status, body });
}
process.stdout.write(JSON.stringify(out));
