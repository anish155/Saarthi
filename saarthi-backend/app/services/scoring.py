from datetime import datetime
from typing import Any, Dict, List, Optional
import statistics

from app.utils.helpers import clamp, select_confidence_label
from app.models.merchant import (
    FinancialActivity,
    EconomicRelationship,
    CommunityConnection,
    DocumentUpload,
    PsychometricResponse,
)


FREQUENCY_SCORES = {
    "daily": 1.0,
    "weekly": 0.75,
    "monthly": 0.45,
    "rarely": 0.2,
    "never": 0.0,
}

UTILITY_PAYMENT_SCORES = {
    "on_time": 0.92,
    "late": 0.45,
    "unpaid": 0.15,
    "none": 0.15,
}

PAYMENT_CONSISTENCY_SCORES = {
    "always": 0.92,
    "mostly": 0.78,
    "sometimes": 0.48,
    "often": 0.22,
}

SETTLEMENT_DAYS_BY_CONSISTENCY = {
    "always": 5.0,
    "mostly": 10.0,
    "sometimes": 20.0,
    "often": 30.0,
}

REFERENCE_TYPE_TO_ROLE = {
    "supplier": "merchant",
    "landlord": "guarantor",
    "cooperative": "cooperative_member",
    "merchant": "merchant",
    "neighbor": "merchant",
}

RELATIONSHIP_TYPE_ALIASES = {
    "merchant": "neighbor",
    "nearby_merchant": "neighbor",
}


def _key(value: Any) -> str:
    return str(value or "").strip().lower().replace(" ", "_").replace("-", "_")


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or value == "":
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _safe_int(value: Any, default: int = 0) -> int:
    return int(_safe_float(value, float(default)))


def _score_frequency(value: Any) -> float:
    return FREQUENCY_SCORES.get(_key(value), 0.0)


def _score_utility_payment(value: Any) -> float:
    return UTILITY_PAYMENT_SCORES.get(_key(value), 0.0)


def _score_payment_consistency(value: Any) -> float:
    return PAYMENT_CONSISTENCY_SCORES.get(_key(value), 0.6)


def _reference_payloads(merchant: Dict) -> List[Dict[str, Any]]:
    references = merchant.get("references") or []
    payloads = []
    for reference in references:
        if hasattr(reference, "dict"):
            reference = reference.dict()
        if not isinstance(reference, dict):
            continue

        name = str(reference.get("name") or "").strip()
        phone = str(reference.get("phone") or "").strip()
        months_known = _safe_int(reference.get("months_known"))
        transactions = _safe_int(reference.get("transactions_completed"))
        if not any([name, phone, months_known, transactions]):
            continue

        payloads.append(reference)
    return payloads


def _average_reference_consistency(references: List[Dict[str, Any]]) -> float:
    if not references:
        return 0.0
    return clamp(sum(_score_payment_consistency(ref.get("payment_consistency")) for ref in references) / len(references))


def _business_years(merchant: Dict) -> float:
    return _safe_float(
        merchant.get("years_in_business", merchant.get("years_of_operation", 0.0))
    )


def _monthly_income(merchant: Dict) -> float:
    return _safe_float(
        merchant.get("estimated_monthly_revenue", merchant.get("estimated_monthly_income", 0.0))
    )


def derive_relationships_from_onboarding(merchant: Dict) -> List[EconomicRelationship]:
    relationships = []
    merchant_id = merchant.get("id") or merchant.get("merchant_id") or "UNKNOWN"

    for index, reference in enumerate(_reference_payloads(merchant), start=1):
        months_known = max(_safe_int(reference.get("months_known")), 1)
        transactions = max(_safe_int(reference.get("transactions_completed")), 0)
        consistency_key = _key(reference.get("payment_consistency"))
        monthly_interactions = max(1, min(12, round(transactions / months_known))) if transactions else 1
        trust_score = clamp(
            _score_payment_consistency(consistency_key)
            + clamp(months_known / 36.0) * 0.05
            + clamp(transactions / 50.0) * 0.05
        )
        relationship_type = RELATIONSHIP_TYPE_ALIASES.get(_key(reference.get("type")), _key(reference.get("type")) or "neighbor")

        relationships.append(EconomicRelationship(
            merchant_id=str(merchant_id),
            partner_id=f"FORM{index}",
            partner_name=str(reference.get("name") or reference.get("phone") or f"Reference {index}"),
            relationship_type=relationship_type,
            monthly_interactions=monthly_interactions,
            average_settlement_days=SETTLEMENT_DAYS_BY_CONSISTENCY.get(consistency_key, 15.0),
            relationship_duration_months=months_known,
            trust_score=trust_score,
        ))

    return relationships


