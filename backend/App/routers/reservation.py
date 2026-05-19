from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from App.database import get_db
from App.models.reservation import Reservation
from App.models.rooms import Room
from App.schemas.reservation import ReservationCreate, ReservationOut
from App.core.security import get_current_user

router = APIRouter(prefix="/reservations", tags=["Gestion des Réservations"])

@router.post("/", response_model=ReservationOut)
def create_reservation(res_in: ReservationCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    # 1. Vérifier si la chambre existe
    room = db.query(Room).filter(Room.id == res_in.room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Chambre introuvable")
    
    # 2. Calculer le prix total (simple exemple : prix par nuit * nombre de jours)
    nights = (res_in.check_out - res_in.check_in).days
    if nights <= 0:
        raise HTTPException(status_code=400, detail="Date de fin invalide")
    
    total_price = float(room.price) * nights
    
    # 3. Créer la réservation
    new_res = Reservation(
        **res_in.model_dump(),
        user_id=current_user.id,
        total_price=total_price
    )
    db.add(new_res)
    db.commit()
    db.refresh(new_res)
    return new_res

@router.get("/", response_model=list[ReservationOut])
def list_my_reservations(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    # Un client ne voit que ses réservations, l'admin voit tout
    if current_user.role == "administrator":
        return db.query(Reservation).all()
    return db.query(Reservation).filter(Reservation.user_id == current_user.id).all()