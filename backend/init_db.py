from App.database import engine, Base
from App.models.user import User, UserRole
from App.models.rooms import Room, RoomStatus
from App.core.security import get_password_hash
from sqlalchemy.orm import sessionmaker

# Création des tables dans la base de données
print("--- Initialisation de la base de données ---")
Base.metadata.create_all(bind=engine)

# Création d'une session
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

# 1. Création de l'Administrateur par défaut
admin_email = "admin@hotel.com"
existing_admin = db.query(User).filter(User.email == admin_email).first()

if not existing_admin:
    admin = User(
        email=admin_email,
        password_hash=get_password_hash("admin1234"), # Mot de passe par défaut
        role=UserRole.ADMINISTRATOR,
        first_name="Admin",
        last_name="Super"
    )
    db.add(admin)
    print("Admin créé avec succès.")
else:
    print("L'administrateur existe déjà.")

# 2. Création de quelques chambres de test
if db.query(Room).count() == 0:
    rooms = [
        Room(room_number="101", room_type="Simple", price=50.00, status=RoomStatus.AVAILABLE, capacity=1),
        Room(room_number="102", room_type="Double", price=80.00, status=RoomStatus.AVAILABLE, capacity=2),
        Room(room_number="201", room_type="Suite", price=150.00, status=RoomStatus.AVAILABLE, capacity=3),
    ]
    db.add_all(rooms)
    print("Chambres de test créées.")
else:
    print("Des chambres existent déjà en base.")

db.commit()
db.close()
print("--- Initialisation terminée ---")