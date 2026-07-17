import pandas as pd
import json
import logging
from pathlib import Path


logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def load_raw(filename: str) -> pd.DataFrame:
    path = Path("data/raw") / filename
    with open(path, "r") as f:
        data = json.load(f)
    df = pd.DataFrame(data)
    logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns")
    return df


def _corrupt_for_testing(df: pd.DataFrame) -> pd.DataFrame:
    df.loc[2, "email"] = None
    df.loc[1, "id"] = df.loc[0, "id"]
    return df


def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    initial_count = len(df)

    required_columns = ["id", "name", "email"]
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    df = df.dropna(subset=required_columns)
    df = df.drop_duplicates(subset=["id"])

    dropped = initial_count - len(df)
    logger.info(
        f"Validation complete: {len(df)} valid rows, {dropped} dropped")

    return df


if __name__ == "__main__":
    df = load_raw("users_raw.json")
    df = _corrupt_for_testing(df)
    df = validate_data(df)
    print(df.head())
