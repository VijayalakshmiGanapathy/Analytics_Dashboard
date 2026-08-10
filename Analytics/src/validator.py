"""Workbook and dataframe validation."""
from dataclasses import dataclass, field
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException


@dataclass
class ValidationResult:
    """A validation outcome with actionable diagnostics."""

    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def validate_workbook(path: Path, required_sheet: str | tuple[str, ...]) -> ValidationResult:
    """Validate readability and the required worksheet."""
    if not path.is_file():
        return ValidationResult(False, ["file does not exist"])
    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
        try:
            required = (required_sheet,) if isinstance(required_sheet, str) else required_sheet
            missing = [sheet for sheet in required if sheet not in workbook.sheetnames]
            if missing:
                return ValidationResult(False, [f"missing worksheet: {', '.join(missing)}"])
        finally:
            workbook.close()
    except (OSError, ValueError, KeyError, InvalidFileException) as exc:
        return ValidationResult(False, [f"Excel read failure: {exc}"])
    return ValidationResult(True)


def validate_dataframe(frame: pd.DataFrame, required: set[str] | frozenset[str],
                       valid_statuses: set[str]) -> ValidationResult:
    """Validate the analytical schema, identifiers, and status values."""
    errors: list[str] = []
    warnings: list[str] = []
    if frame.empty:
        errors.append("worksheet is empty")
    missing = sorted(required.difference(frame.columns))
    if missing:
        errors.append(f"missing required columns: {', '.join(missing)}")
    if errors:
        return ValidationResult(False, errors, warnings)
    for column in ("Domain", "Rule ID", "Status"):
        if frame[column].isna().any() or frame[column].astype(str).str.strip().eq("").any():
            errors.append(f"missing {column} value")
    invalid = sorted(set(frame["Status"].dropna().astype(str)) - valid_statuses)
    if invalid:
        warnings.append(f"unrecognized statuses retained: {', '.join(invalid)}")
    duplicate_count = int(frame.duplicated().sum())
    if duplicate_count:
        warnings.append(f"duplicate records retained: {duplicate_count}")
    return ValidationResult(not errors, errors, warnings)
