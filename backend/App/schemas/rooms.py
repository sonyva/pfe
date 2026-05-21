from pydantic import BaseModel
from typing import Optional
from App.models.rooms import RoomStatus

class RoomBase(BaseModel):
    room_number: str
    room_type: str
    price: float
    capacity: int

class RoomCreate(RoomBase):
    pass

class RoomUpdate(BaseModel):
    room_type: Optional[str] = None
    price: Optional[float] = None
    status: Optional[RoomStatus] = None
    capacity: Optional[int] = None

class RoomOut(RoomBase):
    id: int
    status: RoomStatus

    class Config:
        from_attributes = True