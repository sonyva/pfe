from pydantic import BaseModel, EmailStr
from datetime import datetime
from App.models.user import UserRole

# Données requises pour s'enregistrer
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole
    first_name: str
    last_name: str

# Données retournées lorsqu'on consulte un profil utilisateur
class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: UserRole
    first_name: str
    last_name: str
    created_at: datetime

    class Config:
        from_attributes = True

# Structure des Tokens
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: str | None = None