from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database import get_db
from models import Diagnostico

router = APIRouter()

class DiagIn(BaseModel):
    id_estudiante: Optional[int] = None
    nombre_sujeto: Optional[str] = ""
    materia: Optional[str] = ""
    status: Optional[str] = "pending"
    score: Optional[float] = None
    semaforo: Optional[str] = None
    notas: Optional[str] = ""

@router.get("/")
def listar(db: Session = Depends(get_db)):
    rows = db.query(Diagnostico).order_by(Diagnostico.id.desc()).all()
    return [{"id": r.id, "nombre_sujeto": r.nombre_sujeto, "materia": r.materia,
             "status": r.status, "score": float(r.score) if r.score else None,
             "semaforo": r.semaforo, "notas": r.notas} for r in rows]

@router.post("/")
def crear(data: DiagIn, db: Session = Depends(get_db)):
    d = Diagnostico(**data.dict())
    db.add(d); db.commit(); db.refresh(d)
    return {"id": d.id}

@router.put("/{did}")
def editar(did: int, data: DiagIn, db: Session = Depends(get_db)):
    d = db.query(Diagnostico).filter(Diagnostico.id == did).first()
    if not d: raise HTTPException(404, "No encontrado")
    for k, v in data.dict().items():
        setattr(d, k, v)
    db.commit()
    return {"ok": True}

@router.delete("/{did}")
def eliminar(did: int, db: Session = Depends(get_db)):
    d = db.query(Diagnostico).filter(Diagnostico.id == did).first()
    if not d: raise HTTPException(404, "No encontrado")
    db.delete(d); db.commit()
    return {"ok": True}
