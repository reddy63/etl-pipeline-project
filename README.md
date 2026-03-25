# ETL Pipeline Project

A production-style end-to-end ETL pipeline in Python that generates synthetic user data,
cleans it with pandas, and loads it into PostgreSQL.

## Architecture

```
Extract                  Transform               Load
──────────────────────   ─────────────────────   ─────────────────────
Faker (10,000 records) → pandas cleaning       → PostgreSQL (etl_db)
       ↓                       ↓                       ↓
data/raw/users_raw.csv  data/processed/         table: users
                        users_clean.csv
```

## Project Structure

```
etl-pipeline-project/
├── data/
│   ├── raw/            ← generated raw CSV (gitignored)
│   └── processed/      ← cleaned CSV (gitignored)
├── src/
│   ├── config.py       ← all settings via env vars
│   ├── extract.py      ← data generation with Faker
│   ├── transform.py    ← pandas cleaning + enrichment
│   ├── load.py         ← PostgreSQL load via SQLAlchemy
│   └── utils.py        ← logger + timer decorator
├── logs/               ← ETL run logs (auto-created)
├── main.py             ← pipeline orchestrator
├── scheduler.py        ← optional daily scheduler
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone
```bash
git clone https://github.com/reddy63/etl-pipeline-project.git
cd etl-pipeline-project
```

### 2. Install dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

### 4. Create the database
```bash
psql -U postgres -c "CREATE DATABASE etl_db;"
```

### 5. Run the pipeline
```bash
python main.py
```

## Docker (optional)
```bash
docker-compose up --build
```

## Sample Output
```
2026-03-25 10:00:01 | INFO     | etl.main | [1/3] EXTRACT — generating synthetic data
2026-03-25 10:00:03 | INFO     | etl.main |       Records generated: 10200
2026-03-25 10:00:03 | INFO     | etl.main | [2/3] TRANSFORM — cleaning and enriching
2026-03-25 10:00:04 | INFO     | etl.main |       Records after cleaning: 9721
2026-03-25 10:00:04 | INFO     | etl.main | [3/3] LOAD — inserting into PostgreSQL
2026-03-25 10:00:06 | INFO     | src.load | Loaded 9721 rows into PostgreSQL table 'users'
2026-03-25 10:00:06 | INFO     | src.load | Validation — total: 9721 | active: 4832 | avg_purchase: $2487.33
2026-03-25 10:00:06 | INFO     | etl.main | ETL PIPELINE — DONE  (5.21s total)
```

## Schema

| Column            | Type          | Description                        |
|-------------------|---------------|------------------------------------|
| user_id           | INTEGER (PK)  | Unique user identifier             |
| name              | VARCHAR(150)  | Full name (title case)             |
| email             | VARCHAR(255)  | Validated, lowercase email         |
| city              | VARCHAR(100)  | City name                          |
| signup_date       | DATE          | Account creation date              |
| last_login        | DATE          | Most recent login                  |
| purchase_amount   | NUMERIC(10,2) | Total purchase value               |
| active_user       | BOOLEAN       | Logged in within last 90 days      |
| days_since_signup | INTEGER       | Days since account created         |
| purchase_tier     | VARCHAR(20)   | low / medium / high / premium      |
