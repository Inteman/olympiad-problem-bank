import pytest
from fastapi.testclient import TestClient
from app import create_app

@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path/'test.db'))

def add(c,level=1,topic='number theory'):
    return c.post('/problems',json={'topic':topic,'difficulty':level,'source':'AI-generated practice example','english':'Find the remainder of 17 divided by 5.','bengali':'১৭ কে ৫ দিয়ে ভাগ করলে ভাগশেষ কত?'} )

def test_search(client):
    assert add(client).status_code==201
    assert len(client.get('/problems',params={'q':'ভাগশেষ','difficulty':1}).json())==1
    assert len(client.get('/problems',params={'q':'REMAINDER'}).json())==1
    assert client.get('/problems',params={'topic':'geometry'}).json()==[]

def test_random_and_validation(client):
    assert client.get('/problems/random').status_code==404
    assert add(client,6).status_code==422
    p=add(client).json()
    assert client.get('/problems/random').json()['id']==p['id']
    assert client.get('/problems/999').status_code==404

def test_progress_and_recommendation(client):
    p=add(client,1).json(); q=add(client,2).json()
    u=client.post('/students',json={'alias':'learner'}).json()['id']
    assert client.get(f'/students/{u}/next').json()['problem']['id']==p['id']
    assert client.post(f'/students/{u}/attempts',json={'problem_id':p['id'],'solved':True}).status_code==201
    assert client.get(f'/students/{u}/progress').json()=={'attempts':1,'solved':1}
    assert client.get(f'/students/{u}/next').json()['problem']['id']==q['id']
    assert client.post(f'/students/{u}/attempts',json={'problem_id':999,'solved':True}).status_code==404

def test_persistence(tmp_path):
    path=tmp_path/'persist.db'
    assert add(TestClient(create_app(path))).status_code==201
    assert len(TestClient(create_app(path)).get('/problems').json())==1
