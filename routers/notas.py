from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database import get_db
from models import NotaClase, Estudiante, Profesor

router = APIRouter()

class NotaIn(BaseModel):
    id_estudiante: int
    id_profesor: Optional[int] = None
    materia: str
    observacion: str
    estrellas: Optional[int] = 3

@router.get("/")
def listar(db: Session = Depends(get_db)):
    rows = db.query(NotaClase).order_by(NotaClase.id.desc()).all()
    result = []
    for r in rows:
        est = db.query(Estudiante).filter(Estudiante.id == r.id_estudiante).first()
        result.append({
            "id": r.id,
            "id_estudiante": r.id_estudiante,
            "estudiante": f"{est.nombres} {est.apellidos}" if est else "",
            "materia": r.materia,
            "observacion": r.observacion,
            "estrellas": r.estrellas,
            "fecha": str(r.fecha)
        })
    return result

@router.post("/")
def crear(data: NotaIn, db: Session = Depends(get_db)):
    n = NotaClase(**data.dict())
    db.add(n); db.commit(); db.refresh(n)
    return {"id": n.id}

@router.delete("/{nid}")
def eliminar(nid: int, db: Session = Depends(get_db)):
    n = db.query(NotaClase).filter(NotaClase.id == nid).first()
    if not n: raise HTTPException(404, "No encontrado")
    db.delete(n); db.commit()
    return {"ok": True}