def derive_community_from_onboarding(merchant: Dict) -> List[CommunityConnection]:
    community = []
    merchant_id = merchant.get("id") or merchant.get("merchant_id") or "UNKNOWN"

    for index, reference in enumerate(_reference_payloads(merchant), start=1):
        reference_type = _key(reference.get("type")) or "merchant"
        trust_value = clamp(
            _score_payment_consistency(reference.get("payment_consistency"))
            + clamp(_safe_int(reference.get("months_known")) / 36.0) * 0.04
            + clamp(_safe_int(reference.get("transactions_completed")) / 50.0) * 0.04
        )
        community.append(CommunityConnection(
            merchant_id=str(merchant_id),
            reference_id=f"FORMC{index}",
            reference_name=str(reference.get("name") or reference.get("phone") or f"Reference {index}"),
            reference_role=REFERENCE_TYPE_TO_ROLE.get(reference_type, "merchant"),
            trust_value=trust_value,
            relationship_diversity=RELATIONSHIP_TYPE_ALIASES.get(reference_type, reference_type),
        ))

    return community


def score_onboarding_behavior(merchant: Dict) -> float:
    references = _reference_payloads(merchant)
    years_score = clamp(_business_years(merchant) / 5.0)
    income_score = clamp(_monthly_income(merchant) / 80000.0)
    supplier_score = clamp(max(_safe_int(merchant.get("number_of_suppliers")), len([ref for ref in references if _key(ref.get("type")) == "supplier"])) / 4.0)
    utility_score = _score_utility_payment(merchant.get("utility_payment_habit"))
    recharge_score = _score_frequency(merchant.get("mobile_recharge_frequency"))
    reference_score = _average_reference_consistency(references)

    if not any([years_score, income_score, supplier_score, utility_score, recharge_score, reference_score]):
        return 0.0

    return clamp(
        years_score * 0.24
        + utility_score * 0.24
        + reference_score * 0.22
        + supplier_score * 0.14
        + recharge_score * 0.08
        + income_score * 0.08
    )


def score_digital_activity_from_form(merchant: Dict) -> float:
    digital_volume = _safe_float(merchant.get("digital_volume_last_6_months"), _monthly_income(merchant) * 6.0)
    qr_score = _score_frequency(merchant.get("qr_payment_frequency"))
    wallet_score = _score_frequency(merchant.get("mobile_wallet"))
    recharge_score = _score_frequency(merchant.get("mobile_recharge_frequency"))
    volume_score = clamp(digital_volume / 600000.0)
    kyc_score = 0.85 if merchant.get("esewa_user_id") or merchant.get("esewa_kyc_verified") else 0.0

    if not any([qr_score, wallet_score, recharge_score, volume_score, kyc_score]):
        return 0.0

    return clamp(
        qr_score * 0.34
        + wallet_score * 0.24
        + volume_score * 0.2
        + recharge_score * 0.12
        + kyc_score * 0.1
    )


def score_form_verification(merchant: Dict) -> float:
    signals = []
    if merchant.get("citizenship_number") or merchant.get("national_id_type"):
        signals.append(0.72)
    if merchant.get("has_utility_bill") or merchant.get("utility_bill_type") or _safe_int(merchant.get("utility_bill_months")):
        signals.append(0.66)
    if merchant.get("has_business_registration"):
        signals.append(0.7)
    if merchant.get("esewa_kyc_verified"):
        signals.append(0.75)

    if not signals:
        return 0.0

    coverage = clamp(len(signals) / 4.0)
    return clamp((sum(signals) / len(signals)) * 0.85 + coverage * 0.15)


