import os
from pathlib import Path
import pytest
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.db import Base,get_db
from app.main import app
from app.models import LoginSession
from app.security import now,token_hash
from datetime import timedelta
@pytest.fixture
def client():
    eng=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Base.metadata.create_all(eng)
    S=sessionmaker(bind=eng,expire_on_commit=False)
    def get():
        with S() as db: yield db
    app.dependency_overrides[get_db]=get
    with TestClient(app) as c: yield c,S
    app.dependency_overrides.clear();eng.dispose()
def register(c,email="demo@example.test"):
    r=c.post("/api/auth/register",json={"name":"Demo","email":email,"password":"Example123!"})
    assert r.status_code==201,r.text
    return {"Authorization":"Bearer "+r.json()["token"]}
def account(c,h,currency="KZT"):
    r=c.post("/api/accounts",headers=h,json={"name":"Test wallet","currency":currency,"type":"bank"})
    assert r.status_code==201,r.text
    return r.json()["id"]
def tx(c,h,a,amount="100.25",direction="out",description="Groceries"):
    r=c.post("/api/transactions",headers=h,json={"account_id":a,"date":"2026-12-27","amount":amount,"direction":direction,"description":description,"category":"Food"})
    assert r.status_code==201,r.text
    return r.json()
def test_auth(client):
    c,_=client;h=register(c)
    assert c.get("/api/auth/me",headers=h).status_code==200
    assert c.post("/api/auth/login",json={"email":"demo@example.test","password":"wrong"}).status_code==401
    assert c.post("/api/auth/login",json={"email":"demo@example.test","password":"Example123!"}).status_code==200
    assert c.post("/api/auth/logout",headers=h).status_code==200
    assert c.get("/api/accounts",headers=h).status_code==401
def test_expiry(client):
    c,S=client;h=register(c)
    with S() as db:
        db.get(LoginSession,token_hash(h["Authorization"][7:])).expires_at=now()-timedelta(seconds=1);db.commit()
    assert c.get("/api/accounts",headers=h).status_code==401
def test_account_validation(client):
    c,_=client;h=register(c)
    assert c.get("/api/accounts").status_code==401
    account(c,h)
    assert c.post("/api/accounts",headers=h,json={"name":"Invalid","currency":"GBP","type":"bank"}).status_code==422
    assert len(c.get("/api/accounts",headers=h).json())==1
def test_crud_filters(client):
    c,_=client;h=register(c);a=account(c,h)
    t=tx(c,h,a);tx(c,h,a,"20.00","in","Salary")
    r=c.get("/api/transactions",headers=h,params={"q":"groceries","direction":"out","currency":"KZT","account_id":a,"sort":"amount_desc"})
    assert [x["id"] for x in r.json()]==[t["id"]]
    payload={"account_id":a,"date":"2026-12-27","amount":"12.00","direction":"out","description":"Edited","category":"Food"}
    assert c.patch(f"/api/transactions/{t['id']}",headers=h,json=payload).json()["amount"]=="12.00"
    payload["amount"]="0";assert c.patch(f"/api/transactions/{t['id']}",headers=h,json=payload).status_code==422
    assert c.delete(f"/api/transactions/{t['id']}",headers=h).status_code==200
    assert len(c.get("/api/transactions",headers=h).json())==1
def test_ownership(client):
    c,_=client;h=register(c);a=account(c,h);t=tx(c,h,a);other=register(c,"other@example.test")
    assert c.get("/api/accounts",headers=other).json()==[]
    assert c.get("/api/transactions",headers=other).json()==[]
    assert c.get("/api/transactions",headers=other,params={"account_id":a}).status_code==404
    assert c.delete(f"/api/transactions/{t['id']}",headers=other).status_code==404
    assert c.post("/api/transactions",headers=other,json={"account_id":a,"date":"2026-12-27","amount":"1","direction":"out","description":"Test","category":"Food"}).status_code==404
def test_exact_currency_summary(client):
    c,_=client;h=register(c);a=account(c,h);b=account(c,h,"USD")
    tx(c,h,a,"100.10","in");tx(c,h,a,"20.25");tx(c,h,b,"1.00")
    assert c.get("/api/dashboard",headers=h).json()["net"]=="79.85"
    assert c.get("/api/dashboard",headers=h,params={"currency":"USD"}).json()["expenses"]=="1.00"
@pytest.mark.parametrize("name,expected",[("valid.pdf",200),("multipage.pdf",200),("encrypted.pdf",422),("empty.pdf",422),("unsupported.pdf",422),("malformed.pdf",422),("invalid_date.pdf",422),("not_pdf.txt",422)])
def test_pdf_preview(client,name,expected):
    c,_=client;h=register(c);path=Path(__file__).parent/"fixtures"/name
    with path.open("rb") as f: r=c.post("/api/imports/preview",headers=h,files={"file":(name,f,"application/pdf")})
    assert r.status_code==expected,r.text
    if expected==200: assert r.json()["persisted"] is False and r.json()["records"]
    assert c.get("/api/transactions",headers=h).json()==[]

