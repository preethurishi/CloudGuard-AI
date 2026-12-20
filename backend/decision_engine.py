
def get_recommended_action(prediction):
    """
    Select a preventive action based on predicted cloud failure risk.
    """

    risk_level = prediction.get("risk_level", "Unknown")

    if risk_level == "Low":
        return {
            "action": "continue_monitoring",
            "title": "Continue Monitoring",
            "description": "Cloud resources are stable. Continue regular monitoring.",
            "priority": "Low"
        }

    elif risk_level == "Medium":
        return {
            "action": "redistribute",
            "title": "Dynamic Load Redistribution",
            "description": "Redistribute workloads to reduce pressure on heavily utilized resources.",
            "priority": "Medium"
        }

    elif risk_level == "High":
        return {
            "action": "migration",
            "title": "Workload Migration",
            "description": "Move workloads away from overloaded simulated virtual machines.",
            "priority": "High"
        }

    return {
        "action": "manual_review",
        "title": "Manual Review Required",
        "description": "Unable to determine a safe automated action.",
        "priority": "Unknown"
    }
