from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, JSON, String, Text, inspect, text
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.data.sample_data import MERCHANTS, DOCUMENTS # sample/demo records
from app.models.merchant import MerchantReview

router = APIRouter()


class MerchantDB(Base):
    __tablename__ = "merchants"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    business_name = Column(String, nullable=False)
    business_category = Column(String, nullable=False)
    years_of_operation = Column(Integer, default=0)
    estimated_monthly_income = Column(Integer, default=0)
    location = Column(String, default="")
    citizenship_number = Column(String, nullable=True)
    national_id_type = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    education_level = Column(String, nullable=True)
    number_of_suppliers = Column(Integer, default=0)
    monthly_transactions = Column(Integer, default=0)
    qr_payment_frequency = Column(String, nullable=True)
    mobile_wallet = Column(String, nullable=True)
    utility_payment_habit = Column(String, nullable=True)
    mobile_recharge_frequency = Column(String, nullable=True)
    seasonal_pattern = Column(Text, nullable=True)
    loan_purpose = Column(Text, nullable=True)
    esewa_user_id = Column(String, nullable=True)
    esewa_kyc_verified = Column(Boolean, default=True)
    kyc_source = Column(String, default="eSewa")
    has_utility_bill = Column(Boolean, default=False)
    utility_bill_type = Column(String, nullable=True)
    utility_bill_months = Column(Integer, nullable=True)
    has_business_registration = Column(Boolean, default=False)
    references = Column(JSON, default=list)
    consent = Column(Boolean, default=False)
    trust_score = Column(Float, default=0.0)
    voice_interview_score = Column(Float, default=0.0)
    voice_interview_completed = Column(Boolean, default=False)
    psychometric_traits = Column(JSON, default=dict)
    score_updated_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class MerchantDocumentDB(Base):
    __tablename__ = "merchant_documents"

    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(String, index=True, nullable=False)
    document_type = Column(String, nullable=False)
    filename = Column(String, nullable=False)
    source = Column(String, default="uploaded")
    verified = Column(Boolean, default=False)
    confidence = Column(Float, default=0.5)
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class MerchantReviewDB(Base):
    __tablename__ = "merchant_reviews"

    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(String, index=True, nullable=False)
    reviewer_name = Column(String, nullable=False)
    reviewer_type = Column(String, nullable=False)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, default="")
    years_known = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)


class MerchantPsychometricDB(Base):
    __tablename__ = "merchant_psychometric_responses"

    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(String, index=True, nullable=False)
    question_id = Column(String, index=True, nullable=False)
    trait = Column(String, nullable=False)
    answer = Column(Text, default="")
    question = Column(Text, nullable=True)
    score = Column(Float, default=0.0)
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


def _quote_identifier(name: str) -> str:
    return f'"{name}"'


def _ensure_columns(table_name: str, columns: dict[str, str]) -> None:
    inspector = inspect(engine)
    if not inspector.has_table(table_name):
        return

    existing = {column["name"] for column in inspector.get_columns(table_name)}
    with engine.begin() as conn:
        for column_name, column_type in columns.items():
            if column_name not in existing:
                conn.execute(text(
                    f"ALTER TABLE {_quote_identifier(table_name)} "
                    f"ADD COLUMN {_quote_identifier(column_name)} {column_type}"
                ))


def ensure_database_schema() -> None:
    Base.metadata.create_all(bind=engine)
    _ensure_columns("merchants", {
        "id": "VARCHAR",
        "name": "VARCHAR",
        "phone": "VARCHAR",
        "business_name": "VARCHAR",
        "business_category": "VARCHAR",
        "years_of_operation": "INTEGER",
        "estimated_monthly_income": "INTEGER",
        "location": "VARCHAR",
        "citizenship_number": "VARCHAR",
        "national_id_type": "VARCHAR",
        "gender": "VARCHAR",
        "education_level": "VARCHAR",
        "number_of_suppliers": "INTEGER",
        "monthly_transactions": "INTEGER",
        "qr_payment_frequency": "VARCHAR",
        "mobile_wallet": "VARCHAR",
        "utility_payment_habit": "VARCHAR",
        "mobile_recharge_frequency": "VARCHAR",
        "seasonal_pattern": "TEXT",
        "loan_purpose": "TEXT",
        "esewa_user_id": "VARCHAR",
        "esewa_kyc_verified": "BOOLEAN",
        "kyc_source": "VARCHAR",
        "has_utility_bill": "BOOLEAN",
        "utility_bill_type": "VARCHAR",
        "utility_bill_months": "INTEGER",
        "has_business_registration": "BOOLEAN",
        "references": "JSON",
        "consent": "BOOLEAN",
        "trust_score": "FLOAT",
        "voice_interview_score": "FLOAT",
        "voice_interview_completed": "BOOLEAN",
        "psychometric_traits": "JSON",
        "score_updated_at": "TIMESTAMP",
        "created_at": "TIMESTAMP",
    })
    _ensure_columns("merchant_documents", {
        "id": "INTEGER",
        "merchant_id": "VARCHAR",
        "document_type": "VARCHAR",
        "filename": "VARCHAR",
        "source": "VARCHAR",
        "verified": "BOOLEAN",
        "confidence": "FLOAT",
        "remarks": "TEXT",
        "created_at": "TIMESTAMP",
    })
    _ensure_columns("merchant_reviews", {
        "id": "INTEGER",
        "merchant_id": "VARCHAR",
        "reviewer_name": "VARCHAR",
        "reviewer_type": "VARCHAR",
        "rating": "INTEGER",
        "comment": "TEXT",
        "years_known": "FLOAT",
        "created_at": "TIMESTAMP",
    })
    _ensure_columns("merchant_psychometric_responses", {
        "id": "INTEGER",
        "merchant_id": "VARCHAR",
        "question_id": "VARCHAR",
        "trait": "VARCHAR",
        "answer": "TEXT",
        "question": "TEXT",
        "score": "FLOAT",
        "reason": "TEXT",
        "created_at": "TIMESTAMP",
    })


