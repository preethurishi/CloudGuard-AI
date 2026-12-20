
from flask import Flask, render_template, jsonify
from flask_cors import CORS

from backend.monitor import get_metrics, get_vms
from backend.predictor import predict_failure
from backend.decision_engine import get_recommended_action
from backend.prevention import execute_prevention
from backend.recovery import recover_system
from simulation.cloud_simulator import simulate_scenario
from database.db_manager import (
    initialize_database,
    save_event,
    get_events
)

app = Flask(__name__)
CORS(app)

# Initialize database
initialize_database()


# ==============================
# FRONTEND PAGE ROUTES
# ==============================

@app.route("/")
def home():
    return render_template("landing.html")


@app.route("/dashboard")
def dashboard_page():
    return render_template(
        "dashboard.html",
        active_page="dashboard"
    )


@app.route("/monitoring")
def monitoring_page():
    return render_template(
        "monitoring.html",
        active_page="monitoring"
    )


@app.route("/prediction")
def prediction_page():
    return render_template(
        "prediction.html",
        active_page="prediction"
    )


@app.route("/prevention")
def prevention_page():
    return render_template(
        "prevention.html",
        active_page="prevention"
    )


@app.route("/recovery")
def recovery_page():
    return render_template(
        "recovery.html",
        active_page="recovery"
    )


@app.route("/analytics")
def analytics_page():
    return render_template(
        "analytics.html",
        active_page="analytics"
    )


@app.route("/events")
def events_page():
    return render_template(
        "events.html",
        active_page="events"
    )


@app.route("/simulation")
def simulation_page():
    return render_template(
        "simulation.html",
        active_page="simulation"
    )


@app.route("/api/metrics", methods=["GET"])
def metrics():
    data = get_metrics()
    vms = get_vms()

    return jsonify({
        "metrics": data,
        "vms": vms
    })


@app.route("/api/predict", methods=["POST"])
def predict():
    metrics_data = get_metrics()

    prediction = predict_failure(metrics_data)

    action = get_recommended_action(prediction)

    save_event(
        "AI Prediction",
        f"Failure risk detected: {prediction['risk_level']}"
    )

    return jsonify({
        **prediction,
        "recommended_action": action
    })


@app.route("/api/prevent", methods=["POST"])
def prevent():
    from flask import request

    data = request.get_json(silent=True) or {}
    action = data.get("action")

    result = execute_prevention(action)

    if result["success"]:
        save_event("Prevention Action", result["message"])

    return jsonify(result), 200 if result["success"] else 400


@app.route("/api/simulate", methods=["POST"])
def simulate():
    from flask import request

    data = request.get_json(silent=True) or {}
    scenario = data.get("scenario")

    result = simulate_scenario(scenario)

    if not result["success"]:
        return jsonify(result), 400

    save_event("Simulation", result["message"])

    prediction = predict_failure(result["metrics"])

    return jsonify({
        **result,
        "prediction": prediction
    })


@app.route("/api/analytics", methods=["GET"])
def analytics():
    metrics_data = get_metrics()

    return jsonify({
        "labels": ["CPU", "RAM", "Disk", "Network"],
        "values": [
            metrics_data["cpu"],
            metrics_data["ram"],
            metrics_data["disk"],
            metrics_data["network"]
        ]
    })


@app.route("/api/events", methods=["GET"])
def events():
    return jsonify({
        "events": get_events()
    })


@app.route("/api/recover", methods=["POST"])
def recover():
    result = recover_system()

    if result["success"]:
        save_event("Recovery", result["message"])

    return jsonify(result)


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "running",
        "project": "CloudGuard AI"
    })


if __name__ == "__main__":
    print("=" * 55)
    print(" CLOUDGUARD AI - PREDICTIVE CLOUD FAILURE DETECTION")
    print("=" * 55)
    print("Starting Flask server...")
    print("Dashboard: http://127.0.0.1:5000")
    print("=" * 55)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
