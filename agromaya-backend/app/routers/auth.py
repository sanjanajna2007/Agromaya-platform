from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import create_token, hash_password, verify_password
from ..database import get_db
from ..models import Farmer, User, Village
from ..schemas import LoginIn, RegisterIn
from ..serializers import next_id, today, user_out

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password.")
    if user.role != data.role:
        raise HTTPException(401, f"This email is registered as a {user.role} account. Select the {user.role} role to sign in.")
    return {"token": create_token(user), "user": user_out(user, db)}


@router.post("/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(400, "An account with this email already exists. Please sign in.")

    village = (data.village or "").strip()
    if data.role == "farmer":
        if not village or not db.query(Village).filter(Village.name == village).first():
            raise HTTPException(400, "Please select a valid village.")
        org = village
    elif data.role == "panchayat":
        org = village
    else:
        org = f"GSTIN {data.gst.strip()}" if data.gst and data.gst.strip() else "Karnataka"

    user = User(name=data.name.strip(), email=email, password_hash=hash_password(data.password),
                role=data.role, org=org, phone=(data.phone or "").strip())
    db.add(user)
    db.flush()  # get user.id

    if data.role == "farmer":
        db.add(Farmer(
            id=next_id(db, Farmer, "F", 100), user_id=user.id, name=user.name, village=village,
            phone=user.phone, land_acres=data.acres or 0, crops=[], status="Pending", joined=today(),
        ))
    db.commit()
    db.refresh(user)
    return {"token": create_token(user), "user": user_out(user, db)}
