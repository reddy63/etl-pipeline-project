"""transform.py — Clean and enrich the raw user dataset."""

import re
from datetime import datetime, timedelta

import pandas as pd

from src.config import PROCESSED_DIR, PROCESSED_FILE, RAW_FILE, ACTIVE_DAYS
from src.utils import get_logger, timer

logger = get_logger(__name__)

EMAIL_REGEX = re.compile(r"^[\w._%+\-]+@[\w.\-]+\.[a-zA-Z]{2,}$")


def _is_valid_email(email) -> bool:
    if pd.isna(email):
        return False
    return bool(EMAIL_REGEX.match(str(email).strip()))


@timer
def load_raw() -> pd.DataFrame:
    df = pd.read_csv(RAW_FILE)
    logger.info("Loaded raw data: %d rows, %d columns", *df.shape)
    return df


@timer
def clean(df: pd.DataFrame) -> pd.DataFrame:
    original_count = len(df)

    # 1. Remove duplicates
    df = df.drop_duplicates()
    logger.info("After drop_duplicates: %d rows (removed %d)", len(df), original_count - len(df))

    # 2. Remove email duplicates (keep first occurrence)
    before_email_dedup = len(df)
    df = df.drop_duplicates(subset=["email"], keep="first")
    logger.info("After email dedup: %d rows (removed %d)", len(df), before_email_dedup - len(df))

    # 3. Filter invalid emails
    valid_email_mask = df["email"].apply(_is_valid_email)
    df = df[valid_email_mask].copy()
    logger.info("After email filter: %d rows", len(df))

    # 4. Parse dates
    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")
    df["last_login"]  = pd.to_datetime(df["last_login"],  errors="coerce")

    # 5. Drop rows where signup_date is null (essential column)
    df = df.dropna(subset=["signup_date"])

    # 6. Fill missing city
    df["city"] = df["city"].fillna("Unknown").str.strip().str.title()

    # 7. Fill missing purchase_amount with median
    median_purchase = df["purchase_amount"].median()
    df["purchase_amount"] = df["purchase_amount"].fillna(median_purchase).round(2)

    # 8. Fill missing last_login with signup_date
    df["last_login"] = df["last_login"].fillna(df["signup_date"])

    # 9. Standardise name (title case, strip whitespace)
    df["name"] = df["name"].str.strip().str.title()

    # 10. Standardise email (lowercase)
    df["email"] = df["email"].str.strip().str.lower()

    # 11. Enforce data types
    df["user_id"]         = df["user_id"].astype(int)
    df["purchase_amount"] = df["purchase_amount"].astype(float)

    logger.info("Cleaning complete: %d rows remaining", len(df))
    return df


@timer
def enrich(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived columns."""
    cutoff = datetime.now() - timedelta(days=ACTIVE_DAYS)

    df["active_user"] = df["last_login"] >= cutoff

    df["days_since_signup"] = (
        (datetime.now() - df["signup_date"]).dt.days
    ).astype(int)

    df["purchase_tier"] = pd.cut(
        df["purchase_amount"],
        bins=[0, 100, 500, 1000, 5001],
        labels=["low", "medium", "high", "premium"],
    )

    logger.info(
        "Enriched: %d active users (%.1f%%)",
        df["active_user"].sum(),
        100 * df["active_user"].mean(),
    )
    return df


@timer
def save_clean(df: pd.DataFrame) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_FILE, index=False)
    logger.info("Clean data saved → %s  (%d rows)", PROCESSED_FILE, len(df))


def run(df: pd.DataFrame | None = None) -> pd.DataFrame:
    if df is None:
        df = load_raw()
    df = clean(df)
    df = enrich(df)
    save_clean(df)
    return df
