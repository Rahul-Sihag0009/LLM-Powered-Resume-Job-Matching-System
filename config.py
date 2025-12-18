from functools import lru_cache
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel
from pydantic import Field
from pydantic import field_validator


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "config.yaml"


class Settings(BaseModel):
    """Application settings loaded from environment variables and YAML config."""

    app_name: str = Field(default="llm-resume-matching")
    env: str = Field(default="local")

    database_url: str = Field(
        default="postgresql+psycopg2://resume_user:resume_pass@localhost:5432/resume_matching"
    )

    embedding_backend: str = Field(default="sentence_transformers")
    embedding_model_name: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2"
    )

    faiss_index_path: str = Field(default="data/faiss_index.bin")

    mlflow_tracking_uri: Optional[str] = None
    mlflow_experiment_name: str = Field(default="resume_matching")

    log_level: str = Field(default="INFO")

    @field_validator("embedding_backend")
    @classmethod
    def validate_embedding_backend(cls, v: str) -> str:
        allowed = {"sentence_transformers", "openai"}
        if v not in allowed:
            raise ValueError(f"EMBEDDING_BACKEND must be one of {allowed}")
        return v


def _load_yaml_config(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Load settings from a combination of YAML config and environment variables.

    Environment variables override YAML configuration.
    """
    from dotenv import load_dotenv
    import os

    load_dotenv()  # Load from .env if present (no-op otherwise)

    yaml_cfg = _load_yaml_config(DEFAULT_CONFIG_PATH)
    yaml_app_cfg = yaml_cfg.get("app", {})

    settings = Settings(
        app_name=os.getenv("APP_NAME", yaml_app_cfg.get("app_name", "llm-resume-matching")),
        env=os.getenv("APP_ENV", yaml_app_cfg.get("env", "local")),
        database_url=os.getenv(
            "DATABASE_URL",
            yaml_app_cfg.get(
                "database_url",
                "postgresql+psycopg2://resume_user:resume_pass@localhost:5432/resume_matching",
            ),
        ),
        embedding_backend=os.getenv(
            "EMBEDDING_BACKEND",
            yaml_app_cfg.get("embedding_backend", "sentence_transformers"),
        ),
        embedding_model_name=os.getenv(
            "EMBEDDING_MODEL_NAME",
            yaml_app_cfg.get(
                "embedding_model_name", "sentence-transformers/all-MiniLM-L6-v2"
            ),
        ),
        faiss_index_path=os.getenv(
            "FAISS_INDEX_PATH", yaml_app_cfg.get("faiss_index_path", "data/faiss_index.bin")
        ),
        mlflow_tracking_uri=os.getenv(
            "MLFLOW_TRACKING_URI", yaml_app_cfg.get("mlflow_tracking_uri")
        ),
        mlflow_experiment_name=os.getenv(
            "MLFLOW_EXPERIMENT_NAME", yaml_app_cfg.get("mlflow_experiment_name", "resume_matching")
        ),
        log_level=os.getenv("LOG_LEVEL", yaml_app_cfg.get("log_level", "INFO")),
    )
    return settings


