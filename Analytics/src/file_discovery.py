"""Input discovery and filename metadata extraction."""
from dataclasses import dataclass
from pathlib import Path
import re

_NAME_RE = re.compile(r"^Comparison_(?P<batch>B\d+)_(?P<run>Run\d+)\.xlsx$", re.I)


@dataclass(frozen=True)
class InputFile:
    """A discovered report and its filename-derived metadata."""

    path: Path
    batch: str
    run: str


def parse_filename(path: Path) -> InputFile | None:
    """Parse a supported Comparison report filename."""
    match = _NAME_RE.match(path.name)
    if not match:
        return None
    return InputFile(path, match.group("batch").upper(), match.group("run").title())


def discover_files(batches_dir: Path, pattern: str) -> list[InputFile]:
    """Discover reports below each batch's ``Comparison Result`` directory."""
    if not batches_dir.is_dir():
        return []
    reports: list[InputFile] = []
    for batch_dir in sorted(path for path in batches_dir.iterdir() if path.is_dir()):
        comparison_dir = batch_dir / "Comparison Result"
        if not comparison_dir.is_dir():
            continue
        folder_match = re.match(r"^(B\d+)(?:_|$)", batch_dir.name, re.I)
        if not folder_match:
            continue
        folder_batch = folder_match.group(1).upper()
        for path in sorted(comparison_dir.glob(pattern)):
            item = parse_filename(path)
            if item is not None and item.batch == folder_batch:
                reports.append(item)
    return reports


def select_latest_files(reports: list[InputFile]) -> tuple[list[InputFile], list[InputFile]]:
    """Select the highest numeric Run for each batch and return excluded history."""
    latest: dict[str, InputFile] = {}
    for report in reports:
        current = latest.get(report.batch)
        run_number = int(report.run[3:])
        if current is None or run_number > int(current.run[3:]):
            latest[report.batch] = report
    selected = sorted(latest.values(), key=lambda item: item.batch)
    selected_paths = {item.path for item in selected}
    excluded = [item for item in reports if item.path not in selected_paths]
    return selected, excluded
