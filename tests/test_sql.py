import sqlite3

import pandas as pd
import pytest

from src.data_processing import DATA_PATH, load_customer_data, to_sql_table
from src.feature_engineering import add_customer_segments


@pytest.fixture(scope="module")
def connection():
    df = load_customer_data()
    conn = sqlite3.connect(":memory:")
    to_sql_table(df).to_sql("customer", conn, index=False)
    yield conn, df
    conn.close()


def test_sql_queries_reference_existing_columns(connection):
    conn, _ = connection
    columns = {row[1] for row in conn.execute("PRAGMA table_info(customer)")}
    sql = (DATA_PATH.parents[1] / "src" / "customer_analysis.sql").read_text(encoding="utf-8")
    for column in ["purchase_amount", "previous_purchases", "subscription_status", "age_group", "item_purchased"]:
        assert column in sql
        assert column in columns


def test_total_revenue_matches_pandas(connection):
    conn, df = connection
    (total,) = conn.execute("SELECT SUM(purchase_amount) FROM customer").fetchone()
    assert total == df["purchase_amount_usd"].sum()


def test_sql_segments_match_python_segments(connection):
    conn, df = connection
    sql_counts = dict(
        conn.execute(
            """
            SELECT CASE
                WHEN previous_purchases <= 1 THEN 'New'
                WHEN previous_purchases BETWEEN 2 AND 10 THEN 'Returning'
                ELSE 'Loyal'
            END AS segment, COUNT(*)
            FROM customer GROUP BY segment
            """
        ).fetchall()
    )
    python_counts = add_customer_segments(df)["customer_segment"].value_counts().to_dict()
    assert sql_counts == python_counts


def test_revenue_by_age_group_covers_all_rows(connection):
    conn, df = connection
    rows = conn.execute("SELECT age_group, SUM(purchase_amount) FROM customer GROUP BY age_group").fetchall()
    assert "nan" not in {group for group, _ in rows}
    assert sum(total for _, total in rows) == df["purchase_amount_usd"].sum()


def test_first_time_buyers_with_zero_previous_purchases_are_new():
    sql = (DATA_PATH.parents[1] / "src" / "customer_analysis.sql").read_text(encoding="utf-8")
    case = sql[sql.index("CASE", sql.index("Q7.")) : sql.index("END AS customer_segment")]
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE customer (previous_purchases INTEGER)")
    conn.executemany("INSERT INTO customer VALUES (?)", [(0,), (1,), (2,), (11,)])
    sql_segments = [row[0] for row in conn.execute(f"SELECT {case} END FROM customer ORDER BY previous_purchases")]
    conn.close()
    python_segments = add_customer_segments(pd.DataFrame({"previous_purchases": [0, 1, 2, 11]}))
    assert sql_segments == ["New", "New", "Returning", "Loyal"]
    assert sql_segments == list(python_segments["customer_segment"])
