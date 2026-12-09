import pandas as pd

AMOUNT = "purchase_amount_usd"


def revenue_by(df: pd.DataFrame, column: str, top: int | None = None) -> pd.DataFrame:
    """Total revenue per value of ``column``, highest first."""
    result = df.groupby(column, as_index=False, observed=True)[AMOUNT].sum().sort_values(AMOUNT, ascending=False)
    return result.head(top) if top is not None else result


def revenue_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """Return category-level revenue for charts or Power BI validation."""
    return revenue_by(df, "category")


def average_purchase_by(df: pd.DataFrame, column: str, sort: bool = False) -> pd.DataFrame:
    """Average purchase amount per value of ``column``."""
    result = (
        df.groupby(column, as_index=False, observed=True)[AMOUNT]
        .mean()
        .rename(columns={AMOUNT: "avg_purchase_amount"})
    )
    return result.sort_values("avg_purchase_amount", ascending=False) if sort else result


def segment_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Customer count and average spend per customer segment."""
    return (
        df.groupby("customer_segment", observed=True)
        .agg(customers=("customer_id", "count"), avg_spend=(AMOUNT, "mean"))
        .reset_index()
    )
