"""Build candy_model.db: a multi-fact model of the candy distributor CSVs.

Run from any folder:  python3 build_model.py
Source CSVs are only read. The database is rebuilt from scratch each time.
"""
import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "candy_model.db"

SCHEMA = """
CREATE TABLE candy_targets (            -- fact 2: one row per division, 2024 only
  division TEXT PRIMARY KEY, target REAL NOT NULL);
CREATE TABLE candy_factories (
  factory TEXT PRIMARY KEY, latitude REAL, longitude REAL);
CREATE TABLE candy_products (           -- shared dimension linking both facts
  division TEXT NOT NULL REFERENCES candy_targets(division),
  product_name TEXT NOT NULL,
  factory TEXT NOT NULL REFERENCES candy_factories(factory),
  product_id TEXT PRIMARY KEY, unit_price REAL, unit_cost REAL);
CREATE TABLE uszips (                   -- zip is TEXT to keep leading zeros
  zip TEXT PRIMARY KEY, lat REAL, lng REAL, city TEXT, state_id TEXT,
  state_name TEXT, population INTEGER, density REAL, county_name TEXT, timezone TEXT);
CREATE TABLE candy_sales (              -- fact 1: one row per order line
  row_id INTEGER PRIMARY KEY, order_id TEXT, order_date TEXT, ship_date TEXT,
  ship_mode TEXT, customer_id TEXT, country_region TEXT, city TEXT,
  state_province TEXT, postal_code TEXT, division TEXT, region TEXT,
  product_id TEXT NOT NULL REFERENCES candy_products(product_id),
  product_name TEXT, sales REAL, units INTEGER, gross_profit REAL, cost REAL);
CREATE INDEX ix_sales_product ON candy_sales(product_id);
CREATE INDEX ix_sales_postal ON candy_sales(postal_code);

-- Task 1. LEFT join: Canadian postal codes are not in uszips; keep those sales.
CREATE VIEW sales_with_zips AS
SELECT s.*, z.lat AS customer_lat, z.lng AS customer_lng, z.county_name,
       z.population AS zip_population
FROM candy_sales s LEFT JOIN uszips z ON z.zip = s.postal_code;

-- Task 2. Order lines with product and factory attributes.
-- Division comes from candy_products, which corrects 6 mislabelled sales rows.
CREATE VIEW sales_model AS
SELECT s.row_id, s.order_id, s.order_date, s.ship_date, s.ship_mode,
       s.customer_id, s.country_region, s.region, s.state_province, s.city,
       s.postal_code, s.customer_lat, s.customer_lng,
       p.division, p.product_id, p.product_name, p.unit_price, p.unit_cost,
       f.factory, f.latitude AS factory_lat, f.longitude AS factory_lng,
       s.sales, s.units, s.gross_profit, s.cost
FROM sales_with_zips s
JOIN candy_products p ON p.product_id = s.product_id
JOIN candy_factories f ON f.factory = p.factory;

-- Task 3. Sales are totalled BEFORE meeting targets, so targets never fan out.
CREATE VIEW actual_vs_target_2024 AS
SELECT t.division, ROUND(COALESCE(a.sales, 0), 2) AS sales_2024, t.target,
       ROUND(COALESCE(a.sales, 0) - t.target, 2) AS variance,
       ROUND(100.0 * COALESCE(a.sales, 0) / t.target, 1) AS pct_of_target
FROM candy_targets t
LEFT JOIN (SELECT division, SUM(sales) AS sales FROM sales_model
           WHERE order_date LIKE '2024-%' GROUP BY division) a USING (division);
"""

# Parents load before children so foreign keys hold.
SOURCES = [
    ("candy_targets", "Candy_Targets.csv"),
    ("candy_factories", "Candy_Factories.csv"),
    ("candy_products", "Candy_Products.csv"),
    ("uszips", "uszips.csv"),
    ("candy_sales", "Candy_Sales.csv"),
]


def snake(header):
    return header.strip().lower().replace(" ", "_").replace("/", "_")


def load(con, table, filename):
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({table})")]
    with open(HERE / filename, encoding="utf-8-sig", newline="") as fh:
        rows = [{snake(k): v for k, v in r.items()} for r in csv.DictReader(fh)]
    con.executemany(
        f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
        [[r[c].strip() or None for c in cols] for r in rows])
    return rows


def main():
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    raw = {table: load(con, table, f) for table, f in SOURCES}
    con.commit()

    one = lambda q: con.execute(q).fetchone()[0]
    for table, rows in raw.items():
        assert one(f"SELECT COUNT(*) FROM {table}") == len(rows), table
    for view in ("sales_with_zips", "sales_model"):
        assert one(f"SELECT COUNT(*) FROM {view}") == len(raw["candy_sales"]), view
    csv_sales = sum(float(r["sales"]) for r in raw["candy_sales"])
    csv_target = sum(float(r["target"]) for r in raw["candy_targets"])
    assert abs(one("SELECT SUM(sales) FROM sales_model") - csv_sales) < 0.01
    assert one("SELECT SUM(target) FROM actual_vs_target_2024") == csv_target
    assert not con.execute("PRAGMA foreign_key_check").fetchall()
    con.close()
    print(f"Built {DB.name}: {len(raw['candy_sales']):,} order lines, "
          f"${csv_sales:,.2f} sales, ${csv_target:,.0f} targets. All checks passed.")


if __name__ == "__main__":
    main()
