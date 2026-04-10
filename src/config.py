from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    project_root: Path
    data_lake_root: Path
    raw_path: Path
    bronze_path: Path
    silver_path: Path
    gold_path: Path
    warehouse_path: Path
    log_level: str
    pipeline_config: dict[str, Any]


def _resolve_path(value: str, base_dir: Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (base_dir / path).resolve()


def load_settings() -> Settings:
    config_file = ROOT_DIR / "config" / "pipeline.yaml"
    pipeline_config: dict[str, Any] = {}

    if config_file.exists():
        with config_file.open("r", encoding="utf-8") as file:
            pipeline_config = yaml.safe_load(file) or {}

    return Settings(
        project_root=ROOT_DIR,
        data_lake_root=_resolve_path(os.getenv("DATA_LAKE_ROOT", "data"), ROOT_DIR),
        raw_path=_resolve_path(os.getenv("RAW_PATH", "data/raw"), ROOT_DIR),
        bronze_path=_resolve_path(os.getenv("BRONZE_PATH", "data/bronze"), ROOT_DIR),
        silver_path=_resolve_path(os.getenv("SILVER_PATH", "data/silver"), ROOT_DIR),
        gold_path=_resolve_path(os.getenv("GOLD_PATH", "data/gold"), ROOT_DIR),
        warehouse_path=_resolve_path(os.getenv("WAREHOUSE_PATH", "data/warehouse/datalake.duckdb"), ROOT_DIR),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        pipeline_config=pipeline_config,
    )
