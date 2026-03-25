"""extract.py — Generate 10,000 synthetic user records and save to CSV."""

import random
from datetime import datetime, timedelta

import pandas as pd
from faker import Faker

from src.config import NUM_RECORDS, RAW_FILE, RAW_DIR
from src.utils import get_logger, timer

log = Faker()
logger = get_logger(__name__)

# Reproducible seed
Faker.seed(42)
random.seed(42)

CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
    "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Surat",
    "New York", "London", "Berlin", "Toronto", "Sydney",
    "Singapore", "Dubai", "Tokyo", "Paris", "Amsterdam",
]

def _random_date(start: datetime, end: datetime) -> datetime:
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


@timer
def generate_raw_data() -> pd.DataFrame:
    """
    Generate NUM_RECORDS synthetic user rows.
    Intentionally injects ~5% nulls and ~2% duplicates to simulate real data.
    """
    faker = Faker()
    now   = datetime.now()
    rows  = []

    for i in range(1, NUM_RECORDS + 1):
        signup    = _random_date(datetime(2018, 1, 1), now - timedelta(days=30))
        last_login = _random_date(signup, now)

        row = {
            "user_id":         i,
            "name":            faker.name(),
            "email":           faker.email() if random.random() > 0.03 else faker.name(),  # ~3% bad emails
            "city":            random.choice(CITIES) if random.random() > 0.02 else None,  # ~2% null city
            "signup_date":     signup.strftime("%Y-%m-%d"),
            "last_login":      last_login.strftime("%Y-%m-%d") if random.random() > 0.02 else None,
            "purchase_amount": round(random.uniform(5.0, 5000.0), 2) if random.random() > 0.03 else None,
        }
        rows.append(row)

    df = pd.DataFrame(rows)

    # Inject ~2% duplicate rows
    n_dupes = int(NUM_RECORDS * 0.02)
    dupes   = df.sample(n=n_dupes, random_state=42).copy()
    df      = pd.concat([df, dupes], ignore_index=True)

    logger.info("Generated %d rows (%d duplicates injected)", len(df), n_dupes)
    return df


@timer
def save_raw(df: pd.DataFrame) -> None:
    """Save raw DataFrame to CSV."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_FILE, index=False)
    logger.info("Raw data saved → %s  (%d rows)", RAW_FILE, len(df))


def run() -> pd.DataFrame:
    df = generate_raw_data()
    save_raw(df)
    return df
