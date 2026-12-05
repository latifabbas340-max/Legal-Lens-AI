from fastapi.testclient import TestClient
from app.main import app

def test_health():
    with TestClient(app) as client:
        r=client.get('/api/health'); assert r.status_code==200 and r.json()['status']=='ok'

def test_global_registry():
    with TestClient(app) as client:
        r=client.get('/api/jurisdictions'); assert r.status_code==200
        codes={x['code'] for x in r.json()}
        assert {'US','UK','EU','IN','PK','INT'} <= codes

def test_search_scoped_to_jurisdiction():
    with TestClient(app) as client:
        r=client.post('/api/search',json={'query':'data protection privacy','jurisdictions':['EU'],'limit':5})
        assert r.status_code==200
        assert all(x['jurisdiction']=='EU' for x in r.json()['results'])
