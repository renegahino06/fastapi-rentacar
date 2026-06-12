from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, select
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional

# ============ DATABASE CONFIG ============
DATABASE_URL = "postgresql+psycopg2://admin:password123@localhost:5432/autos_db"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Crear Base declarativa
class Base(DeclarativeBase):
    pass

# ============ SQLALCHEMY MODELS ============
class Auto(Base):
    __tablename__ = "autos"

    id = Column(Integer, primary_key=True, index=True)
    modelo = Column(String(100), nullable=False)
    marca = Column(String(100), nullable=False)
    año = Column(Integer, nullable=False)
    precio = Column(Float, nullable=False)
    disponibilidad = Column(Boolean, default=True)
    caracteristicas = Column(String(500))
    creado_en = Column(DateTime, default=datetime.utcnow)

# CREAR LA TABLA AUTOMÁTICAMENTE
Base.metadata.create_all(bind=engine)

# ============ PYDANTIC SCHEMAS ============
class AutoBase(BaseModel):
    modelo: str = Field(..., min_length=1, max_length=100)
    marca: str = Field(..., min_length=1, max_length=100)
    año: int = Field(..., ge=1900, le=2100)
    precio: float = Field(..., gt=0)
    disponibilidad: bool = True
    caracteristicas: Optional[str] = None

class AutoCreate(AutoBase):
    pass

class AutoResponse(AutoBase):
    id: int
    creado_en: datetime

    class Config:
        from_attributes = True

# ============ FASTAPI APP ============
app = FastAPI(title="Catálogo de Autos", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ============ ROUTES ============
@app.get("/")
def root():
    return {"nombre": "Catálogo de Autos", "db": "PostgreSQL ✅"}

@app.get("/health")
def health_check():
    try:
        db = SessionLocal()
        db.execute(select(1))
        db.close()
        return {"status": "ok", "database": "connected ✅"}
    except Exception as e:
        return {"status": "error", "database": f"error - {str(e)}"}

@app.get("/autos", response_model=list[AutoResponse])
def listar_autos(disponibles_solo: bool = False, skip: int = 0, limit: int = 10):
    db = SessionLocal()
    query = db.query(Auto)
    if disponibles_solo:
        query = query.filter(Auto.disponibilidad == True)
    autos = query.offset(skip).limit(limit).all()
    db.close()
    return autos

@app.get("/autos/{auto_id}", response_model=AutoResponse)
def obtener_auto(auto_id: int):
    db = SessionLocal()
    auto = db.query(Auto).filter(Auto.id == auto_id).first()
    db.close()
    if not auto:
        raise HTTPException(status_code=404, detail="Auto no encontrado")
    return auto

@app.post("/autos", response_model=AutoResponse)
def crear_auto(auto: AutoCreate):
    db = SessionLocal()
    nuevo_auto = Auto(**auto.model_dump())
    db.add(nuevo_auto)
    db.commit()
    db.refresh(nuevo_auto)
    db.close()
    return nuevo_auto

@app.on_event("startup")
def startup():
    db = SessionLocal()
    if db.query(Auto).count() == 0:
        autos_prueba = [
            Auto(modelo="Civic", marca="Honda", año=2023, precio=25000.0, disponibilidad=True, caracteristicas="AC, Vidrios eléctricos"),
            Auto(modelo="Corolla", marca="Toyota", año=2022, precio=22000.0, disponibilidad=True, caracteristicas="AC, Radio"),
            Auto(modelo="Focus", marca="Ford", año=2021, precio=18000.0, disponibilidad=False, caracteristicas="AC básico"),
        ]
        db.add_all(autos_prueba)
        db.commit()
    db.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