def derive_ai_question_trait_scores(merchant: Dict) -> Dict[str, float]:
    references = _reference_payloads(merchant)
    years_score = clamp(_business_years(merchant) / 5.0)
    income_score = clamp(_monthly_income(merchant) / 80000.0)
    reference_score = _average_reference_consistency(references)
    utility_score = _score_utility_payment(merchant.get("utility_payment_habit"))
    verification_score = score_form_verification(merchant)
    digital_habit = clamp((
        _score_frequency(merchant.get("qr_payment_frequency"))
        + _score_frequency(merchant.get("mobile_wallet"))
        + _score_frequency(merchant.get("mobile_recharge_frequency"))
    ) / 3.0)
    planning_score = 0.7 if merchant.get("loan_purpose") else 0.0
    seasonal_awareness = 0.65 if merchant.get("seasonal_pattern") else 0.0
    supplier_score = clamp(max(_safe_int(merchant.get("number_of_suppliers")), len(references)) / 4.0)

    if not any([
        years_score,
        income_score,
        reference_score,
        utility_score,
        verification_score,
        digital_habit,
        planning_score,
        seasonal_awareness,
        supplier_score,
    ]):
        return {}

    return {
        "conscientiousness": clamp(utility_score * 0.4 + reference_score * 0.4 + digital_habit * 0.2),
        "risk_aversion": clamp(years_score * 0.35 + planning_score * 0.25 + seasonal_awareness * 0.2 + income_score * 0.2),
        "honesty": clamp(verification_score * 0.62 + (0.2 if merchant.get("consent") else 0.0) + (0.18 if merchant.get("esewa_kyc_verified") else 0.0)),
        "diligence": clamp(years_score * 0.28 + digital_habit * 0.24 + supplier_score * 0.2 + income_score * 0.18 + reference_score * 0.1),
    }


def _dedupe_relationships(relationships: List[EconomicRelationship]) -> List[EconomicRelationship]:
    seen = set()
    deduped = []
    for relationship in relationships:
        key = (
            relationship.merchant_id,
            relationship.partner_name.strip().lower(),
            relationship.relationship_type.strip().lower(),
            relationship.relationship_duration_months,
        )
        if key in seen:
            continue
        seen.add(key)
        deduped.append(relationship)
    return deduped


def _dedupe_community(community: List[CommunityConnection]) -> List[CommunityConnection]:
    seen = set()
    deduped = []
    for connection in community:
        key = (
            connection.merchant_id,
            connection.reference_name.strip().lower(),
            connection.reference_role.strip().lower(),
        )
        if key in seen:
            continue
        seen.add(key)
        deduped.append(connection)
    return deduped


def score_behavior(activities: List[FinancialActivity]) -> float:
    if not activities:
        return 0.0

    punctual_scores = [1.0 if activity.is_on_time else 0.0 for activity in activities]
    punctuality = sum(punctual_scores) / len(punctual_scores)

    categories = {activity.category for activity in activities}
    diversity = clamp(len(categories) / 5.0)

    dates = sorted([activity.date for activity in activities])
    gaps = []
    for i in range(1, len(dates)):
        gaps.append((dates[i] - dates[i - 1]).days)
    consistency = 0.5
    if gaps:
        mean_gap = statistics.mean(gaps)
        std_dev = statistics.stdev(gaps) if len(gaps) > 1 else 0
        consistency = clamp(1.0 - (std_dev / max(mean_gap, 1)))

    recency = 1.0 if (datetime.now() - dates[-1]).days <= 30 else 0.7

    return clamp(punctuality * 0.45 + consistency * 0.35 + diversity * 0.15 + recency * 0.05)


def score_digital_activity(activities: List[FinancialActivity], digital_volume: float) -> float:
    if not activities:
        return 0.0

    qr_payments = [a for a in activities if a.category == "qr_payment"]
    qr_ratio = clamp(len(qr_payments) / len(activities))
    volume_score = clamp(digital_volume / 600000.0)

    channel_diversity = len({a.channel for a in activities})
    channel_score = clamp(channel_diversity / 4.0)

    return clamp(qr_ratio * 0.45 + volume_score * 0.4 + channel_score * 0.15)


