import logging
from pathlib import Path

import pandas as pd

from src.config import project_path


logger = logging.getLogger(__name__)


def write_parquet(df: pd.DataFrame, output_dir: str, file_name: str) -> Path:
    output_path = project_path(output_dir, file_name)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    logger.info("Saved dataset at %s", output_path)
    return output_path

