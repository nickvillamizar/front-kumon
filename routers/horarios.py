from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database import get_db
from models import Horario, Estudiante, Profesor

router = APIRouter()

class HorarioIn(BaseModel):
    id_estudiante: int
    dia: str
    franja: str
    materia: Optional[str] = ""

@router.get("/")
def listar(db: Session = Depends(get_db)):
    """Listar todos los horarios"""
    rows = db.query(Horario).all()
    result = []
    for r in rows:
        est = db.query(Estudiante).filter(Estudiante.id == r.id_estudiante).first()
        prof = db.query(Profesor).filter(Profesor.id == est.id_profesor).first() if est and est.id_profesor else None
        result.append({
            "id": r.id,
            "id_estudiante": r.id_estudiante,
            "estudiante": f"{est.nombres} {est.apellidos}" if est else "—",
            "id_profesor": prof.id if prof else None,
            "profesor": prof.nombre if prof else "—",
            "dia": r.dia,
            "franja": r.franja,
            "materia": getattr(r, 'materia', '')
        })
    return result

@router.get("/{profesor_id}")
def listar_profesor(profesor_id: int, db: Session = Depends(get_db)):
    """Listar horarios de un profesor específico"""
    prof = db.query(Profesor).filter(Profesor.id == profesor_id).first()
    if not prof:
        raise HTTPException(404, "Profesor no encontrado")
    
    # Obtener estudiantes del profesor
    estudiantes = db.query(Estudiante).filter(Estudiante.id_profesor == profesor_id).all()
    est_ids = [e.id for e in estudiantes]
    
    # Obtener horarios de esos estudiantes
    rows = db.query(Horario).filter(Horario.id_estudiante.in_(est_ids)).all() if est_ids else []
    result = []
    for r in rows:
        est = next((e for e in estudiantes if e.id == r.id_estudiante), None)
        result.append({
            "id": r.id,
            "id_estudiante": r.id_estudiante,
            "estudiante": f"{est.nombres} {est.apellidos}" if est else "—",
            "dia": r.dia,
            "franja": r.franja,
            "materia": getattr(r, 'materia', '')
        })
    return result

@router.post("/")
def crear(data: HorarioIn, db: Session = Depends(get_db)):
    """Crear nuevo horario"""
    # Validar que el estudiante existe
    est = db.query(Estudiante).filter(Estudiante.id == data.id_estudiante).first()
    if not est:
        raise HTTPException(404, "Estudiante no encontrado")
    
    # Crear horario
    h = Horario(
        id_estudiante=data.id_estudiante,
        dia=data.dia,
        franja=data.franja
    )
    # Si el modelo tiene columna 'materia', asignarla
    if hasattr(h, 'materia'):
        h.materia = data.materia
    
    db.add(h)
    db.commit()
    db.refresh(h)
    return {
        "id": h.id,
        "id_estudiante": h.id_estudiante,
        "dia": h.dia,
        "franja": h.franja,
        "estudiante": f"{est.nombres} {est.apellidos}"
    }

@router.delete("/{hid}")
def eliminar(hid: int, db: Session = Depends(get_db)):
    """Eliminar horario"""
    h = db.query(Horario).filter(Horario.id == hid).first()
    if not h:
        raise HTTPException(404, "Horario no encontrado")
    db.delete(h)
    db.commit()
    return {"ok": True}
