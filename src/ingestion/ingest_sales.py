import pandas as pd
from sqlalchemy.engine import Engine

from src.ingestion.extract import extract_table


def ingest_sales(engine: Engine, settings: dict) -> pd.DataFrame:
    table_settings = settings["ingestion"]["tables"]["sales"]
    return extract_table(
        engine=engine,
        table_name="sales",
        query_file=table_settings["query_file"],
        source_table=table_settings["source_table"],
        sql_dir=settings["paths"]["sql_dir"],
    )

