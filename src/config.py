from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_yaml(relative_path: str) -> dict:
    config_path = PROJECT_ROOT / relative_path
    with config_path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def project_path(*parts: str) -> Path:
    return PROJECT_ROOT.joinpath(*parts)

