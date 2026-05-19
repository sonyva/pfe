from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ReservationBase(BaseModel):
    room_id: int
    check_in: datetime
    check_out: datetime

class ReservationCreate(ReservationBase):
    pass

class ReservationOut(ReservationBase):
    id: int
    user_id: int
    total_price: float
    created_at: datetime

    class Config:
        from_attributes = True