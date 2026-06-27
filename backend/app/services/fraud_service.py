"""Fraud detection using a trained Random Forest classifier."""

import os
from pathlib import Path
from typing import List

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

MODEL_DIR = Path(__file__).resolve().parent.parent.parent / "ml_models" / "saved"
MODEL_PATH = MODEL_DIR / "fraud_model.joblib"
ENCODERS_PATH = MODEL_DIR / "fraud_encoders.joblib"


def _generate_synthetic_data(n: int = 2000) -> pd.DataFrame:
    """Generate synthetic transaction data for training."""
    rng = np.random.default_rng(42)
    merchants = ["Amazon", "Walmart", "Starbucks", "Uber", "Netflix", "Shell", "Unknown"]
    locations = ["New York", "Los Angeles", "Chicago", "Miami", "Online", "Foreign"]
    devices = ["Mobile", "Desktop", "ATM", "POS"]
    tx_types = ["Purchase", "Transfer", "Withdrawal", "Online Payment"]

    data = []
    for _ in range(n):
        is_fraud = rng.random() < 0.15
        if is_fraud:
            amount = float(rng.uniform(500, 10000))
            merchant = rng.choice(["Unknown", "Suspicious Store", "Foreign Merchant"])
            location = rng.choice(["Foreign", "Unknown Location"])
            hour = int(rng.choice([1, 2, 3, 4, 23, 0]))
            device = rng.choice(["Unknown Device", "Mobile"])
            tx_type = rng.choice(["Transfer", "Withdrawal"])
        else:
            amount = float(rng.uniform(5, 500))
            merchant = rng.choice(merchants[:5])
            location = rng.choice(locations[:4])
            hour = int(rng.integers(8, 22))
            device = rng.choice(devices)
            tx_type = rng.choice(tx_types)

        data.append({
            "amount": amount,
            "merchant": merchant,
            "location": location,
            "hour": hour,
            "device": device,
            "transaction_type": tx_type,
            "label": "Suspicious" if is_fraud else "Safe",
        })
    return pd.DataFrame(data)


def train_fraud_model() -> RandomForestClassifier:
    """Train and persist the fraud detection model."""
    df = _generate_synthetic_data()
    encoders = {}
    feature_cols = ["merchant", "location", "device", "transaction_type"]
    X = df[["amount"]].copy()
    for col in feature_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(df[col])
        encoders[col] = le
    X["hour"] = df["hour"]

    y = (df["label"] == "Suspicious").astype(int)
    X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    model.fit(X_train, y_train)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(encoders, ENCODERS_PATH)
    return model


def _load_model():
    """Load model and encoders, training if they don't exist."""
    if not MODEL_PATH.exists():
        return train_fraud_model(), joblib.load(ENCODERS_PATH)
    return joblib.load(MODEL_PATH), joblib.load(ENCODERS_PATH)


class FraudDetectionService:
    """Predict whether a transaction is safe or suspicious."""

    def __init__(self):
        self.model, self.encoders = _load_model()

    def predict(
        self,
        amount: float,
        merchant: str,
        location: str,
        time_str: str,
        device: str,
        transaction_type: str,
    ) -> dict:
        """Run fraud prediction and return label + confidence + risk factors."""
        # Parse hour from time string
        hour = 12
        try:
            parts = time_str.replace("AM", "").replace("PM", "").replace("am", "").replace("pm", "").strip().split(":")
            hour = int(parts[0])
            if "PM" in time_str.upper() and hour != 12:
                hour += 12
            if "AM" in time_str.upper() and hour == 12:
                hour = 0
        except (ValueError, IndexError):
            pass

        features = {"amount": amount, "hour": hour}
        risk_factors: List[str] = []

        for col in ["merchant", "location", "device", "transaction_type"]:
            le = self.encoders[col]
            val = {"merchant": merchant, "location": location, "device": device, "transaction_type": transaction_type}[col]
            if val not in le.classes_:
                features[col] = -1
                risk_factors.append(f"Unknown {col}: {val}")
            else:
                features[col] = le.transform([val])[0]

        # Rule-based risk factor detection
        if amount > 1000:
            risk_factors.append(f"High transaction amount: ${amount:.2f}")
        if hour < 6 or hour > 23:
            risk_factors.append(f"Unusual transaction time: {time_str}")
        if "foreign" in location.lower() or "unknown" in location.lower():
            risk_factors.append(f"Unusual location: {location}")

        X = np.array([[features["amount"], features["merchant"], features["location"],
                        features["device"], features["transaction_type"], features["hour"]]])
        proba = self.model.predict_proba(X)[0]
        prediction_idx = int(np.argmax(proba))
        confidence = float(proba[prediction_idx])
        label = "Suspicious" if prediction_idx == 1 else "Safe"

        return {
            "prediction": label,
            "confidence": round(confidence * 100, 2),
            "risk_factors": risk_factors,
        }
