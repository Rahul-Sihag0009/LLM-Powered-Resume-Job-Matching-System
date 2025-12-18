import logging
from logging.config import dictConfig
from pathlib import Path

import yaml

from app.utils.config import PROJECT_ROOT, get_settings


def _load_logging_config() -> dict:
    config_path = PROJECT_ROOT / "config" / "logging.yaml"
    if not config_path.exists():
        # Fallback to a minimal default configuration
        return {
            "version": 1,
            "formatters": {
                "default": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s - %(message)s",
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                }
            },
            "root": {
                "level": "INFO",
                "handlers": ["console"],
            },
        }

    with config_path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def configure_logging() -> None:
    """
    Configure application logging from YAML, with log level overridden by settings.
    """
    settings = get_settings()
    cfg = _load_logging_config()

    # Override root log level from settings if present
    root = cfg.setdefault("root", {})
    root["level"] = settings.log_level.upper()

    dictConfig(cfg)
    logging.getLogger(__name__).info("Logging configured (level=%s)", settings.log_level)


