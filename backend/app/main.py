import os, re, hashlib, tempfile
from pathlib import Path
from datetime import date as Date
from decimal import Decimal
from typing import Literal, Annotated
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, ConfigDict
from .db import get_db
from .models import User, LoginSession, Account, Transaction, StatementImport
from .security import hash_password, verify_password, token_hash, issue, now
from .statement_parser import parse, summarize, ImportError as ParserError, MAX_BYTES
app=FastAPI(title="FinIG API",version="0.1.0")
bearer=HTTPBearer(auto_error=False)
DB=Annotated[Session,Depends(get_db)]
Currency=Literal["KZT","USD","EUR"]
class Strict(BaseModel): model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
class Register(Strict):
    name:str=Field(min_length=1,max_length=100)
    email:str=Field(min_length=3,max_length=254)
    password:str=Field(min_length=8,max_length=128)
class Login(Strict):
    email:str=Field(max_length=254)
    password:str=Field(max_length=128)
class Google(Strict): credential:str=Field(min_length=1,max_length=8192)
class AccountIn(Strict):
    name:str=Field(min_length=1,max_length=100)
    type:Literal["bank","cash"]
    currency:Currency
class TxIn(Strict):
    account_id:int=Field(gt=0)
    date:Date
    description:str=Field(min_length=1,max_length=200)
    category:str=Field(min_length=1,max_length=60)
    direction:Literal["in","out"]
    amount:Decimal=Field(gt=0,max_digits=18,decimal_places=2)
def err(code,msg): raise HTTPException(code,msg)
def current(db:DB, cred:Annotated[HTTPAuthorizationCredentials|None,Depends(bearer)]):
    if not cred: err(401,"Sign in required")
    s=db.get(LoginSession,token_hash(cred.credentials))
    if not s or s.expires_at<=now(): err(401,"Session expired or invalid")
    u=db.get(User,s.user_id)
    if not u: err(401,"Session invalid")
    return u
Auth=Annotated[User,Depends(current)]
def commit(db):
    try: db.commit()
    except IntegrityError:
        db.rollback(); err(409,"Conflicting record")
def user_json(u): return {"id":u.id,"name":u.name,"email":u.email}
def auth_json(db,u): return {"token":issue(db,u.id,int(os.getenv("SESSION_HOURS","8"))),"user":user_json(u)}
def owned(db,u,aid):
    a=db.scalar(select(Account).where(Account.id==aid,Account.user_id==u.id))
    if not a: err(404,"Account not found")
    return a
def account_json(a): return {"id":a.id,"name":a.name,"type":a.type,"currency":a.currency}
def tx_json(t,a): return {"id":t.id,"account_id":a.id,"account":a.name,"currency":a.currency,"date":str(t.date),"description":t.description,"category":t.category,"direction":t.direction,"amount":format(t.amount,".2f"),"source":t.source,"import_id":t.import_id,"page":t.source_page,"row":t.source_row}
@app.get("/api/health")
def health(db:DB):
    db.execute(select(1))
    return {"status":"ok"}
@app.get("/api/auth/config")
def auth_config(): return {"google_client_id":os.getenv("GOOGLE_CLIENT_ID","")}
@app.post("/api/auth/register",status_code=201)
def register(body:Register,db:DB):
    email=body.email.lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email): err(422,"Invalid email")
    if db.scalar(select(User).where(User.email==email)): err(409,"Email already registered")
    u=User(name=body.name,email=email,password_hash=hash_password(body.password))
    db.add(u);commit(db);return auth_json(db,u)
@app.post("/api/auth/login")
def login(body:Login,db:DB):
    u=db.scalar(select(User).where(User.email==body.email.lower()))
    if not u or not verify_password(body.password,u.password_hash): err(401,"Invalid credentials")
    return auth_json(db,u)
@app.post("/api/auth/google")
def google(body:Google,db:DB):
    client=os.getenv("GOOGLE_CLIENT_ID")
    if not client: err(503,"Google sign-in is not configured")
    from google.oauth2 import id_token
    from google.auth.transport import requests
    try:
        info=id_token.verify_oauth2_token(body.credential,requests.Request(),client)
        if info.get("iss") not in ("accounts.google.com","https://accounts.google.com") or not info.get("email_verified") or not info.get("sub") or not info.get("email"): raise ValueError()
    except Exception: err(401,"Google credential rejected")
    u=db.scalar(select(User).where(User.google_sub==info["sub"]))
    if not u:
        email=info["email"].lower()
        if db.scalar(select(User).where(User.email==email)): err(409,"Existing email account: sign in with its original method")
        u=User(name=str(info.get("name") or "Google user")[:100],email=email,google_sub=info["sub"])
        db.add(u);commit(db)
    return auth_json(db,u)
@app.get("/api/auth/me")
def me(u:Auth): return user_json(u)
@app.post("/api/auth/logout")
def logout(db:DB,u:Auth,cred:Annotated[HTTPAuthorizationCredentials,Depends(bearer)]):
    s=db.get(LoginSession,token_hash(cred.credentials));db.delete(s);commit(db);return {"ok":True}
