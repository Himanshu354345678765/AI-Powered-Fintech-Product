"""Credit score prediction using a trained regression model."""

from pathlib import Path
from typing import List

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

MODEL_DIR = Path(__file__).resolve().parent.parent.parent / "ml_models" / "saved"
MODEL_PATH = MODEL_DIR / "credit_model.joblib"
CREDIT_ENCODER_PATH = MODEL_DIR / "credit_encoder.joblib"


def _generate_credit_data(n: int = 1500) -> pd.DataFrame:
    """Generate synthetic credit score training data."""
    rng = np.random.default_rng(42)
    histories = ["excellent", "good", "fair", "poor"]
    data = []
    for _ in range(n):
        income = float(rng.uniform(20000, 200000))
        loan = float(rng.uniform(0, income * 3))
        debt = float(rng.uniform(0, income * 2))
        emi = float(rng.uniform(0, income * 0.3))
        history = rng.choice(histories, p=[0.2, 0.35, 0.3, 0.15])

        # Score formula with noise
        base = 300
        base += min(200, (income / 200000) * 200)
        base -= min(150, (debt / max(income, 1)) * 150)
        base -= min(100, (emi / max(income, 1)) * 100)
        history_bonus = {"excellent": 150, "good": 80, "fair": 20, "poor": -50}
        base += history_bonus[history]
        base += rng.normal(0, 15)
        score = int(np.clip(base, 300, 850))

        data.append({
            "income": income,
            "loan_amount": loan,
            "existing_debt": debt,
            "emi": emi,
            "credit_history": history,
            "credit_score": score,
        })
    return pd.DataFrame(data)


def train_credit_model() -> GradientBoostingRegressor:
    """Train and persist the credit score model."""
    df = _generate_credit_data()
    le = LabelEncoder()
    df["credit_history_enc"] = le.fit_transform(df["credit_history"])

    X = df[["income", "loan_amount", "existing_debt", "emi", "credit_history_enc"]]
    y = df["credit_score"]
    X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42)

    model = GradientBoostingRegressor(n_estimators=100, random_state=42, max_depth=5)
    model.fit(X_train, y_train)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(le, CREDIT_ENCODER_PATH)
    return model


def _load_credit_model():
    if not MODEL_PATH.exists():
        return train_credit_model(), joblib.load(CREDIT_ENCODER_PATH)
    return joblib.load(MODEL_PATH), joblib.load(CREDIT_ENCODER_PATH)


class CreditScoreService:
    """Predict estimated credit score from financial inputs."""

    RATING_THRESHOLDS = [
        (750, "Excellent"),
        (670, "Good"),
        (580, "Fair"),
        (0, "Poor"),
    ]

    def __init__(self):
        self.model, self.encoder = _load_credit_model()

    def predict(
        self,
        income: float,
        loan_amount: float,
        existing_debt: float,
        emi: float,
        credit_history: str,
    ) -> dict:
        """Predict credit score and return rating with factors."""
        history_enc = self.encoder.transform([credit_history.lower()])[0]
        X = np.array([[income, loan_amount, existing_debt, emi, history_enc]])
        score = int(np.clip(self.model.predict(X)[0], 300, 850))

        rating = "Poor"
        for threshold, label in self.RATING_THRESHOLDS:
            if score >= threshold:
                rating = label
                break

        factors: List[str] = []
        recommendations: List[str] = []

        debt_ratio = existing_debt / max(income, 1)
        emi_ratio = emi / max(income, 1)

        if debt_ratio > 0.4:
            factors.append(f"High debt-to-income ratio: {debt_ratio:.1%}")
            recommendations.append("Focus on paying down existing debt")
        if emi_ratio > 0.3:
            factors.append(f"High EMI burden: {emi_ratio:.1%} of income")
            recommendations.append("Consider refinancing to lower EMI")
        if credit_history.lower() in ("fair", "poor"):
            factors.append(f"Credit history: {credit_history}")
            recommendations.append("Build credit history with timely payments")
        if loan_amount > income * 2:
            factors.append(f"Loan amount exceeds 2x annual income")
            recommendations.append("Consider a smaller loan or increase down payment")
        if not factors:
            factors.append("Overall financial profile looks healthy")
            recommendations.append("Maintain current payment habits")

        return {
            "estimated_score": score,
            "rating": rating,
            "factors": factors,
            "recommendations": recommendations,
        }
