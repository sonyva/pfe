from datetime import datetime, timedelta, timezone
from typing import Any, Union
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from App.database import get_db
from App.models.user import User
from App.schemas import user as user_schemas

# ==========================================
# CONFIGURATION DE BASE
# ==========================================

# Configuration pour le hachage des mots de passe
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Paramètres de sécurité du Token JWT
# IMPORTANT : En production, ces valeurs devront être lues depuis ton fichier .env
SECRET_KEY = "SUPER_SECRET_KEY_A_CHANGER_EN_PRODUCTION" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Schéma OAuth2 : indique à FastAPI que le token se trouve dans le header Authorization
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# ==========================================
# FONCTIONS DE HACHAGE ET DE CRÉATION DE TOKEN
# ==========================================

def veify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifie que le mot de passe en clair correspond au mot de passe haché"""
    #On force passlib a triter le mot de passe en utf-8 pour eviter les bug des 72 bytes
    return pwd_context.verify(plain_password.encode("utf-8"),hashed_password)

def get_password_hash(password: str) -> str:
    """Genere un hash Bcrypt a partir d'un mot de passe en clair"""
    #On applique le meme encodage ici lors de la ceation du hash
    return pwd_context.hash(password.encode("utf-8"))

def create_access_token(subject: Union[str, Any], expires_delta: timedelta = None) -> str:
    """Génère un token de sécurité JWT signé"""
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# ==========================================
# DÉPENDANCE DE VÉRIFICATION (Étape 3)
# ==========================================

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """
    Dépendance à injecter dans les routes sécurisées.
    Extrait le token du header, le décode, et vérifie l'utilisateur en BDD.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Impossible de valider les identifiants de connexion",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # 1. Décoder le Token JWT reçu du client
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = user_schemas.TokenData(email=email)
    except JWTError:
        raise credentials_exception
        
    # 2. Chercher l'utilisateur correspondant dans la base de données SQL
    user = db.query(User).filter(User.email == token_data.email).first()
    if user is None:
        raise credentials_exception
        
    # 3. Vérifier si le compte de l'employé ou du client n'est pas suspendu
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Utilisateur inactif")
        
    # On retourne l'objet utilisateur complet (id, email, fullname, role, etc.)
    return user

class RoleChecker:
    def __init__(self, allowed_roles: list[str]):
        """On passe la liste des rôles autorisés (ex: ['administrator', 'receptionniste'])"""
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_user)):
        # Vérification si le rôle de l'utilisateur est dans la liste blanche
        if current_user.role.value not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Action interdite : vous n'avez pas les permissions nécessaires."
            )
        return current_user