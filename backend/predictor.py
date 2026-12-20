
import numpy as np
from sklearn.ensemble import RandomForestClassifier

FEATURES = [
    "cpu",
    "ram",
    "disk",
    "network",
    "latency",
    "error_rate",
    "request_rate"
]


def generate_training_data(samples=5000):
    """
    Generate synthetic cloud-resource training data.
    Labels are based on simulated resource-stress conditions.
    """

    rng = np.random.default_rng(42)

    cpu = rng.uniform(5, 100, samples)
    ram = rng.uniform(5, 100, samples)
    disk = rng.uniform(5, 100, samples)
    network = rng.uniform(5, 100, samples)
    latency = rng.uniform(10, 500, samples)
    error_rate = rng.uniform(0, 20, samples)
    request_rate = rng.uniform(20, 1000, samples)

    X = np.column_stack([
        cpu,
        ram,
        disk,
        network,
        latency,
        error_rate,
        request_rate
    ])

    risk_score = (
        cpu * 0.25
        + ram * 0.25
        + disk * 0.10
        + network * 0.10
        + (latency / 5) * 0.10
        + error_rate * 1.0
        + (request_rate / 20) * 0.10
    )

    y = np.where(
        risk_score >= 65,
        2,
        np.where(risk_score >= 40, 1, 0)
    )

    return X, y


# Train the Random Forest model
X_train, y_train = generate_training_data()

model = RandomForestClassifier(
    n_estimators=120,
    max_depth=12,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)

RISK_LABELS = {
    0: "Low",
    1: "Medium",
    2: "High"
}


def predict_failure(metrics):
    """
    Predict cloud resource failure risk using Random Forest.
    """

    try:
        values = np.array([[
            float(metrics.get("cpu", 0)),
            float(metrics.get("ram", 0)),
            float(metrics.get("disk", 0)),
            float(metrics.get("network", 0)),
            float(metrics.get("latency", 0)),
            float(metrics.get("error_rate", 0)),
            float(metrics.get("request_rate", 0))
        ]])

        probabilities = model.predict_proba(values)[0]

        prediction = int(model.predict(values)[0])

        risk_level = RISK_LABELS[prediction]

        confidence = round(float(probabilities[prediction]) * 100, 2)

        reasons = {
            "Low": "Cloud resources are operating within normal simulated limits.",
            "Medium": "One or more resource measurements indicate increasing stress.",
            "High": "Multiple resource measurements indicate severe simulated infrastructure stress."
        }

        return {
            "risk_level": risk_level,
            "confidence": confidence,
            "reason": reasons[risk_level]
        }

    except (TypeError, ValueError, KeyError) as error:
        return {
            "risk_level": "Unknown",
            "confidence": 0,
            "reason": f"Prediction could not be completed: {error}"
        }
