# ai_risk.py — AI Risk Prediction Engine
#
# Phase 1: Rule-based scoring (works right now, no training needed)
# Phase 2: Swap in trained ML model (scikit-learn / TensorFlow)

from datetime import datetime
from schemas import RiskAssessment
import random


# ── Risk weights per incident type ──
TYPE_BASE_SCORE = {
    "FIRE":     75,
    "MEDICAL":  65,
    "ACCIDENT": 70,
    "FLOOD":    55,
    "CRIME":    60,
    "OTHER":    40,
}

# ── High-risk keywords in description ──
HIGH_RISK_KEYWORDS = [
    "children", "child", "baby", "trapped", "unconscious",
    "spreading", "multiple", "explosion", "collapsed",
    "gunshot", "bleeding", "not breathing", "serious"
]

MEDIUM_RISK_KEYWORDS = [
    "elderly", "smoke", "injury", "injured",
    "falling", "chest pain", "crowd"
]


def predict_risk(incident_type: str, description: str = "") -> RiskAssessment:
    """
    Calculate AI risk score for an incoming incident.

    ┌─────────────────────────────────────────────┐
    │  TO UPGRADE TO A REAL ML MODEL:             │
    │                                             │
    │  import joblib                              │
    │  model = joblib.load("risk_model.pkl")      │
    │                                             │
    │  features = extract_features(               │
    │      incident_type, description, hour       │
    │  )                                          │
    │  score = int(model.predict([features])[0])  │
    └─────────────────────────────────────────────┘
    """
    score = TYPE_BASE_SCORE.get(incident_type, 50)
    factors = [f"Base risk for {incident_type}: {score}"]

    # ── Factor 1: Time of day ──
    hour = datetime.now().hour
    if hour >= 22 or hour <= 5:
        score += 15
        factors.append("Night-time incident (+15)")
    elif 7 <= hour <= 9 or 16 <= hour <= 18:
        score += 8
        factors.append("Peak hours — high traffic (+8)")

    # ── Factor 2: Keyword analysis ──
    desc_lower = description.lower()
    high_hits = [k for k in HIGH_RISK_KEYWORDS if k in desc_lower]
    med_hits  = [k for k in MEDIUM_RISK_KEYWORDS if k in desc_lower]

    if high_hits:
        score += len(high_hits) * 8
        factors.append(f"High-risk keywords detected: {', '.join(high_hits)}")
    if med_hits:
        score += len(med_hits) * 4
        factors.append(f"Medium-risk indicators: {', '.join(med_hits)}")

    # ── Factor 3: Small random variance (simulates real-world noise) ──
    score += random.randint(-3, 3)
    score = max(0, min(score, 100))   # clamp to 0–100

    # ── Determine level ──
    if score >= 80:
        level = "CRITICAL"
    elif score >= 60:
        level = "HIGH"
    elif score >= 40:
        level = "MEDIUM"
    else:
        level = "LOW"

    # ── Recommend number of response units ──
    units = {
        "CRITICAL": 4,
        "HIGH":     3,
        "MEDIUM":   2,
        "LOW":      1,
    }[level]

    return RiskAssessment(
        score=score,
        level=level,
        factors=factors,
        recommended_units=units,
    )


# ── Training stub (for when you build the real model) ──
def train_model(training_data_path: str):
    """
    Example of how to train a scikit-learn model:

    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    import pandas as pd, joblib

    df = pd.read_csv(training_data_path)
    X = df[['type_encoded', 'hour', 'keyword_score']]
    y = df['risk_score']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
    model = RandomForestClassifier(n_estimators=100)
    model.fit(X_train, y_train)
    joblib.dump(model, 'risk_model.pkl')
    print(f"Accuracy: {model.score(X_test, y_test):.2f}")
    """
    pass