def score_relationships(relationships: List[EconomicRelationship]) -> float:
    if not relationships:
        return 0.0

    trust_values = [rel.trust_score for rel in relationships]
    average_trust = sum(trust_values) / len(trust_values)

    duration_scores = [clamp(rel.relationship_duration_months / 36.0) for rel in relationships]
    frequency_scores = [clamp(rel.monthly_interactions / 12.0) for rel in relationships]
    settlement_scores = [clamp(1.0 - (rel.average_settlement_days / 30.0)) for rel in relationships]

    duration = sum(duration_scores) / len(duration_scores)
    frequency = sum(frequency_scores) / len(frequency_scores)
    settlement = sum(settlement_scores) / len(settlement_scores)

    diversity = clamp(len({rel.relationship_type for rel in relationships}) / 4.0)

    return clamp(average_trust * 0.4 + duration * 0.2 + frequency * 0.2 + settlement * 0.1 + diversity * 0.1)


def score_community(trust_network: List[CommunityConnection]) -> float:
    if not trust_network:
        return 0.0

    values = [node.trust_value for node in trust_network]
    average_trust = sum(values) / len(values)
    diversity = clamp(len({node.relationship_diversity for node in trust_network if node.relationship_diversity}) / 4.0)
    reference_variation = statistics.pstdev(values) if len(values) > 1 else 0.0
    balance = clamp(1.0 - reference_variation)

    return clamp(average_trust * 0.5 + diversity * 0.3 + balance * 0.2)


def score_documents(documents: List[DocumentUpload], merchant_name: str) -> float:
    if not documents:
        return 0.0

    evidence_scores = []
    required_types = {"citizenship", "utility_bill", "business_registration"}
    for doc in documents:
        doc_type = _key(doc.document_type)
        source = _key(doc.source)
        if doc.verified:
            evidence_scores.append(clamp(doc.confidence))
        elif source == "uploaded":
            evidence_floor = 0.62 if doc_type in required_types else 0.55
            evidence_scores.append(max(clamp(doc.confidence * 0.75), evidence_floor))
        elif source == "phone_photo":
            evidence_scores.append(max(clamp(doc.confidence * 0.65), 0.45))
        else:
            evidence_scores.append(clamp(doc.confidence * 0.6))

    base = sum(evidence_scores) / len(evidence_scores)
    coverage_bonus = clamp(len({_key(doc.document_type) for doc in documents} & required_types) / len(required_types)) * 0.1

    merchant_name_parts = merchant_name.lower().split()
    first_name = merchant_name_parts[0] if merchant_name_parts else ""
    match_bonus = 0.05 if first_name and any(doc.document_type == "citizenship" and first_name in doc.remarks.lower() for doc in documents if doc.remarks) else 0.0
    return clamp(base + coverage_bonus + match_bonus)


def score_psychometric(responses: List[PsychometricResponse], merchant: Optional[Dict] = None) -> Dict[str, float]:
    traits = {"conscientiousness": [], "risk_aversion": [], "honesty": [], "diligence": []}
    for response in responses:
        if response.trait in traits:
            traits[response.trait].append(response.score)

    derived_traits = derive_ai_question_trait_scores(merchant or {})
    aggregated = {}
    for trait, scores in traits.items():
        aggregated[trait] = clamp(sum(scores) / len(scores)) if scores else derived_traits.get(trait, 0.5)

    overall = clamp(
        aggregated["conscientiousness"] * 0.35
        + aggregated["honesty"] * 0.35
        + aggregated["risk_aversion"] * 0.15
        + aggregated["diligence"] * 0.15
    )
    aggregated["overall"] = overall
    return aggregated


