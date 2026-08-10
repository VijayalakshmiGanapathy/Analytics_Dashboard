"""Rule analytics and rule-by-batch matrix."""
import pandas as pd
from .config import STATUSES


def analyze_rules(frame: pd.DataFrame) -> pd.DataFrame:
    """Calculate status counts and rates for every rule."""
    identity = ["Domain", "Rule ID"]
    base = frame.groupby(identity).agg(
        Batches_Evaluated=("Batch", "nunique"), Total_Occurrences=("Status", "size")
    )
    statuses = pd.crosstab([frame["Domain"], frame["Rule ID"]], frame["Status"]).reindex(columns=STATUSES, fill_value=0)
    result = base.join(statuses).reset_index()
    outcomes = pd.crosstab([frame["Domain"], frame["Rule ID"]], frame["Outcome"]).reindex(
        columns=["Pass", "Fail", "Unclassified"], fill_value=0)
    keys = pd.MultiIndex.from_frame(result[identity])
    result["Successful Comparison"] = outcomes["Pass"].reindex(keys, fill_value=0).to_numpy()
    result["Failed Comparison"] = outcomes["Fail"].reindex(keys, fill_value=0).to_numpy()
    result["Unclassified"] = outcomes["Unclassified"].reindex(keys, fill_value=0).to_numpy()
    classified = result["Successful Comparison"] + result["Failed Comparison"]
    result["Pass %"] = result["Successful Comparison"].div(classified).mul(100).fillna(0)
    result["Fail %"] = result["Failed Comparison"].div(classified).mul(100).fillna(0)
    denominator = result["Total_Occurrences"]
    result["Failure Rate"] = result["Fail %"]
    result["Warning Rate"] = result["Pass (Warning)"].div(denominator).mul(100)
    result["Update Rate"] = result["Updated"].div(denominator).mul(100)
    return result.sort_values(["Fail", "Pass (Warning)"], ascending=False).reset_index(drop=True)


def rule_batch_matrix(frame: pd.DataFrame) -> pd.DataFrame:
    """Build a deterministic rule-by-batch matrix; join mixed statuses visibly."""
    def combine(values: pd.Series) -> str:
        return " / ".join(sorted(set(values.astype(str))))
    return frame.pivot_table(index=["Domain", "Rule ID"], columns="Batch", values="Status", aggfunc=combine, fill_value="—")
