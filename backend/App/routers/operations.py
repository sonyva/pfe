from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from App.database import get_db
from App.models.rooms import Room, RoomStatus
from App.models.reservation import Reservation
from App.core.security import RoleChecker

router = APIRouter(prefix="/operations", tags=["Check-in / Check-out"])

# Seuls les réceptionnistes et admins peuvent faire ces opérations
reception_access = RoleChecker(["administrator", "receptionniste"])

@router.post("/check-in/{reservation_id}")
def perform_check_in(reservation_id: int, db: Session = Depends(get_db), current_user = Depends(reception_access)):
    # 1. Trouver la réservation
    res = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="Réservation non trouvée")
    
    # 2. Trouver la chambre associée
    room = db.query(Room).filter(Room.id == res.room_id).first()
    
    # 3. Changer le statut de la chambre
    room.status = RoomStatus.OCCUPIED
    
    db.commit()
    return {"message": f"Check-in effectué pour la chambre {room.room_number}"}

@router.post("/check-out/{reservation_id}")
def perform_check_out(reservation_id: int, db: Session = Depends(get_db), current_user = Depends(reception_access)):
    res = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="Réservation non trouvée")
        
    room = db.query(Room).filter(Room.id == res.room_id).first()
    
    # 4. Libérer la chambre et la marquer comme sale pour le ménage
    room.status = RoomStatus.DIRTY
    
    db.commit()
    return {"message": f"Check-out effectué. La chambre {room.room_number} est marquée comme sale."}

@router.patch("/room-cleaned/{room_id}")
def mark_room_cleaned(room_id: int, db: Session = Depends(get_db), current_user = Depends(RoleChecker(["administrator", "menage"]))):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Chambre non trouvée")
    
    room.status = RoomStatus.AVAILABLE
    db.commit()
    return {"message": f"Chambre {room.room_number} est maintenant disponible."}