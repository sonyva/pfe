import enum
from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.sql import func
from App.database import Base

# Définition de l'ENUM des rôles selon ta structure
class UserRole(str, enum.Enum):
    ADMINISTRATOR = "administrator"
    CLIENT = "client"
    RECEPTIONNISTE = "receptionniste"
    MENAGE = "menage"
    RESTAURANT = "restaurant"
    COMPTABLE = "comptable"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    first_name = Column(String(100))
    last_name = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())