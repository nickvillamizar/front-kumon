from sqlalchemy import Column, Integer, String, Boolean, Numeric, Text, Date, SmallInteger, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Usuario(Base):
    __tablename__ = "usuarios"
    id            = Column(Integer, primary_key=True)
    email         = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    rol           = Column(String(20), default="profesor")
    activo        = Column(Boolean, default=True)

class Profesor(Base):
    __tablename__ = "profesores"
    id         = Column(Integer, primary_key=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id"))
    nombre     = Column(String(120), nullable=False)
    email      = Column(String(120), unique=True, nullable=False)
    materias   = Column(Text, default="")

class Estudiante(Base):
    __tablename__ = "estudiantes"
    id          = Column(Integer, primary_key=True)
    nombres     = Column(String(80), nullable=False)
    apellidos   = Column(String(80), nullable=False)
    documento   = Column(String(30), unique=True, nullable=False)
    email       = Column(String(120), default="")
    materias    = Column(Text, default="")
    id_profesor = Column(Integer, ForeignKey("profesores.id"))
    activo      = Column(Boolean, default=True)

class Horario(Base):
    __tablename__ = "horarios"
    id            = Column(Integer, primary_key=True)
    id_estudiante = Column(Integer, ForeignKey("estudiantes.id", ondelete="CASCADE"), nullable=False)
    dia           = Column(String(15), nullable=False)
    franja        = Column(String(20), nullable=False)

class Diagnostico(Base):
    __tablename__ = "diagnosticos"
    id            = Column(Integer, primary_key=True)
    id_estudiante = Column(Integer, ForeignKey("estudiantes.id"))
    nombre_sujeto = Column(String(150))
    materia       = Column(String(50))
    status        = Column(String(20), default="pending")
    score         = Column(Numeric(5,2))
    semaforo      = Column(String(10))
    notas         = Column(Text, default="")
    created_at    = Column(DateTime, server_default=func.now())

class NotaClase(Base):
    __tablename__ = "notas_clase"
    id            = Column(Integer, primary_key=True)
    id_estudiante = Column(Integer, ForeignKey("estudiantes.id", ondelete="CASCADE"), nullable=False)
    id_profesor   = Column(Integer, ForeignKey("profesores.id"))
    materia       = Column(String(50), nullable=False)
    observacion   = Column(Text, nullable=False)
    estrellas     = Column(SmallInteger, default=3)
    fecha         = Column(Date, server_default=func.current_date())
