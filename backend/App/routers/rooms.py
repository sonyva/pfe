from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from App.database import get_db
from App.models.rooms import Room
from App.schemas.rooms import RoomCreate, RoomOut, RoomUpdate
from App.core.security import RoleChecker

router = APIRouter(prefix="/rooms", tags=["Gestion des Chambres"])

# Permissions : Admin, Réceptionniste et Ménage ont accès
permission_check = RoleChecker(["administrator", "receptionniste", "menage"])

@router.post("/", response_model=RoomOut)
def create_room(room: RoomCreate, db: Session = Depends(get_db), current_user = Depends(RoleChecker(["administrator"]))):
    new_room = Room(**room.model_dump())
    db.add(new_room)
    db.commit()
    db.refresh(new_room)
    return new_room

@router.get("/", response_model=list[RoomOut])
def list_rooms(db: Session = Depends(get_db), current_user = Depends(permission_check)):
    return db.query(Room).all()

@router.patch("/{room_id}", response_model=RoomOut)
def update_room(room_id: int, room_update: RoomUpdate, db: Session = Depends(get_db), current_user = Depends(permission_check)):
    db_room = db.query(Room).filter(Room.id == room_id).first()
    if not db_room:
        raise HTTPException(status_code=404, detail="Chambre introuvable")
    
    for key, value in room_update.model_dump(exclude_unset=True).items():
        setattr(db_room, key, value)
    
    db.commit()
    db.refresh(db_room)
    return db_room