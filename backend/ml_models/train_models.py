"""Train ML models standalone script."""

from app.services.fraud_service import train_fraud_model
from app.services.credit_service import train_credit_model


if __name__ == "__main__":
    print("Training fraud detection model...")
    train_fraud_model()
    print("Fraud model saved.")

    print("Training credit score model...")
    train_credit_model()
    print("Credit model saved.")

    print("All models trained successfully!")
