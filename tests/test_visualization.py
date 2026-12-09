import pandas as pd

from src.data_processing import load_customer_data
from src.feature_engineering import add_customer_segments
from src.visualization import average_purchase_by, revenue_by, revenue_by_category, segment_summary


def _sample():
    return pd.DataFrame(
        {
            "customer_id": [1, 2, 3, 4],
            "season": ["Winter", "Summer", "Winter", "Fall"],
            "purchase_amount_usd": [10.0, 30.0, 25.0, 5.0],
        }
    )


def test_revenue_by_sorts_descending_and_limits():
    result = revenue_by(_sample(), "season")
    assert list(result["season"]) == ["Winter", "Summer", "Fall"]
    assert list(result["purchase_amount_usd"]) == [35.0, 30.0, 5.0]
    assert len(revenue_by(_sample(), "season", top=2)) == 2


def test_average_purchase_by_renames_column():
    result = average_purchase_by(_sample(), "season", sort=True)
    assert list(result.columns) == ["season", "avg_purchase_amount"]
    assert result.iloc[0]["season"] == "Summer"


def test_category_revenue_matches_total():
    df = load_customer_data()
    assert revenue_by_category(df)["purchase_amount_usd"].sum() == df["purchase_amount_usd"].sum()


def test_segment_summary_counts_every_customer():
    df = add_customer_segments(load_customer_data())
    summary = segment_summary(df)
    assert summary["customers"].sum() == len(df)
    assert set(summary["customer_segment"]) == {"New", "Returning", "Loyal"}
