from __future__ import annotations

import json
import logging
from pathlib import Path

import duckdb
import pandas as pd

from .config import Settings, load_settings
from .create_sample_data import create_sample_sales_csv

logger = logging.getLogger(__name__)


def write_parquet_with_duckdb(dataframe: pd.DataFrame, target_file: Path, view_name: str = "dataset") -> None:
    target_file.parent.mkdir(parents=True, exist_ok=True)
    normalized_path = target_file.resolve().as_posix()

    with duckdb.connect() as connection:
        connection.register(view_name, dataframe)
        connection.execute(f"COPY {view_name} TO '{normalized_path}' (FORMAT PARQUET)")


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


def ensure_directories(settings: Settings) -> None:
    for directory in [
        settings.data_lake_root,
        settings.raw_path,
        settings.bronze_path,
        settings.silver_path,
        settings.gold_path,
        settings.warehouse_path.parent,
    ]:
        directory.mkdir(parents=True, exist_ok=True)


def load_raw_data(settings: Settings) -> tuple[Path, pd.DataFrame]:
    source_name = settings.pipeline_config.get("source_file", "sales_raw.csv")
    source_file = settings.raw_path / source_name

    if not source_file.exists():
        create_sample_sales_csv(source_file)
        logger.info("Arquivo de exemplo criado em %s", source_file)

    dataframe = pd.read_csv(source_file, parse_dates=["order_date"])
    return source_file, dataframe


def validate_raw_data(dataframe: pd.DataFrame, settings: Settings) -> None:
    required_columns = set(settings.pipeline_config.get("required_columns", []))
    missing_columns = sorted(required_columns.difference(dataframe.columns))

    if missing_columns:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing_columns}")

    if dataframe.empty:
        raise ValueError("O dataset recebido está vazio.")

    null_count = int(dataframe[list(required_columns)].isnull().sum().sum()) if required_columns else 0
    if null_count > 0:
        raise ValueError("O dataset possui valores nulos em colunas obrigatórias.")

    for column in settings.pipeline_config.get("non_negative_columns", []):
        if (dataframe[column] < 0).any():
            raise ValueError(f"A coluna '{column}' possui valores negativos.")


def write_bronze(dataframe: pd.DataFrame, settings: Settings) -> tuple[pd.DataFrame, Path]:
    bronze_df = dataframe.copy()
    bronze_df["ingestion_timestamp"] = pd.Timestamp.utcnow()

    bronze_file = settings.bronze_path / "sales_bronze.parquet"
    write_parquet_with_duckdb(bronze_df, bronze_file, view_name="bronze_df")
    return bronze_df, bronze_file


def write_silver(dataframe: pd.DataFrame, settings: Settings) -> tuple[pd.DataFrame, Path, int]:
    silver_df = dataframe.copy()
    duplicate_count = int(silver_df.duplicated(subset=["order_id", "product"]).sum())

    silver_df = silver_df.drop_duplicates(subset=["order_id", "product"]).copy()
    silver_df["customer"] = silver_df["customer"].astype(str).str.title().str.strip()
    silver_df["region"] = silver_df["region"].astype(str).str.upper().str.strip()
    silver_df["quantity"] = silver_df["quantity"].astype(int)
    silver_df["unit_price"] = silver_df["unit_price"].astype(float)
    silver_df["revenue"] = silver_df["quantity"] * silver_df["unit_price"]

    silver_file = settings.silver_path / "sales_silver.parquet"
    write_parquet_with_duckdb(silver_df, silver_file, view_name="silver_df")
    return silver_df, silver_file, duplicate_count


def write_gold(dataframe: pd.DataFrame, settings: Settings) -> tuple[pd.DataFrame, Path, Path]:
    query = """
        SELECT
            region,
            COUNT(DISTINCT order_id) AS total_orders,
            SUM(quantity) AS total_items,
            ROUND(SUM(revenue), 2) AS total_revenue,
            ROUND(AVG(revenue), 2) AS avg_ticket
        FROM sales_silver
        GROUP BY region
        ORDER BY total_revenue DESC
    """

    with duckdb.connect() as connection:
        connection.register("sales_silver", dataframe)
        gold_df = connection.execute(query).df()

    gold_parquet = settings.gold_path / "sales_gold_summary.parquet"
    gold_csv = settings.gold_path / "sales_gold_summary.csv"

    write_parquet_with_duckdb(gold_df, gold_parquet, view_name="gold_df")
    gold_df.to_csv(gold_csv, index=False)

    return gold_df, gold_parquet, gold_csv


def write_quality_report(
    raw_df: pd.DataFrame,
    silver_df: pd.DataFrame,
    duplicate_count: int,
    settings: Settings,
) -> Path:
    report = {
        "raw_records": int(len(raw_df)),
        "silver_records": int(len(silver_df)),
        "duplicates_removed": duplicate_count,
        "nulls_by_column": {key: int(value) for key, value in raw_df.isnull().sum().to_dict().items()},
        "generated_at": pd.Timestamp.utcnow().isoformat(),
    }

    report_file = settings.gold_path / "quality_report.json"
    with report_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return report_file


def publish_warehouse_database(
    bronze_df: pd.DataFrame,
    silver_df: pd.DataFrame,
    gold_df: pd.DataFrame,
    settings: Settings,
) -> Path:
    warehouse_file = settings.warehouse_path
    warehouse_file.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(warehouse_file)) as connection:
        connection.execute("CREATE SCHEMA IF NOT EXISTS analytics")
        connection.register("bronze_df_view", bronze_df)
        connection.register("silver_df_view", silver_df)
        connection.register("gold_df_view", gold_df)

        connection.execute("CREATE OR REPLACE TABLE analytics.sales_bronze AS SELECT * FROM bronze_df_view")
        connection.execute("CREATE OR REPLACE TABLE analytics.sales_silver AS SELECT * FROM silver_df_view")
        connection.execute("CREATE OR REPLACE TABLE analytics.sales_gold_summary AS SELECT * FROM gold_df_view")
        connection.execute(
            """
            CREATE OR REPLACE VIEW analytics.vw_daily_revenue AS
            SELECT
                CAST(order_date AS DATE) AS order_date,
                region,
                SUM(quantity) AS total_items,
                ROUND(SUM(revenue), 2) AS total_revenue
            FROM analytics.sales_silver
            GROUP BY 1, 2
            ORDER BY 1, 4 DESC
            """
        )

    return warehouse_file


def main() -> None:
    settings = load_settings()
    setup_logging(settings.log_level)
    ensure_directories(settings)

    source_file, raw_df = load_raw_data(settings)
    validate_raw_data(raw_df, settings)

    bronze_df, bronze_file = write_bronze(raw_df, settings)
    silver_df, silver_file, duplicate_count = write_silver(bronze_df, settings)
    gold_df, gold_parquet, gold_csv = write_gold(silver_df, settings)
    report_file = write_quality_report(raw_df, silver_df, duplicate_count, settings)
    warehouse_file = publish_warehouse_database(bronze_df, silver_df, gold_df, settings)

    logger.info("Fonte processada: %s", source_file)
    logger.info("Bronze: %s", bronze_file)
    logger.info("Silver: %s", silver_file)
    logger.info("Gold parquet: %s", gold_parquet)
    logger.info("Gold csv: %s", gold_csv)
    logger.info("Quality report: %s", report_file)
    logger.info("Warehouse DB: %s", warehouse_file)
    logger.info("Pipeline finalizado com sucesso. %s linhas agregadas em Gold.", len(gold_df))


if __name__ == "__main__":
    main()
