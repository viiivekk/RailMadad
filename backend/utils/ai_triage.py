"""AI Triage Engine — loads the trained model and classifies complaints."""

import joblib
import os
import re

_MODEL = None

CATEGORY_DEPT_MAP = {
    "Cleaning":       "Cleaning",
    "Electrical":     "Electrical",
    "Security":       "Security",
    "Staff Behavior": "Staff Behavior",
    "Amenities":      "Amenities",
}

HIGH_URGENCY_KEYWORDS = [
    "theft", "stolen", "robbery", "assault", "attack", "fight", "harass",
    "fire", "smoke", "medical", "emergency", "faint", "collapse", "heart",
    "bomb", "threat", "knife", "weapon", "blood", "unconscious", "rape",
    "molestation", "eve teas", "suspicious", "explosive",
]

MEDIUM_URGENCY_CATEGORIES = {"Electrical", "Staff Behavior"}


def _load_model():
    global _MODEL
    if _MODEL is None:
        model_path = os.path.join(
            os.path.dirname(__file__), "..", "models", "nlp_model.pkl"
        )
        _MODEL = joblib.load(model_path)
    return _MODEL


def classify(text: str) -> dict:
    """Returns {'category': str, 'priority': str}"""
    model = _load_model()
    category = model.predict([text])[0]

    # Priority heuristics
    lower = text.lower()
    if any(kw in lower for kw in HIGH_URGENCY_KEYWORDS):
        priority = "High"
    elif category == "Security":
        priority = "High"
    elif category in MEDIUM_URGENCY_CATEGORIES:
        priority = "Medium"
    else:
        priority = "Low"

    return {"category": category, "priority": priority}
