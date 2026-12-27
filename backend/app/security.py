import hashlib, secrets, hmac
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from .models import LoginSession
def now(): return datetime.now(timezone.utc).replace(tzinfo=None)
def hash_password(password):
    salt=secrets.token_hex(16)
    digest=hashlib.pbkdf2_hmac("sha256",password.encode(),bytes.fromhex(salt),600000).hex()
    return f"{salt}:{digest}"
def verify_password(password, stored):
    if not stored: return False
    try:
        salt,digest=stored.split(":")
        actual=hashlib.pbkdf2_hmac("sha256",password.encode(),bytes.fromhex(salt),600000).hex()
        return hmac.compare_digest(digest,actual)
    except ValueError: return False
def token_hash(token): return hashlib.sha256(token.encode()).hexdigest()
def issue(db,user_id,hours=8):
    token=secrets.token_urlsafe(32)
    db.add(LoginSession(token_hash=token_hash(token),user_id=user_id,expires_at=now()+timedelta(hours=hours)))
    db.commit()
    return token

