import enum
from sqlalchemy import Column, Integer, String, DECIMAL, Enum as SqlEnum
from App.database import Base

class RoomStatus(str, enum.Enum):
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    MAINTENANCE = "maintenance"
    DIRTY = "dirty"

class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(10), unique=True, index=True, nullable=False)
    room_type = Column(String(50))
    price = Column(DECIMAL(10, 2))
    status = Column(SqlEnum(RoomStatus), default=RoomStatus.AVAILABLE)
    capacity = Column(Integer)