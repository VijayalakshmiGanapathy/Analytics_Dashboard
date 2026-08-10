"""Batch-level analytics."""
import pandas as pd
from .config import STATUSES


def analyze_batches(frame: pd.DataFrame, reference: pd.DataFrame | None = None) -> pd.DataFrame:
    """Calculate batch metrics, using authoritative applicability when provided."""
    if reference is None:
        base = frame.groupby("Batch").agg(
            Total_Records=("Status", "size"), Total_Rules=("Rule ID", "nunique")
        )
        statuses = pd.crosstab(frame["Batch"], frame["Status"]).reindex(columns=STATUSES, fill_value=0)
        result = base.join(statuses).reset_index()
    else:
        applicable = reference[["Batch Code", "Rule ID"]].drop_duplicates().rename(
            columns={"Batch Code": "Batch"})
        matched = applicable.merge(frame, on=["Batch", "Rule ID"], how="left")
        base = applicable.groupby("Batch").agg(Total_Applicable_Rules=("Rule ID", "nunique"))
        with_results = matched.loc[matched["Status"].notna()]
        coverage = with_results.groupby("Batch").agg(
            Rules_With_Results=("Rule ID", "nunique"), Total_Records=("Status", "size")
        )
        statuses = pd.crosstab(with_results["Batch"], with_results["Status"]).reindex(
            columns=STATUSES, fill_value=0)
        result = base.join(coverage).join(statuses).fillna(0).reset_index()
        result["Total_Rules"] = result["Rules_With_Results"].astype(int)
        result["Applicable_Rules_Without_Results"] = (
            result["Total_Applicable_Rules"] - result["Rules_With_Results"]
        ).astype(int)
        result["Coverage"] = result["Rules_With_Results"].div(
            result["Total_Applicable_Rules"]).mul(100)
        observed = pd.crosstab(with_results["Batch"], with_results["Status"])
        other_columns = [column for column in observed if column not in STATUSES]
        result["Other Observed Statuses"] = result["Batch"].map(
            observed[other_columns].sum(axis=1) if other_columns else {}
        ).fillna(0).astype(int)
        for status in STATUSES:
            result[f"{status} Percentage"] = result[status].div(
                result["Total_Applicable_Rules"]).mul(100)
    outcome_source = with_results if reference is not None else frame
    outcomes = pd.crosstab(outcome_source["Batch"], outcome_source["Outcome"]).reindex(
        columns=["Pass", "Fail", "Unclassified"], fill_value=0)
    result["Successful Comparison"] = result["Batch"].map(outcomes["Pass"]).fillna(0).astype(int)
    result["Failed Comparison"] = result["Batch"].map(outcomes["Fail"]).fillna(0).astype(int)
    result["Unclassified"] = result["Batch"].map(outcomes["Unclassified"]).fillna(0).astype(int)
    classified = result["Successful Comparison"] + result["Failed Comparison"]
    result["Pass %"] = result["Successful Comparison"].div(classified).mul(100).fillna(0)
    result["Fail %"] = result["Failed Comparison"].div(classified).mul(100).fillna(0)
    result["Pending Update"] = result["Update Noted"]
    denominator = (result["Total_Applicable_Rules"] if reference is not None
                   else result["Total_Records"])
    result["Failure Rate"] = result["Fail %"]
    return result.sort_values("Batch").reset_index(drop=True)
