import logging

import pandas as pd
from sqlalchemy.engine import Engine

from src.ingestion.extract import save_raw_parquet
from src.ingestion.ingest_customers import ingest_customers
from src.ingestion.ingest_products import ingest_products
from src.ingestion.ingest_sales import ingest_sales
from src.ingestion.ingest_shops import ingest_shops


logger = logging.getLogger(__name__)


def run_ingestion(engine: Engine, settings: dict) -> dict[str, pd.DataFrame]:
    datasets = {
        "customers": ingest_customers(engine, settings),
        "products": ingest_products(engine, settings),
        "sales": ingest_sales(engine, settings),
        "shops": ingest_shops(engine, settings),
    }

    if settings["ingestion"].get("save_raw_parquet", False):
        for table_name, df in datasets.items():
            save_raw_parquet(df, table_name, settings["paths"]["raw_dir"])

    logger.info("Ingestion completed for tables: %s", ", ".join(datasets.keys()))
    return datasets

