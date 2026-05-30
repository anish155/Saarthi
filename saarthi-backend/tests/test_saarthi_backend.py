from app.services.scoring import evaluate_trust_profile
from app.data.sample_data import (
    MERCHANTS,
    FINANCIAL_ACTIVITIES,
    ECONOMIC_RELATIONSHIPS,
    COMMUNITY_GRAPH,
    DOCUMENTS,
    PSYCHOMETRIC_RESPONSES,
)
from app.models.merchant import (
    FinancialActivity,
    EconomicRelationship,
    CommunityConnection,
    DocumentUpload,
    PsychometricResponse,
)


def test_evaluate_trust_profile_s001():
    merchant = next((item for item in MERCHANTS if item["id"] == "S001"), None)
    activities = [FinancialActivity(**payload) for payload in FINANCIAL_ACTIVITIES["S001"]]
    relationships = [EconomicRelationship(**payload) for payload in ECONOMIC_RELATIONSHIPS["S001"]]
    community = [CommunityConnection(**payload) for payload in COMMUNITY_GRAPH["S001"]]
    documents = [DocumentUpload(**payload) for payload in DOCUMENTS["S001"]]
    psychometrics = [PsychometricResponse(**payload) for payload in PSYCHOMETRIC_RESPONSES["S001"]]

    result = evaluate_trust_profile(
        merchant=merchant,
        activities=activities,
        relationships=relationships,
        trust_network=community,
        documents=documents,
        psychometrics=psychometrics,
    )

    assert result["merchant_id"] == "S001"
    assert 0 <= result["trust_score"]["value"] <= 100
    assert result["trust_score"]["tier"] in ["EXCELLENT", "GOOD", "FAIR", "POOR", "VERY_POOR"]
    assert "risk_indicators" in result
    assert "review_recommendation" in result
