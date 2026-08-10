"""Domain-level analytics."""
import pandas as pd
from .config import STATUSES


def analyze_domains(frame: pd.DataFrame) -> pd.DataFrame:
    """Calculate exact status metrics by domain."""
    base = frame.groupby("Domain").agg(Total_Records=("Status", "size"))
    statuses = pd.crosstab(frame["Domain"], frame["Status"]).reindex(columns=STATUSES, fill_value=0)
    result = base.join(statuses).reset_index()
    outcomes = pd.crosstab(frame["Domain"], frame["Outcome"]).reindex(
        columns=["Pass", "Fail", "Unclassified"], fill_value=0)
    result["Successful Comparison"] = result["Domain"].map(outcomes["Pass"]).fillna(0).astype(int)
    result["Failed Comparison"] = result["Domain"].map(outcomes["Fail"]).fillna(0).astype(int)
    result["Unclassified"] = result["Domain"].map(outcomes["Unclassified"]).fillna(0).astype(int)
    classified = result["Successful Comparison"] + result["Failed Comparison"]
    result["Pass %"] = result["Successful Comparison"].div(classified).mul(100).fillna(0)
    result["Fail %"] = result["Failed Comparison"].div(classified).mul(100).fillna(0)
    result["Failure Rate"] = result["Fail %"]
    return result.sort_values("Fail", ascending=False).reset_index(drop=True)


def domain_batch(frame: pd.DataFrame) -> pd.DataFrame:
    """Count records for each domain and batch."""
    return pd.crosstab(frame["Domain"], frame["Batch"])
