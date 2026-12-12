"""The Cloudflare Worker must answer exactly as the FastAPI service does.

Builds the Worker assets from the same registry, sends identical requests to both
implementations and compares status codes and parsed JSON bodies.
Skipped when Node.js or the registry database is unavailable.
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.registry import database_path
from scripts.export_worker_assets import export

ROOT = Path(__file__).resolve().parents[1]

pytestmark = pytest.mark.skipif(
    shutil.which('node') is None or not database_path().exists(),
    reason='needs node and a built registry (python -m scripts.import_gaia)')


@pytest.fixture(scope='module')
def assets(tmp_path_factory):
    out = tmp_path_factory.mktemp('worker_public')
    export(database_path(), out)
    return out


def worker_responses(assets, paths):
    proc = subprocess.run(['node', str(ROOT / 'worker' / 'harness.mjs'), str(assets)],
                          input=json.dumps(paths), capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def sample_ids():
    import sqlite3
    c = sqlite3.connect(database_path())
    ids = [r[0] for r in c.execute('SELECT source_id FROM stars ORDER BY source_id')]
    return [ids[0], ids[99], ids[100], ids[5000], ids[-1]]


def paths():
    ids = sample_ids()
    p = ['/', '/health', '/stars', '/stars/stats', '/catalogs', '/nope', '/stars/a/b',
         '/stars?limit=200&offset=9900', '/stars?limit=5&offset=100000',
         '/stars?g_min=10&g_max=12', '/stars?color_min=0.5&color_max=1.0&limit=200',
         '/stars?parallax_min=5', '/stars?ra_min=10&ra_max=20&dec_min=-10&dec_max=10',
         '/stars?g_max=8&color_min=1', '/stars?g_min=12&g_max=10', '/stars?ra_min=300&ra_max=10',
         '/stars?ra_min=360', '/stars?ra_min=-1', '/stars?dec_max=91', '/stars?dec_min=-90&dec_max=90',
         '/stars?g_min=abc', '/stars?g_min=inf', '/stars?g_min=nan', '/stars?g_min=1e1',
         '/stars?g_min=%201.5%20', '/stars?limit=0', '/stars?limit=201', '/stars?limit=2.5',
         '/stars?limit=x', '/stars?offset=-1', '/stars?source_id=abc', '/stars?source_id=12345678901234567890',
         '/stars?source_id=' + ids[3], '/stars?source_id=1', '/stars?limit=3&limit=7',
         '/stars?g_min=x&limit=0&ra_min=400', '/stars/123', '/stars/abc', '/stars/12345678901234567890']
    p += ['/stars/' + i for i in ids]
    return p


def test_worker_matches_fastapi(assets):
    ps = paths()
    client = TestClient(app)
    expected = []
    for p in ps:
        r = client.get(p, follow_redirects=False)
        expected.append({'status': r.status_code, 'body': r.json()})
    got = worker_responses(assets, ps)
    for p, e, g in zip(ps, expected, got):
        assert g == e, p


def test_worker_reports_missing_registry(tmp_path):
    got = worker_responses(tmp_path, ['/health', '/stars', '/stars/stats'])
    assert got[0] == {'status': 200, 'body': {'status': 'ok'}}
    assert got[1]['status'] == got[2]['status'] == 503