ensure_database_schema()

# ─── 1. DATA MODEL (The 'Specific Data' requirement) ───
# You need this so the backend knows exactly what to expect from the form
class MerchantReference(BaseModel):
    name: str
    type: str
    phone: Optional[str] = None
    months_known: Optional[int] = None
    payment_consistency: Optional[str] = None
    transactions_completed: Optional[int] = None

class MerchantCreate(BaseModel):
    name: str
    phone: str
    business_name: str
    business_category: str
    years_of_operation: int
    estimated_monthly_income: int
    location: str
    citizenship_number: Optional[str] = None
    national_id_type: Optional[str] = None
    gender: Optional[str] = None
    education_level: Optional[str] = None
    number_of_suppliers: Optional[int] = 0
    monthly_transactions: Optional[int] = 0
    qr_payment_frequency: Optional[str] = None
    mobile_wallet: Optional[str] = None
    utility_payment_habit: Optional[str] = None
    mobile_recharge_frequency: Optional[str] = None
    seasonal_pattern: Optional[str] = None
    loan_purpose: Optional[str] = None
    esewa_user_id: Optional[str] = None
    esewa_kyc_verified: bool = True
    kyc_source: str = 'eSewa'
    has_utility_bill: bool = False
    utility_bill_type: Optional[str] = None
    utility_bill_months: Optional[int] = None
    has_business_registration: bool = False
    references: Optional[List[MerchantReference]] = None
    consent: bool


def merchant_to_dict(row: MerchantDB) -> dict:
    saved_score = float(row.trust_score or row.voice_interview_score or 0.0)
    voice_completed = bool(row.voice_interview_completed)
    data = {
        "id": row.id,
        "name": row.name,
        "phone": row.phone,
        "business_name": row.business_name,
        "business_category": row.business_category,
        "business_type": row.business_category,
        "years_of_operation": row.years_of_operation,
        "years_in_business": float(row.years_of_operation or 0),
        "estimated_monthly_income": row.estimated_monthly_income,
        "estimated_monthly_revenue": float(row.estimated_monthly_income or 0),
        "location": row.location,
        "citizenship_number": row.citizenship_number,
        "national_id_type": row.national_id_type,
        "gender": row.gender,
        "education_level": row.education_level,
        "number_of_suppliers": row.number_of_suppliers,
        "monthly_transactions": row.monthly_transactions,
        "qr_payment_frequency": row.qr_payment_frequency,
        "mobile_wallet": row.mobile_wallet,
        "utility_payment_habit": row.utility_payment_habit,
        "mobile_recharge_frequency": row.mobile_recharge_frequency,
        "seasonal_pattern": row.seasonal_pattern,
        "loan_purpose": row.loan_purpose,
        "esewa_user_id": row.esewa_user_id,
        "esewa_kyc_verified": row.esewa_kyc_verified,
        "kyc_source": row.kyc_source,
        "has_utility_bill": row.has_utility_bill,
        "utility_bill_type": row.utility_bill_type,
        "utility_bill_months": row.utility_bill_months,
        "has_business_registration": row.has_business_registration,
        "references": row.references or [],
        "consent": row.consent,
        "trust_score": round(saved_score, 1),
        "score": round(saved_score, 1),
        "voice_interview_score": round(float(row.voice_interview_score or 0.0), 1),
        "voice_interview_completed": voice_completed,
        "psychometric_traits": row.psychometric_traits or {},
        "confidence_level": "AI Interview" if voice_completed else "Not started",
        "trust_tags": ["Voice Interview Complete"] if voice_completed else [],
        "score_updated_at": row.score_updated_at.isoformat() if row.score_updated_at else None,
        "language_preference": "ne",
        "digital_volume_last_6_months": float((row.estimated_monthly_income or 0) * 6),
        "is_women_led": row.gender == "female",
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }
    return data


def all_merchants(db: Session) -> list[dict]:
    stored = [merchant_to_dict(row) for row in db.query(MerchantDB).order_by(MerchantDB.created_at.desc()).all()]
    return stored


