from fastapi import FastAPI
from App.database import engine
from App.models import user as user_model
from App.routers import auth, rooms
from backend.App.models import reservation # Importe le nouveau routeur
from App import init_db
app = FastAPI(title="Gestion Hôtelière API")

@app.on_event("startup")
def startup_event():
    # Optionnel : Appeler une fonction qui vérifie si l'admin existe
    pass

user_model.Base.metadata.create_all(bind=engine) 

app.include_router(auth.router)
app.include_router(rooms.router) 
app.include_router(reservation.router)
