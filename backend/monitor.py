
import random
import threading
from datetime import datetime

_lock = threading.Lock()

# Initial simulated cloud resource metrics
metrics = {
    "cpu": 35,
    "ram": 42,
    "disk": 38,
    "network": 30,
    "latency": 45,
    "error_rate": 0.5,
    "request_rate": 120
}

# Simulated virtual machines
vms = [
    {
        "name": "Cloud-VM-01",
        "cpu": 35,
        "ram": 42,
        "status": "Healthy"
    },
    {
        "name": "Cloud-VM-02",
        "cpu": 48,
        "ram": 50,
        "status": "Healthy"
    },
    {
        "name": "Cloud-VM-03",
        "cpu": 62,
        "ram": 58,
        "status": "Healthy"
    }
]


def calculate_vm_status(cpu, ram):
    if cpu >= 90 or ram >= 90:
        return "Critical"

    if cpu >= 75 or ram >= 75:
        return "Warning"

    return "Healthy"


def get_metrics():
    """
    Generate simulated cloud monitoring metrics.
    Values change slightly on every monitoring cycle.
    """

    global metrics

    with _lock:
        metrics["cpu"] = round(
            max(5, min(100, metrics["cpu"] + random.uniform(-5, 5))), 2
        )

        metrics["ram"] = round(
            max(5, min(100, metrics["ram"] + random.uniform(-3, 3))), 2
        )

        metrics["disk"] = round(
            max(5, min(100, metrics["disk"] + random.uniform(-2, 2))), 2
        )

        metrics["network"] = round(
            max(5, min(100, metrics["network"] + random.uniform(-5, 5))), 2
        )

        metrics["latency"] = round(
            max(10, metrics["latency"] + random.uniform(-8, 8)), 2
        )

        metrics["error_rate"] = round(
            max(0, min(20, metrics["error_rate"] + random.uniform(-0.3, 0.3))), 2
        )

        metrics["request_rate"] = round(
            max(20, metrics["request_rate"] + random.randint(-15, 15)), 2
        )

        return {
            **metrics,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }


def get_vms():
    """
    Generate updated virtual machine monitoring information.
    """

    with _lock:
        for vm in vms:
            vm["cpu"] = round(
                max(5, min(100, vm["cpu"] + random.uniform(-4, 4))), 2
            )

            vm["ram"] = round(
                max(5, min(100, vm["ram"] + random.uniform(-3, 3))), 2
            )

            vm["status"] = calculate_vm_status(
                vm["cpu"],
                vm["ram"]
            )

        return [dict(vm) for vm in vms]


def set_simulated_metrics(new_metrics):
    """
    Apply a controlled simulation scenario.
    """

    global metrics

    with _lock:
        for key in metrics:
            if key in new_metrics:
                metrics[key] = new_metrics[key]

        return dict(metrics)


def reset_metrics():
    """
    Restore normal simulated cloud conditions.
    """

    global metrics

    with _lock:
        metrics.update({
            "cpu": 35,
            "ram": 42,
            "disk": 38,
            "network": 30,
            "latency": 45,
            "error_rate": 0.5,
            "request_rate": 120
        })

        return dict(metrics)
