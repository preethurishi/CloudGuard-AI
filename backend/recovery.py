
from datetime import datetime

from backend.monitor import reset_metrics


def recover_system():
    """
    Simulate cloud disaster recovery by restoring
    resource metrics to normal operating conditions.
    """

    try:
        restored_metrics = reset_metrics()

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        return {
            "success": True,
            "message": (
                "Simulated disaster recovery completed successfully. "
                "Cloud resources have been restored to normal operating levels."
            ),
            "timestamp": timestamp,
            "restored_metrics": restored_metrics
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Recovery operation failed: {error}"
        }