def find_merchant(merchant_id: str, db: Session) -> Optional[dict]:
    sample = next((item for item in MERCHANTS if item["id"] == merchant_id), None)
    if sample:
        return sample
    row = db.query(MerchantDB).filter(MerchantDB.id == merchant_id).first()
    return merchant_to_dict(row) if row else None


def find_merchant_by_esewa_id(esewa_user_id: str, db: Session) -> Optional[dict]:
    row = db.query(MerchantDB).filter(MerchantDB.esewa_user_id == esewa_user_id).first()
    return merchant_to_dict(row) if row else None


def next_merchant_id(db: Session) -> str:
    count = db.query(MerchantDB).count() + 1
    while True:
        merchant_id = f"M{count:03d}"
        exists_in_sample = any(item["id"] == merchant_id for item in MERCHANTS)
        exists_in_db = db.query(MerchantDB).filter(MerchantDB.id == merchant_id).first() is not None
        if not exists_in_sample and not exists_in_db:
            return merchant_id
        count += 1

# ─── 2. THE POST ROUTE (Fixes the 405 Error) ───
@router.post("")
@router.post("/")
def create_merchant(merchant: MerchantCreate, db: Session = Depends(get_db)):
    payload = merchant.dict()
    payload["id"] = next_merchant_id(db)
    payload["references"] = [ref.dict() for ref in merchant.references or []]

    db_merchant = MerchantDB(**payload)
    db.add(db_merchant)
    db.commit()
    db.refresh(db_merchant)

    print(f"DEBUG: Onboarded {db_merchant.name}")
    return {"message": "Merchant created successfully", "id": db_merchant.id}

@router.post("/{merchant_id}/documents")
async def upload_documents(
    merchant_id: str,
    document_types: List[str] = Form(...),
    documents: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    merchant = find_merchant(merchant_id, db)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")

    if len(documents) != len(document_types):
        raise HTTPException(status_code=400, detail="document_types and documents must match")

    upload_folder = Path("static") / "documents" / merchant_id
    upload_folder.mkdir(parents=True, exist_ok=True)

    saved = []
    for doc_file, doc_type in zip(documents, document_types):
        filename = f"{doc_type}_{doc_file.filename}"
        target = upload_folder / filename
        contents = await doc_file.read()
        target.write_bytes(contents)

        document_record = {
            "merchant_id": merchant_id,
            "document_type": doc_type,
            "source": "uploaded",
            "verified": False,
            "confidence": 0.5,
            "remarks": f"saved:{target.name}"
        }
        if db.query(MerchantDB).filter(MerchantDB.id == merchant_id).first():
            db.add(MerchantDocumentDB(
                merchant_id=merchant_id,
                document_type=doc_type,
                filename=target.name,
                **{key: value for key, value in document_record.items() if key not in {"merchant_id", "document_type"}}
            ))
        else:
            DOCUMENTS.setdefault(merchant_id, []).append(document_record)
        saved.append(target.name)

    db.commit()
    return {"message": "Documents uploaded successfully", "uploaded": len(saved), "files": saved}

# ─── 3. THE GET ROUTES (Already in your code) ───
@router.get("")
@router.get("/")
def list_merchants(db: Session = Depends(get_db)):
    return {"merchants": all_merchants(db)}

@router.get("/me")
def get_my_merchant(esewa_id: str, db: Session = Depends(get_db)):
    merchant = find_merchant_by_esewa_id(esewa_id, db)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant profile not found")
    return {"merchant": merchant}

@router.get("/{merchant_id}")
def get_merchant(merchant_id: str, db: Session = Depends(get_db)):
    merchant = find_merchant(merchant_id, db)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    return {"merchant": merchant}

REVIEWS = []

@router.post("/{merchant_id}/review")
def add_review(merchant_id: str, review: MerchantReview, db: Session = Depends(get_db)):
    merchant = find_merchant(merchant_id, db)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")

    review_data = review.dict()
    review_data["merchant_id"] = merchant_id
    stored_merchant = db.query(MerchantDB).filter(MerchantDB.id == merchant_id).first()
    if stored_merchant:
        db.add(MerchantReviewDB(**review_data))
        db.commit()
    else:
        REVIEWS.append(review_data)

        # Sample merchants live only in memory, so keep their vouches in the demo store.
        from app.data.sample_data import ECONOMIC_RELATIONSHIPS

        if merchant_id not in ECONOMIC_RELATIONSHIPS:
            ECONOMIC_RELATIONSHIPS[merchant_id] = []

        ECONOMIC_RELATIONSHIPS[merchant_id].append({
            "merchant_id": merchant_id,
            "partner_id": f"P{len(REVIEWS)}",
            "partner_name": review.reviewer_name,
            "relationship_type": review.reviewer_type,
            "monthly_interactions": 4,
            "average_settlement_days": 10.0,
            "relationship_duration_months": int(review.years_known * 12),
            "trust_score": review.rating / 5.0
        })
    
    return {"message": "Vouch submitted successfully!"}
