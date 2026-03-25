"""load.py — Load cleaned data into PostgreSQL via SQLAlchemy."""

import pandas as pd
from sqlalchemy import (
    create_engine, text,
    Column, Integer, String, Float, Date, Boolean, Numeric,
    MetaData, Table
)
from sqlalchemy.exc import SQLAlchemyError

from src.config import DB_URL, TABLE_NAME, BATCH_SIZE, PROCESSED_FILE
from src.utils import get_logger, timer

logger = get_logger(__name__)


DDL = f"""
CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
    user_id          INTEGER       PRIMARY KEY,
    name             VARCHAR(150)  NOT NULL,
    email            VARCHAR(255)  NOT NULL UNIQUE,
    city             VARCHAR(100),
    signup_date      DATE,
    last_login       DATE,
    purchase_amount  NUMERIC(10,2),
    active_user      BOOLEAN,
    days_since_signup INTEGER,
    purchase_tier    VARCHAR(20)
);
"""


def get_engine():
    engine = create_engine(DB_URL, pool_pre_ping=True)
    logger.info("Connected to PostgreSQL: %s", DB_URL.split("@")[-1])
    return engine


@timer
def create_table(engine) -> None:
    with engine.connect() as conn:
        conn.execute(text(DDL))
        conn.commit()
    logger.info("Table '%s' ready", TABLE_NAME)


@timer
def load_data(df: pd.DataFrame, engine) -> int:
    """Insert rows in batches. Returns total rows inserted."""
    # Convert types for PostgreSQL compatibility
    df = df.copy()
    df["signup_date"]  = pd.to_datetime(df["signup_date"]).dt.date
    df["last_login"]   = pd.to_datetime(df["last_login"]).dt.date
    df["active_user"]  = df["active_user"].astype(bool)
    df["purchase_tier"] = df["purchase_tier"].astype(str)

    total = 0
    for start in range(0, len(df), BATCH_SIZE):
        batch = df.iloc[start : start + BATCH_SIZE]
        batch.to_sql(
            TABLE_NAME,
            engine,
            if_exists="append",
            index=False,
            method="multi",
        )
        total += len(batch)
        logger.debug("Inserted rows %d–%d", start + 1, start + len(batch))

    logger.info("Loaded %d rows into PostgreSQL table '%s'", total, TABLE_NAME)
    return total


@timer
def validate(engine) -> None:
    """Run quick sanity checks after load."""
    with engine.connect() as conn:
        count  = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE_NAME}")).scalar()
        active = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE_NAME} WHERE active_user = TRUE")).scalar()
        avg_p  = conn.execute(text(f"SELECT ROUND(AVG(purchase_amount),2) FROM {TABLE_NAME}")).scalar()

    logger.info("Validation — total: %d | active: %d | avg_purchase: $%s", count, active, avg_p)


def run(df: pd.DataFrame | None = None) -> None:
    if df is None:
        df = pd.read_csv(PROCESSED_FILE)
    engine = get_engine()
    create_table(engine)

    # Truncate before reload (idempotent pipeline)
    with engine.connect() as conn:
        conn.execute(text(f"TRUNCATE TABLE {TABLE_NAME} RESTART IDENTITY"))
        conn.commit()

    load_data(df, engine)
    validate(engine)
    engine.dispose()
