# StartupIQ --- AI-powered startup success prediction with explainable intelligence.
# Copyright (C) 2026 Pawan Simha R
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Dataset profiling / inspection.

Loads the raw dataset (auto-detecting the CSV) and produces a complete
structural and statistical profile: shape, dtypes, missingness, duplicates,
memory usage, unique counts, constant/identifier columns, and a classification
of columns into numeric / categorical / date / boolean / target-candidate.

Outputs a machine-readable JSON and a human-readable Markdown report under
``reports/data_profile/``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import get_config
from src.logging_config import get_logger
from src.paths import RAW_DATA_DIR, REPORTS_DATA_PROFILE_DIR
from src.utils.io import read_csv

logger = get_logger(__name__)

# Columns that look like unique identifiers and should not be modelled.
_ID_HINTS = ("permalink", "id", "uuid", "name", "homepage", "url", "email")
# Outcome-like column names (the prediction target usually lives here).
_TARGET_HINTS = ("status", "outcome", "label", "success", "result", "target")


@dataclass
class DatasetProfile:
    """Structured container holding the full dataset profile."""

    n_rows: int = 0
    n_cols: int = 0
    columns: list[str] = field(default_factory=list)
    dtypes: dict[str, str] = field(default_factory=dict)
    missing_counts: dict[str, int] = field(default_factory=dict)
    missing_pct: dict[str, float] = field(default_factory=dict)
    duplicate_rows: int = 0
    memory_usage_bytes: int = 0
    unique_counts: dict[str, int] = field(default_factory=dict)
    constant_columns: list[str] = field(default_factory=list)
    identifier_columns: list[str] = field(default_factory=list)
    target_candidates: list[str] = field(default_factory=list)
    numeric_columns: list[str] = field(default_factory=list)
    categorical_columns: list[str] = field(default_factory=list)
    date_columns: list[str] = field(default_factory=list)
    boolean_columns: list[str] = field(default_factory=list)
    numeric_summary: dict[str, dict[str, float]] = field(default_factory=dict)
    target_value_counts: dict[str, dict[str, int]] = field(default_factory=dict)


