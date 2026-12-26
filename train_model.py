
from pathlib import Path
import json
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)


ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data" / "sample_flood_data.csv"
MODEL_PATH = ROOT / "models" / "flood_model.joblib"
EVALUATION_PATH = ROOT / "models" / "evaluation.json"


FEATURES = [
    "rainfall_1d", "rainfall_3d", "rainfall_7d",
    "temperature", "humidity", "river_level", "danger_level"
]


def main():

    # Create models directory
    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load dataset
    df = pd.read_csv(DATA_PATH)

    X = df[FEATURES]
    y = df["flood"].astype(int)

    # Train test split
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    # Random Forest Model
    model = RandomForestClassifier(
        n_estimators=250,
        max_depth=8,
        class_weight="balanced",
        random_state=42
    )

    model.fit(X_train, y_train)

    # Prediction
    pred = model.predict(X_test)

    # Evaluation
    accuracy = accuracy_score(y_test, pred)

    precision = precision_score(
        y_test,
        pred,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        pred,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        pred,
        zero_division=0
    )

    cm = confusion_matrix(y_test, pred)

    report = classification_report(
        y_test,
        pred,
        zero_division=0
    )

    # Print results
    print("=== Sample-data evaluation (NOT real-world validation) ===")

    print(f"Accuracy : {accuracy:.3f}")
    print(f"Precision: {precision:.3f}")
    print(f"Recall   : {recall:.3f}")
    print(f"F1       : {f1:.3f}")

    print("\nConfusion Matrix:")
    print(cm)

    print("\nClassification Report:")
    print(report)

    # Save trained model
    joblib.dump(
        {
            "model": model,
            "features": FEATURES
        },
        MODEL_PATH
    )

    # Save evaluation metrics
    evaluation = {

        "accuracy": float(accuracy),

        "precision": float(precision),

        "recall": float(recall),

        "f1_score": float(f1),

        "confusion_matrix": cm.tolist(),

        "classification_report": classification_report(
            y_test,
            pred,
            output_dict=True,
            zero_division=0
        ),

        "dataset_type": "synthetic_sample_data",

        "real_world_validation": False
    }

    with open(
        EVALUATION_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            evaluation,
            file,
            indent=4
        )

    print(f"\nSaved model to: {MODEL_PATH}")

    print(f"Saved evaluation to: {EVALUATION_PATH}")


if __name__ == "__main__":
    main()
