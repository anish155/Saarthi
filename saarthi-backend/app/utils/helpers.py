from datetime import datetime
from typing import Optional


def clamp(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
    return max(minimum, min(value, maximum))


def normalize(value: float, minimum: float, maximum: float) -> float:
    if maximum <= minimum:
        return 0.0
    return clamp((value - minimum) / (maximum - minimum))


def calculate_months_between(start_date: datetime, end_date: Optional[datetime] = None) -> float:
    if not end_date:
        end_date = datetime.now()
    years = end_date.year - start_date.year
    months = end_date.month - start_date.month
    return max(years * 12 + months, 0)


def select_confidence_label(score: float) -> str:
    if score >= 0.85:
        return "High"
    if score >= 0.65:
        return "Medium-High"
    if score >= 0.45:
        return "Medium"
    if score >= 0.25:
        return "Low"
    return "Very Low"
