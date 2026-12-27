# API contract (MTR)
Base `/api`, frontend dev proxy to `127.0.0.1:8000`. JSON except multipart PDF. Auth: `Authorization: Bearer <opaque session token>`. Tokens are hashed at rest and expire; logout revokes the current token. No auto-link by email in Google flow. `detail` is an error string or FastAPI validation list. No passwords/tokens in evidence.

| Method/path | Request | Response |
|---|---|---|
| GET /health | none | status |
| GET /auth/config | none | google_client_id |
| POST /auth/register | name,email,password | 201 token,user |
| POST /auth/login | email,password | token,user |
| POST /auth/google | credential | token,user |
| GET /auth/me | bearer | id,name,email |
| POST /auth/logout | bearer | ok |
| GET /accounts | bearer | array of accounts |
| POST /accounts | name,type(bank/cash),currency(KZT/USD/EUR) | 201 account |
| GET /transactions | account_id,currency,direction,q,category,start,end,sort | array |
| POST /transactions | account_id,date,description,category,direction(in/out),amount(decimal string) | 201 transaction |
| PATCH /transactions/{id} | complete transaction body | updated transaction |
| DELETE /transactions/{id} | bearer | ok |
| GET /dashboard | currency, optional account_id,start,end | income,expenses,net,count,categories,recent |
| POST /imports/preview | file field (PDF, max 10 MB) | records,totals,layout,persisted:false |

HTTP 401 invalid/expired session, 404 missing/non-owned object, 409 conflict, 413 size, 422 invalid input/document, 503 Google not configured. Amounts are decimal strings, date ISO YYYY-MM-DD, no currency conversion. Non-owned account/transaction access is rejected. Preview never persists. Review this contract jointly before merging.
