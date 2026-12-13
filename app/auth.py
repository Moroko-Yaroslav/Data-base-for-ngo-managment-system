import os
from pwdlib import PasswordHash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from fastapi import Request, HTTPException, status
from sqlalchemy.orm import Session
from .models import Member

password_hash = PasswordHash.recommended()
serializer = URLSafeTimedSerializer(os.getenv("SECRET_KEY", "dev-only-change-this-secret"), salt="ngo-session")

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    try:
        return password_hash.verify(password, hashed)
    except Exception:
        return False

def make_session(member: Member) -> str:
    return serializer.dumps({"member_id": member.member_id})

def current_member(request: Request, db: Session) -> Member | None:
    token = request.cookies.get("ngo_session")
    if not token:
        return None
    try:
        data = serializer.loads(token, max_age=60 * 60 * 12)
        return db.get(Member, int(data["member_id"]))
    except (BadSignature, SignatureExpired, KeyError, ValueError):
        return None

def require_user(request: Request, db: Session) -> Member:
    member = current_member(request, db)
    if not member:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Потрібно увійти в систему")
    return member

def require_editor(request: Request, db: Session) -> Member:
    member = require_user(request, db)
    if member.role not in ("admin", "editor"):
        raise HTTPException(status_code=403, detail="Недостатньо прав: потрібна роль редактора")
    return member

def require_admin(request: Request, db: Session) -> Member:
    member = require_user(request, db)
    if member.role != "admin":
        raise HTTPException(status_code=403, detail="Операція доступна лише адміністратору")
    return member
