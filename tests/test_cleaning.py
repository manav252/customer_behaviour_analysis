import pandas as pd

from src.data_processing import clean_column_names, load_customer_data
from src.feature_engineering import add_customer_segments
from src.utils import currency_usd


def test_clean_column_names_produces_snake_case():
    df = pd.DataFrame(columns=[" Customer ID", "Purchase Amount (USD)", "Review Rating"])
    assert list(clean_column_names(df).columns) == ["customer_id", "purchase_amount_usd", "review_rating"]


def test_loaded_data_has_no_duplicates_or_missing_amounts():
    df = load_customer_data()
    assert not df.duplicated().any()
    assert df["purchase_amount_usd"].notna().all()
    assert df["customer_id"].is_unique


def test_age_groups_cover_every_customer():
    df = load_customer_data()
    assert df["age_group"].notna().all()


def test_customer_segments_match_sql_definition():
    # Same rules as Q7 in src/customer_analysis.sql: 0-1 = New, 2-10 = Returning, >10 = Loyal.
    df = pd.DataFrame({"previous_purchases": [1, 2, 10, 11, 50]})
    segments = add_customer_segments(df)["customer_segment"]
    assert list(segments) == ["New", "Returning", "Returning", "Loyal", "Loyal"]


def test_currency_usd_formats_thousands_and_cents():
    assert currency_usd(1234.5) == "$1,234.50"
    assert currency_usd(0) == "$0.00"


def test_rows_with_invalid_amounts_are_dropped(tmp_path):
    csv = tmp_path / "sample.csv"
    csv.write_text(
        "Customer ID,Age,Purchase Amount (USD)\n1,30,20\n2,40,abc\n3,50,-5\n4,60,\n5,25,0\n",
        encoding="utf-8",
    )
    df = load_customer_data(csv)
    assert list(df["customer_id"]) == [1]