class DataProfiler:
    """Inspects a raw dataset and builds a :class:`DatasetProfile`."""

    def __init__(self, raw_dir: Path = RAW_DATA_DIR) -> None:
        self.raw_dir = Path(raw_dir)
        self.profile = DatasetProfile()

    # ------------------------------------------------------------------ #
    # Loading
    # ------------------------------------------------------------------ #
    def _detect_csv(self) -> Path:
        """Find the single CSV in the raw directory (raises if ambiguous)."""
        candidates = sorted(self.raw_dir.glob("*.csv"))
        if not candidates:
            raise FileNotFoundError(f"No CSV found in {self.raw_dir}")
        if len(candidates) > 1:
            logger.warning("Multiple CSVs found; using %s", candidates[0].name)
        logger.info("Detected raw dataset: %s", candidates[0].name)
        return candidates[0]

    def load(self) -> pd.DataFrame:
        """Load the raw dataset into a DataFrame."""
        path = self._detect_csv()
        return read_csv(path)

    # ------------------------------------------------------------------ #
    # Profiling
    # ------------------------------------------------------------------ #
    def profile_dataframe(self, df: pd.DataFrame) -> DatasetProfile:
        """Compute the full profile for ``df`` and store it on ``self.profile``."""
        logger.info("Profiling DataFrame with shape=%s", df.shape)
        p = self.profile
        p.n_rows, p.n_cols = df.shape
        p.columns = list(df.columns)
        p.dtypes = {c: str(t) for c, t in df.dtypes.items()}
        p.missing_counts = {c: int(df[c].isna().sum()) for c in df.columns}
        p.missing_pct = {
            c: round(float(df[c].isna().mean() * 100), 3) for c in df.columns
        }
        p.duplicate_rows = int(df.duplicated().sum())
        p.memory_usage_bytes = int(df.memory_usage(deep=True).sum())
        p.unique_counts = {c: int(df[c].nunique(dropna=False)) for c in df.columns}

        # Constant columns (single unique non-null value, or all null).
        p.constant_columns = [
            c for c in df.columns if df[c].nunique(dropna=False) <= 1
        ]
        # Identifier columns (unique per row and name hints).
        p.identifier_columns = [
            c
            for c in df.columns
            if (df[c].is_unique and not df[c].isna().all())
            or any(h in c.lower() for h in _ID_HINTS)
        ]
        # Target candidates (name hints + low-cardinality object column).
        p.target_candidates = [
            c
            for c in df.columns
            if c.lower() in _TARGET_HINTS
            or (df[c].dtype == object and df[c].nunique(dropna=False) <= 10)
        ]

        # Column type classification based on inferred dtypes.
        p.numeric_columns = [
            c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])
        ]
        p.boolean_columns = [
            c for c in df.columns if pd.api.types.is_bool_dtype(df[c])
        ]
        # Date columns: names containing date/at/_at and parseable.
        p.date_columns = self._detect_date_columns(df)
        # Categorical: remaining object columns not identifiers/dates/targets.
        reserved = set(
            p.identifier_columns + p.date_columns + p.target_candidates + p.boolean_columns
        )
        p.categorical_columns = [
            c
            for c in df.columns
            if c not in reserved and df[c].dtype == object
        ]

        # Numeric summary statistics.
        for c in p.numeric_columns:
            col = df[c].dropna()
            if len(col):
                p.numeric_summary[c] = {
                    "min": float(col.min()),
                    "max": float(col.max()),
                    "mean": round(float(col.mean()), 4),
                    "std": round(float(col.std()), 4),
                    "median": float(col.median()),
                    "q25": float(col.quantile(0.25)),
                    "q75": float(col.quantile(0.75)),
                    "skew": round(float(col.skew()), 4),
                }

        # Target value counts for candidate columns.
        for c in p.target_candidates:
            vc = df[c].value_counts(dropna=False)
            p.target_value_counts[c] = {
                str(k): int(v) for k, v in vc.items()
            }

        logger.info(
            "Profile complete: %d numeric, %d categorical, %d date, %d bool.",
            len(p.numeric_columns),
            len(p.categorical_columns),
            len(p.date_columns),
            len(p.boolean_columns),
        )
        return p

    @staticmethod
    def _detect_date_columns(df: pd.DataFrame) -> list[str]:
        """Heuristically detect datetime columns by name and parseability."""
        date_cols: list[str] = []
        for c in df.columns:
            name_ok = ("date" in c.lower()) or c.lower().endswith("_at")
            if not name_ok or df[c].dtype != object:
                continue
            parsed = pd.to_datetime(df[c], errors="coerce")
            if parsed.notna().sum() / max(len(df) - df[c].isna().sum(), 1) > 0.5:
                date_cols.append(c)
        return date_cols

    # ------------------------------------------------------------------ #
    # Reporting
    # ------------------------------------------------------------------ #
    def to_dict(self) -> dict[str, Any]:
        """Serialise the profile to a plain dictionary."""
        return {
            "n_rows": self.profile.n_rows,
            "n_cols": self.profile.n_cols,
            "columns": self.profile.columns,
            "dtypes": self.profile.dtypes,
            "missing_counts": self.profile.missing_counts,
            "missing_pct": self.profile.missing_pct,
            "duplicate_rows": self.profile.duplicate_rows,
            "memory_usage_mb": round(self.profile.memory_usage_bytes / 1e6, 3),
            "unique_counts": self.profile.unique_counts,
            "constant_columns": self.profile.constant_columns,
            "identifier_columns": self.profile.identifier_columns,
            "target_candidates": self.profile.target_candidates,
            "numeric_columns": self.profile.numeric_columns,
            "categorical_columns": self.profile.categorical_columns,
            "date_columns": self.profile.date_columns,
            "boolean_columns": self.profile.boolean_columns,
            "numeric_summary": self.profile.numeric_summary,
            "target_value_counts": self.profile.target_value_counts,
        }

    def save(self, out_dir: Path = REPORTS_DATA_PROFILE_DIR) -> tuple[Path, Path]:
        """Write JSON and Markdown reports; return their paths."""
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        json_path = out_dir / "profile.json"
        md_path = out_dir / "profile.md"
        json_path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        md_path.write_text(self._to_markdown(), encoding="utf-8")
        logger.info("Saved profile report to %s", json_path)
        return json_path, md_path

    def _to_markdown(self) -> str:
        """Render the profile as Markdown."""
        p = self.profile
        lines: list[str] = []
        lines.append("# Dataset Profile Report\n")
        lines.append(f"- **Rows:** {p.n_rows:,}")
        lines.append(f"- **Columns:** {p.n_cols}")
        lines.append(f"- **Duplicate rows:** {p.duplicate_rows}")
        lines.append(f"- **Memory usage:** {p.memory_usage_bytes / 1e6:.2f} MB\n")

        lines.append("## Column Overview\n")
        lines.append(
            "| Column | Dtype | Missing % | Unique | Constant | ID | "
            "Numeric | Categorical | Date | Bool |"
        )
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for c in p.columns:
            lines.append(
                f"| {c} | {p.dtypes[c]} | {p.missing_pct[c]} | {p.unique_counts[c]} | "
                f"{c in p.constant_columns} | {c in p.identifier_columns} | "
                f"{c in p.numeric_columns} | {c in p.categorical_columns} | "
                f"{c in p.date_columns} | {c in p.boolean_columns} |"
            )

        lines.append("\n## Target Candidates\n")
        for c in p.target_candidates:
            lines.append(f"### `{c}`")
            for k, v in p.target_value_counts.get(c, {}).items():
                lines.append(f"- {k}: {v:,}")
            lines.append("")

        lines.append("## Numeric Summary\n")
        if p.numeric_summary:
            lines.append("| Column | Min | Max | Mean | Std | Median | Skew |")
            lines.append("| --- | --- | --- | --- | --- | --- | --- |")
            for c, s in p.numeric_summary.items():
                lines.append(
                    f"| {c} | {s['min']:.0f} | {s['max']:.0f} | {s['mean']:.2f} | "
                    f"{s['std']:.2f} | {s['median']:.0f} | {s['skew']} |"
                )
        return "\n".join(lines)


def run_profiling(out_dir: Path | None = None) -> DatasetProfile:
    """Convenience: profile the detected raw dataset and persist the report."""
    profiler = DataProfiler()
    df = profiler.load()
    profiler.profile_dataframe(df)
    profiler.save(out_dir or REPORTS_DATA_PROFILE_DIR)
    return profiler.profile


if __name__ == "__main__":
    get_config()
    run_profiling()
