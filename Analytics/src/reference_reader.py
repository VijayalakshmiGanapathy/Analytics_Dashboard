"""Validated loading of the authoritative batch-to-rule reference."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import re
import pandas as pd

_BATCH_CODE = re.compile(r"^(B\d+)(?:_|$)", re.IGNORECASE)


@dataclass
class ReferenceResult:
    """Clean reference mappings and non-fatal data-quality diagnostics."""

    frame: pd.DataFrame
    warnings: list[str] = field(default_factory=list)


def load_batch_reference(path: Path, sheet_name: str,
                         required_columns: set[str] | frozenset[str]) -> ReferenceResult:
    """Load valid mappings, canonicalize batch codes, and remove duplicate pairs."""
    if not path.is_file():
        raise FileNotFoundError(f"static reference file not found: {path}")
    try:
        frame = pd.read_excel(path, sheet_name=sheet_name, engine="openpyxl", dtype=object)
    except ValueError as exc:
        raise ValueError(f"missing reference worksheet: {sheet_name}") from exc
    frame.columns = [str(column).strip() for column in frame.columns]
    missing_columns = sorted(required_columns.difference(frame.columns))
    if missing_columns:
        raise ValueError(f"reference missing required columns: {', '.join(missing_columns)}")
    warnings: list[str] = []
    empty = frame["Batch"].isna() | frame["Rule ID"].isna()
    empty |= frame["Batch"].astype(str).str.strip().eq("")
    empty |= frame["Rule ID"].astype(str).str.strip().eq("")
    if empty.any():
        warnings.append(f"discarded mappings with missing Batch/Rule ID: {int(empty.sum())}")
    valid = frame.loc[~empty].copy()
    valid["Batch"] = valid["Batch"].astype(str).str.strip()
    valid["Rule ID"] = valid["Rule ID"].astype(str).str.strip()
    valid.insert(1, "Batch Code", valid["Batch"].map(
        lambda value: match.group(1).upper() if (match := _BATCH_CODE.match(value)) else None
    ))
    invalid_batch = valid["Batch Code"].isna()
    if invalid_batch.any():
        warnings.append(f"discarded mappings with invalid Batch: {int(invalid_batch.sum())}")
        valid = valid.loc[~invalid_batch].copy()
    duplicates = valid.duplicated(["Batch Code", "Rule ID"])
    if duplicates.any():
        warnings.append(f"removed duplicate Batch/Rule mappings: {int(duplicates.sum())}")
        valid = valid.loc[~duplicates].copy()
    if valid.empty:
        raise ValueError("reference contains no valid Batch/Rule mappings")
    valid.insert(0, "Reference File", path.name)
    return ReferenceResult(valid.reset_index(drop=True), warnings)


def batch_rule_mapping(frame: pd.DataFrame) -> dict[str, set[str]]:
    """Build a dynamic canonical Batch to applicable Rule ID mapping."""
    return (frame.groupby("Batch Code")["Rule ID"]
            .agg(lambda values: set(values.astype(str))).to_dict())

