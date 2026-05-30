from datetime import datetime

MERCHANTS = [
    {
        "id": "S001",
        "name": "Sita Tea Corner",
        "business_type": "tea_shop",
        "location": "Kathmandu",
        "phone": "+977-9841230001",
        "language_preference": "ne",
        "years_in_business": 4.5,
        "estimated_monthly_revenue": 85000.0,
        "seasonal_pattern": "winter peak, monsoon slow",
        "loan_purpose": "stock purchase and repairs",
        "education_level": "high_school",
        "family_dependents": 5,
        "digital_volume_last_6_months": 420000.0,
        "is_women_led": True,
        "created_at": "2023-01-10T09:00:00"
    },
    {
        "id": "S002",
        "name": "Ramesh Vegetable Vendor",
        "business_type": "vendor",
        "location": "Lalitpur",
        "phone": "+977-9841230002",
        "language_preference": "ne",
        "years_in_business": 6.0,
        "estimated_monthly_revenue": 105000.0,
        "seasonal_pattern": "harvest season high",
        "loan_purpose": "cold storage expansion",
        "education_level": "secondary",
        "family_dependents": 3,
        "digital_volume_last_6_months": 540000.0,
        "is_women_led": False,
        "created_at": "2022-06-20T08:30:00"
    }
]

FINANCIAL_ACTIVITIES = {
    "S001": [
        {"merchant_id": "S001", "category": "utility", "amount": 1300.0, "date": "2024-05-01T10:00:00", "is_on_time": True, "channel": "mobile_wallet", "description": "electricity bill"},
        {"merchant_id": "S001", "category": "utility", "amount": 750.0, "date": "2024-04-01T09:40:00", "is_on_time": True, "channel": "mobile_wallet", "description": "water bill"},
        {"merchant_id": "S001", "category": "qr_payment", "amount": 2500.0, "date": "2024-05-10T12:30:00", "is_on_time": True, "channel": "eSewa", "description": "customer QR sales"},
        {"merchant_id": "S001", "category": "airtime", "amount": 450.0, "date": "2024-05-05T08:20:00", "is_on_time": True, "channel": "mobile_wallet", "description": "mobile recharge"},
        {"merchant_id": "S001", "category": "qr_payment", "amount": 2700.0, "date": "2024-04-15T13:10:00", "is_on_time": True, "channel": "eSewa", "description": "customer QR sales"},
    ],
    "S002": [
        {"merchant_id": "S002", "category": "utility", "amount": 1800.0, "date": "2024-05-03T11:15:00", "is_on_time": True, "channel": "mobile_wallet", "description": "electricity bill"},
        {"merchant_id": "S002", "category": "utility", "amount": 980.0, "date": "2024-04-03T10:05:00", "is_on_time": True, "channel": "mobile_wallet", "description": "water bill"},
        {"merchant_id": "S002", "category": "qr_payment", "amount": 5200.0, "date": "2024-05-11T14:50:00", "is_on_time": True, "channel": "eSewa", "description": "customer sales"},
        {"merchant_id": "S002", "category": "airtime", "amount": 680.0, "date": "2024-05-06T09:30:00", "is_on_time": True, "channel": "mobile_wallet", "description": "mobile recharge"},
        {"merchant_id": "S002", "category": "qr_payment", "amount": 5100.0, "date": "2024-04-16T15:20:00", "is_on_time": False, "channel": "eSewa", "description": "customer sales"},
    ]
}

ECONOMIC_RELATIONSHIPS = {
    "S001": [
        {"merchant_id": "S001", "partner_id": "P001", "partner_name": "Hari Supply Co.", "relationship_type": "supplier", "monthly_interactions": 8, "average_settlement_days": 12.0, "relationship_duration_months": 24, "trust_score": 0.92},
        {"merchant_id": "S001", "partner_id": "P002", "partner_name": "Laxmi Cooperative", "relationship_type": "cooperative", "monthly_interactions": 4, "average_settlement_days": 7.0, "relationship_duration_months": 18, "trust_score": 0.87},
    ],
    "S002": [
        {"merchant_id": "S002", "partner_id": "P003", "partner_name": "Mohan Transport", "relationship_type": "supplier", "monthly_interactions": 10, "average_settlement_days": 14.0, "relationship_duration_months": 30, "trust_score": 0.88},
        {"merchant_id": "S002", "partner_id": "P004", "partner_name": "Anita Grocery", "relationship_type": "neighbor", "monthly_interactions": 5, "average_settlement_days": 10.0, "relationship_duration_months": 12, "trust_score": 0.8},
    ]
}

COMMUNITY_GRAPH = {
    "S001": [
        {"merchant_id": "S001", "reference_id": "R001", "reference_name": "Maya Bista", "reference_role": "merchant", "trust_value": 0.86, "relationship_diversity": "supplier"},
        {"merchant_id": "S001", "reference_id": "R002", "reference_name": "Ram KC", "reference_role": "guarantor", "trust_value": 0.79, "relationship_diversity": "cooperative"},
    ],
    "S002": [
        {"merchant_id": "S002", "reference_id": "R003", "reference_name": "Sunita Gurung", "reference_role": "merchant", "trust_value": 0.82, "relationship_diversity": "neighbor"},
        {"merchant_id": "S002", "reference_id": "R004", "reference_name": "Bir Bahadur", "reference_role": "cooperative_member", "trust_value": 0.78, "relationship_diversity": "cooperative"},
    ]
}

DOCUMENTS = {
    "S001": [
        {"merchant_id": "S001", "document_type": "citizenship", "source": "uploaded", "verified": True, "confidence": 0.92, "remarks": "clear scan"},
        {"merchant_id": "S001", "document_type": "utility_bill", "source": "uploaded", "verified": True, "confidence": 0.88, "remarks": "consistent meter readings"},
    ],
    "S002": [
        {"merchant_id": "S002", "document_type": "citizenship", "source": "phone_photo", "verified": True, "confidence": 0.9, "remarks": "text matched"},
        {"merchant_id": "S002", "document_type": "transaction_screenshot", "source": "uploaded", "verified": False, "confidence": 0.55, "remarks": "partial metadata"},
    ]
}

PSYCHOMETRIC_RESPONSES = {
    "S001": [
        {"merchant_id": "S001", "question_id": "Q001", "trait": "conscientiousness", "answer": "I always pay on time.", "score": 0.93},
        {"merchant_id": "S001", "question_id": "Q002", "trait": "risk_aversion", "answer": "I avoid risky loans.", "score": 0.7},
        {"merchant_id": "S001", "question_id": "Q003", "trait": "honesty", "answer": "I keep clear records.", "score": 0.95},
        {"merchant_id": "S001", "question_id": "Q004", "trait": "diligence", "answer": "I open early every day.", "score": 0.9},
    ],
    "S002": [
        {"merchant_id": "S002", "question_id": "Q001", "trait": "conscientiousness", "answer": "I keep supplier promises.", "score": 0.88},
        {"merchant_id": "S002", "question_id": "Q002", "trait": "risk_aversion", "answer": "I take only measured risks.", "score": 0.75},
        {"merchant_id": "S002", "question_id": "Q003", "trait": "honesty", "answer": "I am transparent with buyers.", "score": 0.9},
        {"merchant_id": "S002", "question_id": "Q004", "trait": "diligence", "answer": "I work every weekend.", "score": 0.85},
    ]
}
