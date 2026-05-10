from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import bcrypt, os
from database import get_db
from models import Profesor, Usuario

router = APIRouter()
SECRET = os.environ.get("SECRET_KEY", "dev-secret-key")

class ProfesorIn(BaseModel):
    nombre: str
    email: str
    materias: Optional[str] = ""
    password: Optional[str] = None

class ProfesorEdit(BaseModel):
    nombre: str
    email: str
    materias: Optional[str] = ""

@router.get("/")
def listar(db: Session = Depends(get_db)):
    rows = db.query(Profesor).all()
    return [{"id": r.id, "nombre": r.nombre, "email": r.email, "materias": r.materias} for r in rows]

@router.post("/")
def crear(data: ProfesorIn, db: Session = Depends(get_db)):
    # Validar email único
    existing_user = db.query(Usuario).filter(Usuario.email == data.email).first()
    if existing_user:
        raise HTTPException(400, "El email ya está registrado")
    existing_prof = db.query(Profesor).filter(Profesor.email == data.email).first()
    if existing_prof:
        raise HTTPException(400, "El email del profesor ya existe")
    
    # Si se proporciona contraseña, crear Usuario
    usuario = None
    if data.password:
        pwd_bytes = data.password.encode("utf-8")
        hash_bytes = bcrypt.hashpw(pwd_bytes, bcrypt.gensalt())
        usuario = Usuario(email=data.email, password_hash=hash_bytes.decode("utf-8"), rol="profesor", activo=True)
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
    
    # Crear Profesor
    p = Profesor(
        nombre=data.nombre,
        email=data.email,
        materias=data.materias or "",
        id_usuario=usuario.id if usuario else None
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return {"id": p.id, "nombre": p.nombre, "email": p.email, "usuario_creado": usuario is not None}

@router.put("/{pid}")
def editar(pid: int, data: ProfesorEdit, db: Session = Depends(get_db)):
    p = db.query(Profesor).filter(Profesor.id == pid).first()
    if not p: raise HTTPException(404, "Profesor no encontrado")
    p.nombre = data.nombre
    p.email = data.email
    p.materias = data.materias
    db.commit()
    return {"ok": True}

@router.delete("/{pid}")
def eliminar(pid: int, db: Session = Depends(get_db)):
    p = db.query(Profesor).filter(Profesor.id == pid).first()
    if not p: raise HTTPException(404, "Profesor no encontrado")
    
    # Eliminar Usuario asociado si existe
    if p.id_usuario:
        usr = db.query(Usuario).filter(Usuario.id == p.id_usuario).first()
        if usr:
            db.delete(usr)
    
    db.delete(p)
    db.commit()
    return {"ok": True}
