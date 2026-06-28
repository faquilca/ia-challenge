import logging
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from src.config import project_path


logger = logging.getLogger(__name__)


def read_sql_file(sql_dir: str, query_file: str) -> str:
    sql_path = project_path(sql_dir, query_file)
    with sql_path.open("r", encoding="utf-8") as file:
        return file.read()


def extract_table(
    engine: Engine,
    table_name: str,
    query_file: str,
    source_table: str,
    sql_dir: str,
) -> pd.DataFrame:
    query = read_sql_file(sql_dir, query_file)
    extracted_at = datetime.now(timezone.utc).isoformat()
    source_database = engine.url.database or ""

    logger.info("Starting extraction for table '%s' from '%s'", table_name, source_table)
    with engine.connect() as connection:
        df = pd.read_sql_query(text(query), connection)

    df["__source_system"] = "mysql"
    df["__source_database"] = source_database
    df["__source_table"] = source_table
    df["__source_query_file"] = str(Path(sql_dir) / query_file)
    df["__extracted_at_utc"] = extracted_at

    logger.info(
        "Finished extraction for table '%s': %s rows, %s columns",
        table_name,
        len(df),
        len(df.columns),
    )
    return df


def save_raw_parquet(df: pd.DataFrame, table_name: str, raw_dir: str) -> Path:
    output_dir = project_path(raw_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{table_name}.parquet"
    df.to_parquet(output_path, index=False)
    logger.info("Saved raw extraction for '%s' at %s", table_name, output_path)
    return output_path
