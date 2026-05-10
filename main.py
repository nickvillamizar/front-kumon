from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
load_dotenv()

from database import engine, Base
from routers import auth, estudiantes, profesores, diagnosticos, notas, dashboard, horarios

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Runika EduPanel")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,         prefix="/api/auth",         tags=["auth"])
app.include_router(dashboard.router,    prefix="/api/dashboard",    tags=["dashboard"])
app.include_router(estudiantes.router,  prefix="/api/estudiantes",  tags=["estudiantes"])
app.include_router(profesores.router,   prefix="/api/profesores",   tags=["profesores"])
app.include_router(diagnosticos.router, prefix="/api/diagnosticos", tags=["diagnosticos"])
app.include_router(notas.router,        prefix="/api/notas",        tags=["notas"])
app.include_router(horarios.router,     prefix="/api/horarios",     tags=["horarios"])

@app.get("/health")
def health():
    return {"status": "ok"}
