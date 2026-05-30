from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import Column, String, DateTime
import hashlib, uuid
from datetime import datetime
from app.database import Base, engine, get_db
from app.routes.merchants import MerchantDB, next_merchant_id

router = APIRouter()

class User(Base):
    __tablename__ = "users"
    id            = Column(String, primary_key=True, default=lambda: uuid.uuid4().hex)
    esewa_id      = Column(String, unique=True, nullable=False)
    name          = Column(String, nullable=False)
    phone         = Column(String)
    password_hash = Column(String, nullable=False)
    created_at    = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)  # creates the users table automatically

class SignupRequest(BaseModel):
    esewa_id: str
    name: str
    phone: str
    password: str

class LoginRequest(BaseModel):
    esewa_id: str
    password: str

def hash_pw(p: str) -> str:
    return hashlib.sha256(p.encode()).hexdigest()


def _get_or_create_merchant_profile(user: User, db: Session) -> MerchantDB:
    merchant = db.query(MerchantDB).filter(MerchantDB.esewa_user_id == user.esewa_id).first()
    if merchant:
        return merchant

    merchant = MerchantDB(
        id=next_merchant_id(db),
        name=user.name,
        phone=user.phone or "",
        business_name=f"{user.name}'s eSewa Merchant Profile",
        business_category="eSewa Merchant",
        years_of_operation=0,
        estimated_monthly_income=0,
        location="",
        esewa_user_id=user.esewa_id,
        esewa_kyc_verified=True,
        kyc_source="eSewa",
        consent=True,
        trust_score=0.0,
        voice_interview_score=0.0,
        voice_interview_completed=False,
        psychometric_traits={},
    )
    db.add(merchant)
    db.commit()
    db.refresh(merchant)
    return merchant


def _session_payload(user: User, merchant: MerchantDB) -> dict:
    score = round(float(merchant.trust_score or merchant.voice_interview_score or 0.0), 1)
    return {
        "esewa_id": user.esewa_id,
        "name": user.name,
        "phone": user.phone,
        "merchant_id": merchant.id,
        "business_name": merchant.business_name,
        "trust_score": score,
        "voice_interview_score": round(float(merchant.voice_interview_score or 0.0), 1),
        "voice_interview_completed": bool(merchant.voice_interview_completed),
    }

@router.post("/signup")
def signup(req: SignupRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.esewa_id == req.esewa_id).first():
        raise HTTPException(status_code=409, detail="eSewa ID already registered")
    user = User(esewa_id=req.esewa_id, name=req.name, phone=req.phone, password_hash=hash_pw(req.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    merchant = _get_or_create_merchant_profile(user, db)
    return _session_payload(user, merchant)

@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.esewa_id == req.esewa_id).first()
    if not user or user.password_hash != hash_pw(req.password):
        raise HTTPException(status_code=401, detail="Invalid eSewa ID or password")
    merchant = _get_or_create_merchant_profile(user, db)
    return _session_payload(user, merchant)
