from datetime import datetime
from typing import List, Dict
import statistics

from app.utils.helpers import clamp, normalize, calculate_months_between, select_confidence_label
from app.models.merchant import (
    FinancialActivity,
    EconomicRelationship,
    CommunityConnection,
    DocumentUpload,
    PsychometricResponse,
)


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

    confidence_scores = [doc.confidence for doc in documents]
    verified_weight = [1.0 if doc.verified else 0.5 for doc in documents]
    weighted_scores = [score * weight for score, weight in zip(confidence_scores, verified_weight)]
    base = sum(weighted_scores) / len(weighted_scores)

    match_bonus = 0.05 if any(doc.document_type == "citizenship" and merchant_name.lower().split()[0] in doc.remarks.lower() for doc in documents if doc.remarks) else 0.0
    return clamp(base + match_bonus)


def score_psychometric(responses: List[PsychometricResponse]) -> Dict[str, float]:
    traits = {"conscientiousness": [], "risk_aversion": [], "honesty": [], "diligence": []}
    for response in responses:
        if response.trait in traits:
            traits[response.trait].append(response.score)

    aggregated = {}
    for trait, scores in traits.items():
        aggregated[trait] = clamp(sum(scores) / len(scores)) if scores else 0.5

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
    behavior_score = score_behavior(activities)
    digital_score = score_digital_activity(activities, merchant.get("digital_volume_last_6_months", 0.0))
    relationship_score = score_relationships(relationships)
    community_score = score_community(trust_network)
    document_score = score_documents(documents, merchant.get("name", ""))
    psychometric_scores = score_psychometric(psychometrics)

    final_score = clamp(
        behavior_score * 0.28
        + relationship_score * 0.24
        + community_score * 0.18
        + digital_score * 0.16
        + document_score * 0.1
    )

    confidence_value = clamp((document_score * 0.4) + (community_score * 0.3) + (behavior_score * 0.2) + (psychometric_scores["overall"] * 0.1))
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
        risk_indicators.append("Psychometric profile indicates moderate risk aversion or low diligence")

    manual_review = confidence_value < 0.55 or len(risk_indicators) >= 2
    review_recommendation = "Manual review recommended" if manual_review else "Standard trust approval path"

    explainability = {
        "behavior": f"Payment punctuality and consistency produced a score of {behavior_score:.2f}",
        "relationships": f"Supplier/cooperative trust and settlement reliability produced a score of {relationship_score:.2f}",
        "community": f"Community references and trust diversity produced a score of {community_score:.2f}",
        "digital_activity": f"QR and wallet usage produced a score of {digital_score:.2f}",
        "documents": f"Verification confidence produced a score of {document_score:.2f}",
        "psychometric": f"Psychometric traits produced an overall score of {psychometric_scores['overall']:.2f}",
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
        "risk_indicators": risk_indicators,
        "review_recommendation": review_recommendation,
        "explainability": explainability,
        "psychometric_traits": psychometric_scores,
    }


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
