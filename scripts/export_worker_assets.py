"""Export the frozen SQLite registry as static files for the Cloudflare Worker.

Run after `python -m scripts.import_gaia`. Writes worker/public/ (gitignored):

* registry/index.json     - imports (manifest + fields) and the searchable star columns,
                            sorted by source_id exactly as SQLite orders TEXT.
* registry/shard-NNN.json - raw catalog rows for SHARD_SIZE consecutive stars.
* registry/related.json   - observations, crossmatches and interpretations by source_id.
* openapi.json            - the FastAPI schema, so /docs matches the Python service.

The Worker reproduces app/main.py from these files; no values are recomputed.
"""
import argparse
import json
import shutil
import sqlite3
from pathlib import Path

from app.registry import database_path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'worker' / 'public'
SHARD_SIZE = 100
COLUMNS = ['source_id', 'ra', 'dec', 'g_mag', 'bp_rp', 'parallax', 'ruwe', 'import_id']
RELATED = ('observations', 'crossmatches', 'interpretations')


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, allow_nan=False, separators=(',', ':')), encoding='utf-8')


def export(db, out):
    conn = sqlite3.connect(Path(db).resolve().as_uri() + '?mode=ro', uri=True)
    conn.row_factory = sqlite3.Row
    if out.exists():
        shutil.rmtree(out)
    reg = out / 'registry'
    imports = [{'id': r['id'], 'manifest': json.loads(r['manifest_json']), 'fields': json.loads(r['fields_json'])}
               for r in conn.execute('SELECT * FROM imports ORDER BY id')]
    rows = conn.execute('SELECT ' + ', '.join(COLUMNS) + ', raw_json FROM stars ORDER BY source_id').fetchall()
    dump(reg / 'index.json', {'shard_size': SHARD_SIZE, 'columns': COLUMNS, 'imports': imports,
                              'rows': [[r[c] for c in COLUMNS] for r in rows]})
    for start in range(0, len(rows), SHARD_SIZE):
        chunk = rows[start:start + SHARD_SIZE]
        dump(reg / f'shard-{start // SHARD_SIZE:03d}.json',
             {r['source_id']: json.loads(r['raw_json']) for r in chunk})
    related = {}
    for table in RELATED:
        for r in conn.execute(f'SELECT * FROM {table} ORDER BY id'):
            related.setdefault(r['source_id'], {t: [] for t in RELATED})[table].append(dict(r))
    dump(reg / 'related.json', related)
    from app.main import app
    dump(out / 'openapi.json', app.openapi())
    conn.close()
    return len(rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--db', default=str(database_path()))
    p.add_argument('--out', default=str(OUT))
    a = p.parse_args()
    print(f'Exported {export(a.db, Path(a.out))} stars to {a.out}')
