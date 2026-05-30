from typing import List
from fastapi import APIRouter, HTTPException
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

router = APIRouter()

@router.post("/evaluate")
def evaluate_trust(request: MerchantRequest):
    merchant = next((item for item in MERCHANTS if item["id"] == request.merchant_id), None)
    if merchant is None:
        raise HTTPException(status_code=404, detail="Merchant not found")

    activities = [FinancialActivity(**payload) for payload in FINANCIAL_ACTIVITIES.get(request.merchant_id, [])]
    relationships = [EconomicRelationship(**payload) for payload in ECONOMIC_RELATIONSHIPS.get(request.merchant_id, [])]
    community = [CommunityConnection(**payload) for payload in COMMUNITY_GRAPH.get(request.merchant_id, [])]
    documents = [DocumentUpload(**payload) for payload in DOCUMENTS.get(request.merchant_id, [])]
    psychometrics = [PsychometricResponse(**payload) for payload in PSYCHOMETRIC_RESPONSES.get(request.merchant_id, [])]

    result = evaluate_trust_profile(
        merchant=merchant,
        activities=activities,
        relationships=relationships,
        trust_network=community,
        documents=documents,
        psychometrics=psychometrics,
    )

    return result
