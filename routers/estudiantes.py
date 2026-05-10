from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database import get_db
from models import Estudiante

router = APIRouter()

class EstudianteIn(BaseModel):
    nombres: str
    apellidos: str
    documento: str
    email: Optional[str] = ""
    materias: Optional[str] = ""
    id_profesor: Optional[int] = None

@router.get("/")
def listar(db: Session = Depends(get_db)):
    rows = db.query(Estudiante).filter(Estudiante.activo == True).all()
    return [{"id": r.id, "nombres": r.nombres, "apellidos": r.apellidos,
             "documento": r.documento, "email": r.email,
             "materias": r.materias, "id_profesor": r.id_profesor} for r in rows]

@router.post("/")
def crear(data: EstudianteIn, db: Session = Depends(get_db)):
    e = Estudiante(**data.dict())
    db.add(e); db.commit(); db.refresh(e)
    return {"id": e.id, "nombres": e.nombres}

@router.put("/{eid}")
def editar(eid: int, data: EstudianteIn, db: Session = Depends(get_db)):
    e = db.query(Estudiante).filter(Estudiante.id == eid).first()
    if not e: raise HTTPException(404, "No encontrado")
    for k, v in data.dict().items():
        setattr(e, k, v)
    db.commit()
    return {"ok": True}

@router.delete("/{eid}")
def eliminar(eid: int, db: Session = Depends(get_db)):
    e = db.query(Estudiante).filter(Estudiante.id == eid).first()
    if not e: raise HTTPException(404, "No encontrado")
    e.activo = False; db.commit()
    return {"ok": True}
