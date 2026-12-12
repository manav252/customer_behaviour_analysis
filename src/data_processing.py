from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "customer_shopping_behavior.csv"


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Convert raw CSV column names into SQL/Python-friendly snake_case names."""
    cleaned_df = df.copy()
    cleaned_df.columns = (
        cleaned_df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("(", "", regex=False)
        .str.replace(")", "", regex=False)
    )
    return cleaned_df


def load_customer_data(path: Path = DATA_PATH) -> pd.DataFrame:
    """Load and lightly clean the customer shopping behavior dataset."""
    df = pd.read_csv(path)
    df = clean_column_names(df)
    df = df.drop_duplicates()
    df["purchase_amount_usd"] = pd.to_numeric(
        df["purchase_amount_usd"], errors="coerce"
    )
    df = df[df["purchase_amount_usd"] > 0].reset_index(drop=True)
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    df["age_group"] = pd.cut(
        df["age"],
        bins=[0, 24, 34, 44, 54, float("inf")],
        labels=["18-24", "25-34", "35-44", "45-54", "55+"],
    )
    return df


def to_sql_table(df: pd.DataFrame) -> pd.DataFrame:
    """Shape cleaned data like the ``customer`` table used in customer_analysis.sql.

    The SQL queries refer to ``purchase_amount`` rather than ``purchase_amount_usd``
    and expect ``age_group`` as plain text, with unknown ages left as NULL.
    """
    table = df.rename(columns={"purchase_amount_usd": "purchase_amount"})
    if "age_group" in table.columns:
        # Keep unknown ages as NULL rather than the string "nan".
        table["age_group"] = table["age_group"].astype(object).where(table["age_group"].notna(), None)
    return table
