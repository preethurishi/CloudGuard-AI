
from backend.monitor import set_simulated_metrics, reset_metrics


def simulate_scenario(scenario):
    """
    Simulate different cloud infrastructure failure scenarios.
    """

    scenarios = {
        "cpu_spike": {
            "cpu": 96,
            "ram": 75,
            "disk": 55,
            "network": 65,
            "latency": 180,
            "error_rate": 5.5,
            "request_rate": 850
        },

        "memory_spike": {
            "cpu": 72,
            "ram": 97,
            "disk": 60,
            "network": 50,
            "latency": 150,
            "error_rate": 4.0,
            "request_rate": 650
        },

        "network_congestion": {
            "cpu": 55,
            "ram": 60,
            "disk": 45,
            "network": 98,
            "latency": 450,
            "error_rate": 12.0,
            "request_rate": 900
        },

        "vm_failure": {
            "cpu": 92,
            "ram": 95,
            "disk": 88,
            "network": 90,
            "latency": 480,
            "error_rate": 18.0,
            "request_rate": 950
        }
    }

    if scenario == "normal":
        metrics = reset_metrics()

        return {
            "success": True,
            "message": "Normal cloud operating conditions restored.",
            "metrics": metrics
        }

    if scenario not in scenarios:
        return {
            "success": False,
            "message": "Unknown simulation scenario."
        }

    metrics = set_simulated_metrics(scenarios[scenario])

    descriptions = {
        "cpu_spike": "High CPU utilization scenario simulated.",
        "memory_spike": "High memory utilization scenario simulated.",
        "network_congestion": "Network congestion scenario simulated.",
        "vm_failure": "Critical virtual machine failure conditions simulated."
    }

    return {
        "success": True,
        "message": descriptions[scenario],
        "scenario": scenario,
        "metrics": metrics
    }
