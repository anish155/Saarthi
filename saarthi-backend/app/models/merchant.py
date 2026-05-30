from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Optional

class FinancialActivity(BaseModel):
    merchant_id: str
    category: str  # "utility", "airtime", "wallet", "qr_payment"
    amount: float
    date: datetime
    is_on_time: bool
    channel: str  # "eSewa", "mobile_wallet", "cash", "bank_transfer"
    description: Optional[str] = None

class EconomicRelationship(BaseModel):
    merchant_id: str
    partner_id: str
    partner_name: str
    relationship_type: str  # "supplier", "landlord", "cooperative", "neighbor"
    monthly_interactions: int
    average_settlement_days: float
    relationship_duration_months: int
    trust_score: float = Field(ge=0.0, le=1.0)

class CommunityConnection(BaseModel):
    merchant_id: str
    reference_id: str
    reference_name: str
    reference_role: str  # "merchant", "guarantor", "cooperative_member"
    trust_value: float = Field(ge=0.0, le=1.0)
    relationship_diversity: Optional[str] = None

class DocumentUpload(BaseModel):
    merchant_id: str
    document_type: str  # "citizenship", "utility_bill", "rental_agreement", "transaction_screenshot"
    source: str  # "uploaded", "phone_photo"
    verified: bool
    confidence: float = Field(ge=0.0, le=1.0)
    remarks: Optional[str] = None

class PsychometricResponse(BaseModel):
    merchant_id: str
    question_id: str
    trait: str  # "conscientiousness", "risk_aversion", "honesty", "diligence"
    answer: str
    score: float = Field(ge=0.0, le=1.0)

class MerchantProfile(BaseModel):
    id: str
    name: str
    business_type: str
    location: str
    phone: str
    language_preference: str = "ne"
    years_in_business: float
    estimated_monthly_revenue: float
    seasonal_pattern: Optional[str] = None
    loan_purpose: Optional[str] = None
    education_level: Optional[str] = None
    family_dependents: Optional[int] = None
    digital_volume_last_6_months: float
    is_women_led: bool = False
    created_at: datetime

class MerchantRequest(BaseModel):
    merchant_id: str

class MerchantReview(BaseModel):
    merchant_id: str
    reviewer_name: str
    reviewer_type: str  # "supplier", "landlord", "neighbor"
    rating: int  # 1-5
    comment: str
    years_known: float