@app.get("/api/accounts")
def accounts(db:DB,u:Auth): return [account_json(a) for a in db.scalars(select(Account).where(Account.user_id==u.id).order_by(Account.id))]
@app.post("/api/accounts",status_code=201)
def add_account(body:AccountIn,db:DB,u:Auth):
    a=Account(user_id=u.id,**body.model_dump());db.add(a);commit(db);return account_json(a)
def query_tx(db,u,account_id=None,currency=None,direction=None,q=None,category=None,start=None,end=None,sort="newest"):
    stmt=select(Transaction,Account).join(Account).where(Account.user_id==u.id)
    if account_id is not None: stmt=stmt.where(Account.id==account_id)
    if currency: stmt=stmt.where(Account.currency==currency)
    if direction: stmt=stmt.where(Transaction.direction==direction)
    if q:
        needle=q.replace("\\","\\\\").replace("%","\\%").replace("_","\\_")
        stmt=stmt.where(or_(Transaction.description.ilike("%"+needle+"%",escape="\\"),Transaction.category.ilike("%"+needle+"%",escape="\\")))
    if category: stmt=stmt.where(Transaction.category==category)
    if start: stmt=stmt.where(Transaction.date>=start)
    if end: stmt=stmt.where(Transaction.date<=end)
    orders={"newest":Transaction.date.desc(),"oldest":Transaction.date.asc(),"amount_desc":Transaction.amount.desc(),"amount_asc":Transaction.amount.asc()}
    return db.execute(stmt.order_by(orders[sort],Transaction.id.desc())).all()
@app.get("/api/transactions")
def list_tx(db:DB,u:Auth,account_id:int|None=None,currency:Currency|None=None,direction:Literal["in","out"]|None=None,q:str|None=Query(None,max_length=200),category:str|None=None,start:Date|None=None,end:Date|None=None,sort:Literal["newest","oldest","amount_desc","amount_asc"]="newest"):
    if start and end and start>end: err(422,"Invalid date range")
    if account_id: owned(db,u,account_id)
    return [tx_json(t,a) for t,a in query_tx(db,u,account_id,currency,direction,q,category,start,end,sort)]
@app.post("/api/transactions",status_code=201)
def add_tx(body:TxIn,db:DB,u:Auth):
    a=owned(db,u,body.account_id)
    t=Transaction(**body.model_dump(),source="Manual")
    db.add(t);commit(db);return tx_json(t,a)
def own_tx(db,u,tid):
    row=db.execute(select(Transaction,Account).join(Account).where(Transaction.id==tid,Account.user_id==u.id)).first()
    if not row: err(404,"Transaction not found")
    return row
@app.patch("/api/transactions/{tid}")
def update_tx(tid:int,body:TxIn,db:DB,u:Auth):
    t,_=own_tx(db,u,tid)
    if t.source!="Manual": err(409,"Imported records are read-only")
    a=owned(db,u,body.account_id)
    for k,v in body.model_dump().items(): setattr(t,k,v)
    commit(db);return tx_json(t,a)
@app.delete("/api/transactions/{tid}")
def delete_tx(tid:int,db:DB,u:Auth):
    t,_=own_tx(db,u,tid)
    if t.source!="Manual": err(409,"Imported records are read-only")
    db.delete(t);commit(db);return {"ok":True}
@app.get("/api/dashboard")
def dashboard(db:DB,u:Auth,currency:Currency="KZT",account_id:int|None=None,start:Date|None=None,end:Date|None=None):
    if account_id: owned(db,u,account_id)
    if start and end and start>end: err(422,"Invalid date range")
    data=query_tx(db,u,account_id,currency,start=start,end=end)
    inc=sum((t.amount for t,a in data if t.direction=="in"),Decimal(0))
    out=sum((t.amount for t,a in data if t.direction=="out"),Decimal(0))
    cats={}
    for t,a in data:
        if t.direction=="out": cats[t.category]=cats.get(t.category,Decimal(0))+t.amount
    money=lambda x:format(x,".2f")
    return {"currency":currency,"income":money(inc),"expenses":money(out),"net":money(inc-out),"count":len(data),"categories":[{"name":k,"amount":money(v)} for k,v in sorted(cats.items())],"recent":[tx_json(t,a) for t,a in data[:5]]}
@app.post("/api/imports/preview")
def preview(db:DB,u:Auth,file:UploadFile=File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"): err(422,"Expected PDF file")
    data=file.file.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES: err(413,"PDF exceeds 10 MB")
    # A private temporary file; never persist source PDFs or preview rows.
    try:
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"statement.pdf";path.write_bytes(data)
            rows=parse(path)
    except ParserError as exc: err(422,str(exc))
    return {"layout":"FinIG synthetic v1","records":rows,"totals":summarize(rows),"persisted":False}


