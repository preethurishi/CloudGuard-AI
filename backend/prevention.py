
from datetime import datetime

from backend.monitor import get_vms


def execute_prevention(action):
    """
    Execute a simulated cloud disaster-prevention operation.
    """

    action = str(action or "").lower()

    if action == "migration":
        return workload_migration()

    elif action == "redistribution":
        return load_redistribution()

    elif action == "replication":
        return data_replication()

    elif action == "recovery":
        from backend.recovery import recover_system
        return recover_system()

    else:
        return {
            "success": False,
            "message": "Invalid prevention action."
        }


def workload_migration():
    """
    Simulate moving workload from an overloaded VM.
    """

    vms = get_vms()

    overloaded = [
        vm for vm in vms
        if vm["cpu"] >= 75 or vm["ram"] >= 75
    ]

    if not overloaded:
        return {
            "success": True,
            "message": "Migration check completed. No overloaded VM requires migration."
        }

    source = max(
        overloaded,
        key=lambda vm: vm["cpu"] + vm["ram"]
    )

    target = min(
        [vm for vm in vms if vm["name"] != source["name"]],
        key=lambda vm: vm["cpu"] + vm["ram"]
    )

    source["cpu"] = max(10, source["cpu"] - 20)
    target["cpu"] = min(100, target["cpu"] + 10)

    return {
        "success": True,
        "message": (
            f"Simulated workload migration completed: "
            f"{source['name']} → {target['name']}."
        )
    }


def load_redistribution():
    """
    Simulate distributing workloads across cloud VMs.
    """

    vms = get_vms()

    average_cpu = sum(vm["cpu"] for vm in vms) / len(vms)

    for vm in vms:
        vm["cpu"] = round(
            vm["cpu"] * 0.5 + average_cpu * 0.5, 2
        )

    return {
        "success": True,
        "message": "Simulated dynamic workload redistribution completed across virtual machines."
    }


def data_replication():
    """
    Simulate proactive replication of important cloud data.
    """

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return {
        "success": True,
        "message": (
            f"Simulated proactive data replication completed "
            f"at {timestamp}. No real cloud data was copied."
        )
    }
