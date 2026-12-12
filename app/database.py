
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Ubicación de la base de datos en la raíz del proyecto.
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "barbell.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH}"


# Conexión a SQLite.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)


# Fábrica de sesiones.
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)


# Clase base para nuestros modelos.
class Base(DeclarativeBase):
    pass


# Dependencia para obtener sesiones de base de datos.
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