def evaluate_trust_profile(
    merchant: Dict,
    activities: List[FinancialActivity],
    relationships: List[EconomicRelationship],
    trust_network: List[CommunityConnection],
    documents: List[DocumentUpload],
    psychometrics: List[PsychometricResponse],
) -> Dict[str, object]:
    relationships = _dedupe_relationships(relationships + derive_relationships_from_onboarding(merchant))
    trust_network = _dedupe_community(trust_network + derive_community_from_onboarding(merchant))

    behavior_score = max(score_behavior(activities), score_onboarding_behavior(merchant))
    digital_score = max(score_digital_activity(activities, merchant.get("digital_volume_last_6_months", 0.0)), score_digital_activity_from_form(merchant))
    relationship_score = score_relationships(relationships)
    community_score = score_community(trust_network)
    document_score = max(score_documents(documents, merchant.get("name", "")), score_form_verification(merchant))
    psychometric_scores = score_psychometric(psychometrics, merchant)

    final_score = clamp(
        behavior_score * 0.24
        + relationship_score * 0.22
        + community_score * 0.16
        + digital_score * 0.14
        + document_score * 0.12
        + psychometric_scores["overall"] * 0.12
    )

    confidence_value = clamp(
        document_score * 0.32
        + community_score * 0.22
        + relationship_score * 0.18
        + behavior_score * 0.14
        + psychometric_scores["overall"] * 0.14
    )
    confidence_label = select_confidence_label(confidence_value)

    risk_indicators = []
    if behavior_score < 0.5:
        risk_indicators.append("Irregular payment timing or low consistency")
    if relationship_score < 0.55:
        risk_indicators.append("Limited supplier or economic relationship strength")
    if community_score < 0.5:
        risk_indicators.append("Low community trust diversity")
    if document_score < 0.6:
        risk_indicators.append("Weak document verification confidence")
    if psychometric_scores["overall"] < 0.6:
        risk_indicators.append("AI interview or psychometric signals need more confidence")

    manual_review = confidence_value < 0.55 or len(risk_indicators) >= 2
    review_recommendation = "Manual review recommended" if manual_review else "Standard trust approval path"

    explainability = {
        "behavior": f"Payment punctuality and consistency produced a score of {behavior_score:.2f}",
        "relationships": f"Supplier/cooperative trust and settlement reliability produced a score of {relationship_score:.2f}",
        "community": f"Community references and trust diversity produced a score of {community_score:.2f}",
        "digital_activity": f"QR and wallet usage produced a score of {digital_score:.2f}",
        "documents": f"Verification confidence produced a score of {document_score:.2f}",
        "psychometric": f"AI question and psychometric traits produced an overall score of {psychometric_scores['overall']:.2f}",
    }

    return {
        "merchant_id": merchant.get("id"),
        "merchant_name": merchant.get("name"),
        "trust_score": {
            "value": round(final_score * 100, 1),
            "tier": determine_tier(final_score),
            "confidence_label": confidence_label,
            "confidence_value": round(confidence_value * 100, 1),
        },
        "component_scores": {
            "behavior": round(behavior_score * 100, 1),
            "relationship": round(relationship_score * 100, 1),
            "community": round(community_score * 100, 1),
            "digital_activity": round(digital_score * 100, 1),
            "verification": round(document_score * 100, 1),
            "psychometric": round(psychometric_scores["overall"] * 100, 1),
        },
        "trust_tags": build_trust_tags(merchant, relationship_score, digital_score, document_score, psychometric_scores["overall"]),
        "risk_indicators": risk_indicators,
        "manual_review_recommended": manual_review,
        "review_recommendation": review_recommendation,
        "explainability": explainability,
        "psychometric_traits": psychometric_scores,
    }


def build_trust_tags(
    merchant: Dict,
    relationship_score: float,
    digital_score: float,
    document_score: float,
    psychometric_score: float,
) -> List[str]:
    tags = []
    if document_score >= 0.65:
        tags.append("Documents Uploaded")
    if relationship_score >= 0.7:
        tags.append("Strong Vouches")
    if digital_score >= 0.65:
        tags.append("Active eSewa Use")
    if psychometric_score >= 0.7:
        tags.append("AI Interview Aligned")
    if merchant.get("is_women_led") or merchant.get("gender") == "female":
        tags.append("Women-Led")
    return tags


def determine_tier(score: float) -> str:
    if score >= 0.85:
        return "EXCELLENT"
    if score >= 0.7:
        return "GOOD"
    if score >= 0.55:
        return "FAIR"
    if score >= 0.4:
        return "POOR"
    return "VERY_POOR"
