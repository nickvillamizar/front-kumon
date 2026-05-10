from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Estudiante, Profesor, Diagnostico

router = APIRouter()

@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    total_est  = db.query(Estudiante).filter(Estudiante.activo == True).count()
    total_prof = db.query(Profesor).count()
    diags      = db.query(Diagnostico).all()
    semaforo   = {"verde": 0, "amarillo": 0, "rojo": 0, "pending": 0}
    for d in diags:
        key = d.semaforo if d.semaforo in semaforo else "pending"
        semaforo[key] += 1
    return {
        "total_estudiantes": total_est,
        "total_profesores":  total_prof,
        "total_diagnosticos": len(diags),
        "semaforo": semaforo
    }
