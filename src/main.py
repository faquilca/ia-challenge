import logging.config

from src.config import load_yaml
from src.database.mysql_connection import create_mysql_engine
from src.ingestion.run_ingestion import run_ingestion
from src.output.write_parquet import write_parquet
from src.transformation.build_comercial_dataset import build_comercial_dataset


def configure_logging() -> None:
    logging_config = load_yaml("config/logging.yaml")
    logging.config.dictConfig(logging_config)


def main() -> None:
    configure_logging()
    settings = load_yaml("config/settings.yaml")
    engine = create_mysql_engine()
    datasets = run_ingestion(engine, settings)
    comercial = build_comercial_dataset(datasets)
    write_parquet(
        comercial,
        output_dir=settings["paths"]["processed_dir"],
        file_name=settings["outputs"]["comercial_dataset"],
    )


if __name__ == "__main__":
    main()
