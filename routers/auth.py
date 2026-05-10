from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from jose import jwt
from datetime import datetime, timedelta
import bcrypt, os
from database import get_db
from models import Usuario

router = APIRouter()
SECRET = os.environ.get("SECRET_KEY", "dev-secret-key")
ALGO   = "HS256"

class LoginBody(BaseModel):
    email: str
    password: str

def make_token(data: dict):
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(hours=24)
    return jwt.encode(payload, SECRET, algorithm=ALGO)

@router.post("/login")
def login(body: LoginBody, db: Session = Depends(get_db)):
    # Sin filtro activo para evitar problemas con NULL
    user = db.query(Usuario).filter(Usuario.email == body.email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")

    try:
        pwd_bytes = body.password.encode("utf-8")
        hash_bytes = user.password_hash.encode("utf-8") if isinstance(user.password_hash, str) else user.password_hash
        ok = bcrypt.checkpw(pwd_bytes, hash_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error bcrypt: {str(e)}")

    if not ok:
        raise HTTPException(status_code=401, detail="Contraseña incorrecta")

    token = make_token({"sub": str(user.id), "email": user.email, "rol": user.rol})
    return {"access_token": token, "rol": user.rol, "email": user.email}

@router.get("/debug")
def debug(db: Session = Depends(get_db)):
    try:
        users = db.query(Usuario).all()
        return {
            "ok": True,
            "count": len(users),
            "users": [{"email": u.email, "hash_start": u.password_hash[:10] if u.password_hash else None, "activo": u.activo} for u in users]
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

@router.post("/debug-login")
def debug_login(body: LoginBody, db: Session = Depends(get_db)):
    """Endpoint de diagnóstico - muestra exactamente qué falla"""
    user = db.query(Usuario).filter(Usuario.email == body.email).first()
    if not user:
        return {"step": "user_not_found", "email": body.email}

    try:
        pwd_bytes = body.password.encode("utf-8")
        hash_bytes = user.password_hash.encode("utf-8") if isinstance(user.password_hash, str) else user.password_hash
        ok = bcrypt.checkpw(pwd_bytes, hash_bytes)
        return {
            "step": "check_done",
            "password_match": ok,
            "hash_stored": user.password_hash[:20],
            "hash_type": type(user.password_hash).__name__,
            "activo": user.activo
        }
    except Exception as e:
        return {"step": "bcrypt_error", "error": str(e), "hash_stored": user.password_hash[:20] if user.password_hash else None}
