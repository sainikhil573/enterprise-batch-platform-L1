import requests
import logging
import json
from pathlib import Path

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def fetch_data(url: str) -> list[dict]:
    logger.info(f"Fetching data from {url}")
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()
    logger.info(f"Fetched {len(data)} records")
    return data


def save_raw(data: list[dict], filename: str):
    path = Path("data/raw") / filename
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    logger.info(f"Saved raw data to {path}")


if __name__ == "__main__":
    url = "https://jsonplaceholder.typicode.com/users"
    raw_data = fetch_data(url)
    save_raw(raw_data, "users_raw.json")
