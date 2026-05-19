from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from App.database import get_db
from App.models.user import User
from App.core import security
from App.schemas import user as user_schemas

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

# --- ROUTE 1 : INSCRIPTION (Pour pouvoir créer tes premiers utilisateurs) ---
@router.post("/register", response_model=user_schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register_user(user_in: user_schemas.UserCreate, db: Session = Depends(get_db)):
    # Vérifier si l'email existe déjà
    db_user = db.query(User).filter(User.email == user_in.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Cet email est déjà utilisé.")
    
    # Hachage du mot de passe
    hashed_pwd = security.get_password_hash(user_in.password)
    
    # Création de l'utilisateur
    new_user = User(
        email=user_in.email,
        password_hash=hashed_pwd,
        role=user_in.role,
        first_name=user_in.first_name,
        last_name=user_in.last_name
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# --- ROUTE 2 : CONNEXION (Génère le JWT pour ton formulaire) ---
@router.post("/login", response_model=user_schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Rechercher l'utilisateur par son email (form_data.username correspond au champ email du formulaire)
    user = db.query(User).filter(User.email == form_data.username).first()
    
    # Vérification utilisateur et mot de passe
    if not user or not security.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Génération du Token JWT
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        subject=user.email, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}