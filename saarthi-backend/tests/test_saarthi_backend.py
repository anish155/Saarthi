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


def test_onboarded_merchant_form_vouch_and_ai_question_signals():
    merchant = {
        "id": "M999",
        "name": "Demo Merchant",
        "years_of_operation": 5,
        "estimated_monthly_income": 65000,
        "citizenship_number": "12345",
        "esewa_user_id": "demo@esewa",
        "esewa_kyc_verified": True,
        "consent": True,
        "number_of_suppliers": 1,
        "qr_payment_frequency": "daily",
        "mobile_wallet": "weekly",
        "utility_payment_habit": "on_time",
        "mobile_recharge_frequency": "weekly",
        "seasonal_pattern": "festival high",
        "loan_purpose": "buy inventory",
        "references": [
            {
                "name": "Kathmandu Supplier",
                "type": "supplier",
                "months_known": 24,
                "payment_consistency": "always",
                "transactions_completed": 40,
            }
        ],
    }
    documents = [
        DocumentUpload(merchant_id="M999", document_type="citizenship", source="uploaded", verified=False, confidence=0.5),
        DocumentUpload(merchant_id="M999", document_type="utility_bill", source="uploaded", verified=False, confidence=0.5),
        DocumentUpload(merchant_id="M999", document_type="business_registration", source="uploaded", verified=False, confidence=0.5),
    ]
    vouches = [
        EconomicRelationship(
            merchant_id="M999",
            partner_id="R1",
            partner_name="Local Wholesaler",
            relationship_type="supplier",
            monthly_interactions=4,
            average_settlement_days=10.0,
            relationship_duration_months=24,
            trust_score=1.0,
        )
    ]

    result = evaluate_trust_profile(
        merchant=merchant,
        activities=[],
        relationships=vouches,
        trust_network=[],
        documents=documents,
        psychometrics=[],
    )

    assert result["trust_score"]["value"] >= 70
    assert result["component_scores"]["relationship"] > 60
    assert result["component_scores"]["community"] > 60
    assert result["component_scores"]["digital_activity"] > 60
    assert result["component_scores"]["psychometric"] > 60
    assert result["risk_indicators"] == []
