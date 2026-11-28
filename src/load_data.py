"""Load the Marketing A/B Testing dataset.

Uses the local copy in data/ when it exists; otherwise downloads it with kagglehub
(pip install kagglehub). This keeps the analysis reproducible without committing raw data.
"""
from pathlib import Path

import pandas as pd

DATASET = "faviovaz/marketing-ab-testing"
FILE_NAME = "marketing_AB.csv"
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def get_csv_path() -> Path:
    local = DATA_DIR / FILE_NAME
    if local.exists():
        return local
    try:
        import kagglehub
    except ImportError as exc:
        raise FileNotFoundError(
            f"{local} not found. Download it from https://www.kaggle.com/datasets/{DATASET} "
            "or run `pip install kagglehub`."
        ) from exc
    return Path(kagglehub.dataset_download(DATASET)) / FILE_NAME


def load_data() -> pd.DataFrame:
    df = pd.read_csv(get_csv_path())
    df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")])
    df.columns = [c.strip().replace(" ", "_") for c in df.columns]
    return df


if __name__ == "__main__":
    data = load_data()
    print(data.shape)
    print(data.head())
