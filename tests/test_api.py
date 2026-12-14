from fastapi.testclient import TestClient
from app import app
import uuid

def account(c):
    email=f'{uuid.uuid4()}@example.com'; password='test-password-123'
    assert c.post('/signup',json={'email':email,'password':password}).status_code==201
    r=c.post('/login',data={'username':email,'password':password}); assert r.status_code==200
    return {'Authorization':'Bearer '+r.json()['access_token']}

def test_search_and_health():
    with TestClient(app) as c:
        assert c.get('/health').status_code==200
        rows=c.get('/properties',params={'city':'Chennai','max_rent':16000}).json()
        assert rows and all(p['city']=='Chennai' and p['rent']<=16000 for p in rows)
        assert c.get('/properties?max_rent=-1').status_code==422

def test_auth_favorites():
    with TestClient(app) as c:
        a,b=account(c),account(c); p=c.get('/properties').json()[0]['id']
        assert c.get('/favorites').status_code==401
        for _ in range(2): assert c.put(f'/favorites/{p}',headers=a).status_code==200
        assert len(c.get('/favorites',headers=a).json())==1
        assert c.get('/favorites',headers=b).json()==[]
        assert c.delete(f'/favorites/{p}',headers=a).status_code==200
        assert c.get('/favorites',headers=a).json()==[]

def test_listing_ownership():
    with TestClient(app) as c:
        a,b=account(c),account(c)
        listing={'title':'Test home','city':'Chennai','rent':12000,'bedrooms':1,'description':'Test listing only'}
        r=c.post('/properties',json=listing,headers=a); assert r.status_code==201
        path='/properties/'+str(r.json()['id'])
        assert c.put(path,json=listing,headers=b).status_code==403
        assert c.delete(path,headers=b).status_code==403
        assert c.put(path,json={**listing,'rent':13000},headers=a).json()['rent']==13000
        assert c.delete(path,headers=a).status_code==200
        assert c.get(path).status_code==404

def test_profiles_and_matching():
    with TestClient(app) as c:
        a,b=account(c),account(c)
        p={'city':'Chennai','budget':20000,'sleep':'early','cleanliness':'tidy','roommate_opt_in':True}
        for h in (a,b): assert c.put('/profile',json=p,headers=h).status_code==200
        assert any(r['score']==100 for r in c.get('/roommates',headers=a).json())
        assert c.get('/recommendations',headers=a).json()
        assert c.put('/profile',json={**p,'budget':0},headers=a).status_code==422

def test_ai_routes_with_fake_provider(monkeypatch):
    import app as module
    with TestClient(app) as c:
        a=account(c); listing=c.get('/properties').json()[0]
        monkeypatch.setattr(module,'retrieve',lambda q:[listing])
        monkeypatch.setattr(module,'chat',lambda prompt:'Test response from fake provider')
        assert c.post('/semantic',json={'query':'quiet home'},headers=a).json()==[listing]
        r=c.post('/assistant',json={'query':'quiet home'},headers=a).json()
        assert r['sources']==[listing] and r['answer']=='Test response from fake provider'
        assert c.get(f"/reviews/{listing['id']}/summary",headers=a).status_code==200
        monkeypatch.setattr(module,'retrieve',lambda q:[])
        assert c.post('/assistant',json={'query':'unknown'},headers=a).json()['sources']==[]
