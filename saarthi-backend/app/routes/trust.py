from typing import List
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.merchant import (
    CommunityConnection,
    DocumentUpload,
    EconomicRelationship,
    FinancialActivity,
    MerchantRequest,
    PsychometricResponse,
)
from app.data.sample_data import (
    MERCHANTS,
    FINANCIAL_ACTIVITIES,
    ECONOMIC_RELATIONSHIPS,
    COMMUNITY_GRAPH,
    DOCUMENTS,
    PSYCHOMETRIC_RESPONSES,
)
from app.services.scoring import evaluate_trust_profile
from app.routes.merchants import (
    MerchantDB,
    MerchantDocumentDB,
    MerchantPsychometricDB,
    MerchantReviewDB,
    merchant_to_dict,
)

router = APIRouter()

@router.post("/evaluate")
def evaluate_trust(request: MerchantRequest, db: Session = Depends(get_db)):
    merchant = next((item for item in MERCHANTS if item["id"] == request.merchant_id), None)
    db_merchant = None
    if merchant is None:
        db_merchant = db.query(MerchantDB).filter(MerchantDB.id == request.merchant_id).first()
        merchant = merchant_to_dict(db_merchant) if db_merchant else None
    if merchant is None:
        raise HTTPException(status_code=404, detail="Merchant not found")
    if merchant.get('esewa_user_id') is None:
        raise HTTPException(status_code=403, detail="Only eSewa merchants may be evaluated.")

    activities = [FinancialActivity(**payload) for payload in FINANCIAL_ACTIVITIES.get(request.merchant_id, [])]
    relationship_payloads = list(ECONOMIC_RELATIONSHIPS.get(request.merchant_id, []))
    if db_merchant:
        for review in db.query(MerchantReviewDB).filter(MerchantReviewDB.merchant_id == request.merchant_id).all():
            relationship_payloads.append({
                "merchant_id": request.merchant_id,
                "partner_id": f"R{review.id}",
                "partner_name": review.reviewer_name,
                "relationship_type": review.reviewer_type,
                "monthly_interactions": 4,
                "average_settlement_days": 10.0,
                "relationship_duration_months": int(review.years_known * 12),
                "trust_score": review.rating / 5.0,
            })
    relationships = [EconomicRelationship(**payload) for payload in relationship_payloads]
    community = [CommunityConnection(**payload) for payload in COMMUNITY_GRAPH.get(request.merchant_id, [])]
    document_payloads = list(DOCUMENTS.get(request.merchant_id, []))
    if db_merchant:
        for doc in db.query(MerchantDocumentDB).filter(MerchantDocumentDB.merchant_id == request.merchant_id).all():
            document_payloads.append({
                "merchant_id": doc.merchant_id,
                "document_type": doc.document_type,
                "source": doc.source,
                "verified": doc.verified,
                "confidence": doc.confidence,
                "remarks": doc.remarks,
            })
    documents = [DocumentUpload(**payload) for payload in document_payloads]
    psychometric_payloads = list(PSYCHOMETRIC_RESPONSES.get(request.merchant_id, []))
    if db_merchant:
        for response in db.query(MerchantPsychometricDB).filter(MerchantPsychometricDB.merchant_id == request.merchant_id).all():
            psychometric_payloads.append({
                "merchant_id": response.merchant_id,
                "question_id": response.question_id,
                "trait": response.trait,
                "answer": response.answer,
                "score": response.score,
            })
    psychometrics = [PsychometricResponse(**payload) for payload in psychometric_payloads]

    result = evaluate_trust_profile(
        merchant=merchant,
        activities=activities,
        relationships=relationships,
        trust_network=community,
        documents=documents,
        psychometrics=psychometrics,
    )

    return result
