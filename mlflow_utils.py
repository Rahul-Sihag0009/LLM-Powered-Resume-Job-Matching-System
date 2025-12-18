from typing import Dict, Optional

import logging

from app.utils.config import get_settings

logger = logging.getLogger(__name__)


def get_mlflow():
    """
    Import mlflow lazily so the core app can run even if MLflow is not installed.
    """
    try:
        import mlflow  # type: ignore

        return mlflow
    except Exception as exc:  # pragma: no cover - defensive
        logger.warning("MLflow is not available: %s", exc)
        return None


def start_run(run_name: Optional[str] = None):
    settings = get_settings()
    mlflow = get_mlflow()
    if mlflow is None or not settings.mlflow_tracking_uri:
        return None
    mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
    mlflow.set_experiment(settings.mlflow_experiment_name)
    return mlflow.start_run(run_name=run_name)


def log_metrics(metrics: Dict[str, float], step: Optional[int] = None) -> None:
    mlflow = get_mlflow()
    if mlflow is None:
        return
    mlflow.log_metrics(metrics, step=step)


