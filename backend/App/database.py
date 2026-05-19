from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# URL de la base de données (Ici SQLite, change par l'URL PostgreSQL plus tard si besoin)
SQLALCHEMY_DATABASE_URL = "sqlite:///./hotel.db"
# Pour PostgreSQL, ce serait : "postgresql://user:password@localhost/dbname"

# Le paramètre check_same_thread est requis uniquement pour SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dépendance pour obtenir la session de BDD dans nos routes FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()