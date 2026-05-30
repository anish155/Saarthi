from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from app.data.sample_data import MERCHANTS # This is your temporary list

router = APIRouter()

# ─── 1. DATA MODEL (The 'Specific Data' requirement) ───
# You need this so the backend knows exactly what to expect from the form
class MerchantCreate(BaseModel):
    name: str
    phone: str
    business_name: str
    business_category: str
    years_of_operation: int
    estimated_monthly_income: int
    location: str
    consent: bool

# ─── 2. THE POST ROUTE (Fixes the 405 Error) ───
@router.post("/")
def create_merchant(merchant: MerchantCreate):
    # Convert Pydantic model to a dictionary
    new_merchant = merchant.dict()
    
    # Generate a simple ID for the demo
    new_merchant["id"] = f"M00{len(MERCHANTS) + 1}"
    
    # Add it to the list in memory (so you can see it in the 'Merchants' tab)
    MERCHANTS.append(new_merchant)
    
    print(f"DEBUG: Onboarded {new_merchant['name']}")
    return {"message": "Merchant created successfully", "id": new_merchant["id"]}

# ─── 3. THE GET ROUTES (Already in your code) ───
@router.get("/")
def list_merchants():
    return {"merchants": MERCHANTS}

@router.get("/{merchant_id}")
def get_merchant(merchant_id: str):
    merchant = next((item for item in MERCHANTS if item["id"] == merchant_id), None)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    return {"merchant": merchant}

REVIEWS = []

@router.post("/{merchant_id}/review")
def add_review(merchant_id: str, review: MerchantReview):
    review_data = review.dict()
    REVIEWS.append(review_data)
    
    # Logic: To make the demo look good, we add a "Relationship" 
    # to the merchant's profile whenever a review is submitted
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