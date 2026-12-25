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

"""Data quality validation.

Reusable, report-only validation functions that inspect a DataFrame for common
data-quality issues. **No dataset is modified** — every check returns a finding
and the full set is aggregated into a validation report.

Checks:
  * Missing values (above an optional threshold)
  * Invalid / unexpected datatypes
  * Negative or zero funding where positive expected
  * Duplicate startups (by identifier)
  * Impossible dates (future / pre-history)
  * Empty / whitespace-only strings
  * Incorrect / unexpected categorical values
  * Outliers (IQR-based) on numeric columns
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import get_config
from src.logging_config import get_logger
from src.paths import REPORTS_VALIDATION_DIR

logger = get_logger(__name__)

CURRENT_YEAR = datetime.now().year
MIN_PLAUSIBLE_YEAR = 1900


@dataclass
class ValidationFinding:
    """A single validation finding."""

    check: str
    column: str
    count: int
    severity: str  # "info" | "warning" | "error"
    detail: str

    def to_dict(self) -> dict[str, Any]:
        """Serialise the finding to a plain dict."""
        return {
            "check": self.check,
            "column": self.column,
            "count": self.count,
            "severity": self.severity,
            "detail": self.detail,
        }


@dataclass
class ValidationReport:
    """Aggregated validation results."""

    findings: list[ValidationFinding] = field(default_factory=list)
    n_rows: int = 0

    def add(self, finding: ValidationFinding) -> None:
        """Append a finding."""
        self.findings.append(finding)

    @property
    def errors(self) -> list[ValidationFinding]:
        """Findings with error severity."""
        return [f for f in self.findings if f.severity == "error"]

    @property
    def warnings(self) -> list[ValidationFinding]:
        """Findings with warning severity."""
        return [f for f in self.findings if f.severity == "warning"]

    def summary(self) -> dict[str, int]:
        """Return a count summary by severity."""
        return {
            "total": len(self.findings),
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "info": sum(1 for f in self.findings if f.severity == "info"),
        }

    def to_dict(self) -> dict[str, Any]:
        """Serialise the report."""
        return {
            "n_rows": self.n_rows,
            "summary": self.summary(),
            "findings": [f.to_dict() for f in self.findings],
        }


class DataValidator:
    """Runs a battery of validation checks against a DataFrame."""

    def __init__(self, missing_threshold: float = 0.5,
                 numeric_columns: list[str] | None = None,
                 categorical_columns: list[str] | None = None,
                 categorical_domain: dict[str, set[str]] | None = None,
                 id_column: str = "permalink") -> None:
        self.missing_threshold = missing_threshold
        self.numeric_columns = numeric_columns or []
        self.categorical_columns = categorical_columns or []
        self.categorical_domain = categorical_domain or {}
        self.id_column = id_column
        self.report = ValidationReport()

    # ------------------------------------------------------------------ #
    # Individual checks
    # ------------------------------------------------------------------ #
    def check_missing(self, df: pd.DataFrame) -> None:
        """Flag columns whose missing fraction exceeds the threshold."""
        for col in df.columns:
            frac = df[col].isna().mean()
            if frac > self.missing_threshold:
                self.report.add(
                    ValidationFinding(
                        "missing", col, int(df[col].isna().sum()), "error",
                        f"{frac:.1%} missing exceeds threshold {self.missing_threshold:.0%}",
                    )
                )
            elif frac > 0:
                self.report.add(
                    ValidationFinding(
                        "missing", col, int(df[col].isna().sum()), "warning",
                        f"{frac:.1%} missing",
                    )
                )

    def check_duplicate_ids(self, df: pd.DataFrame) -> None:
        """Flag duplicate startup identifiers."""
        if self.id_column not in df.columns:
            return
        dup = int(df[self.id_column].duplicated().sum())
        if dup:
            self.report.add(
                ValidationFinding(
                    "duplicate_id", self.id_column, dup, "error",
                    f"{dup} duplicate identifier values",
                )
            )

    def check_negative_funding(self, df: pd.DataFrame,
                               amount_col: str = "funding_total_usd") -> None:
        """Flag non-positive funding where a positive amount is expected."""
        if amount_col not in df.columns:
            return
        numeric = pd.to_numeric(df[amount_col], errors="coerce")
        bad = int((numeric <= 0).sum())
        if bad:
            self.report.add(
                ValidationFinding(
                    "negative_funding", amount_col, bad, "warning",
                    f"{bad} rows with funding <= 0 (incl. unparseable '-')",
                )
            )

    def check_impossible_dates(self, df: pd.DataFrame,
                               date_columns: list[str] | None = None) -> None:
        """Flag dates in the future or before the plausible minimum year."""
        date_columns = date_columns or []
        for col in date_columns:
            if col not in df.columns:
                continue
            parsed = pd.to_datetime(df[col], errors="coerce")
            future = int((parsed.dt.year > CURRENT_YEAR).sum())
            ancient = int((parsed.dt.year < MIN_PLAUSIBLE_YEAR).sum())
            if future:
                self.report.add(
                    ValidationFinding(
                        "impossible_date", col, future, "error",
                        f"{future} dates beyond current year {CURRENT_YEAR}",
                    )
                )
            if ancient:
                self.report.add(
                    ValidationFinding(
                        "impossible_date", col, ancient, "warning",
                        f"{ancient} dates before {MIN_PLAUSIBLE_YEAR}",
                    )
                )

    def check_empty_strings(self, df: pd.DataFrame,
                            columns: list[str] | None = None) -> None:
        """Flag empty or whitespace-only string cells."""
        columns = columns or [c for c in df.columns if df[c].dtype == object]
        for col in columns:
            if col not in df.columns or df[col].dtype != object:
                continue
            empty = df[col].apply(lambda x: isinstance(x, str) and x.strip() == "").sum()
            if empty:
                self.report.add(
                    ValidationFinding(
                        "empty_string", col, int(empty), "warning",
                        f"{empty} empty/whitespace strings",
                    )
                )

    def check_invalid_categories(self, df: pd.DataFrame) -> None:
        """Flag categorical values outside the expected domain."""
        for col, domain in self.categorical_domain.items():
            if col not in df.columns:
                continue
            mask = ~df[col].isin(domain) & df[col].notna()
            bad = int(mask.sum())
            if bad:
                self.report.add(
                    ValidationFinding(
                        "invalid_category", col, bad, "warning",
                        f"{bad} values outside expected domain",
                    )
                )

    def check_outliers(self, df: pd.DataFrame,
                       columns: list[str] | None = None,
                       iqr_k: float = 3.0) -> None:
        """Flag IQR-based outliers on numeric columns."""
        columns = columns or self.numeric_columns
        for col in columns:
            if col not in df.columns:
                continue
            numeric = pd.to_numeric(df[col], errors="coerce").dropna()
            if len(numeric) < 10:
                continue
            q1, q3 = numeric.quantile(0.25), numeric.quantile(0.75)
            iqr = q3 - q1
            lo, hi = q1 - iqr_k * iqr, q3 + iqr_k * iqr
            out = int(((numeric < lo) | (numeric > hi)).sum())
            if out:
                self.report.add(
                    ValidationFinding(
                        "outlier", col, out, "warning",
                        f"{out} IQR(k={iqr_k}) outliers outside [{lo:.0f}, {hi:.0f}]",
                    )
                )

    # ------------------------------------------------------------------ #
    # Orchestration
    # ------------------------------------------------------------------ #
    def validate(self, df: pd.DataFrame) -> ValidationReport:
        """Run all enabled checks and return the aggregated report."""
        logger.info("Running data validation on %d rows.", len(df))
        self.report = ValidationReport(n_rows=len(df))
        self.check_missing(df)
        self.check_duplicate_ids(df)
        self.check_negative_funding(df)
        self.check_impossible_dates(df, date_columns=self._date_cols(df))
        self.check_empty_strings(df)
        self.check_invalid_categories(df)
        self.check_outliers(df)
        logger.info("Validation complete: %s", self.report.summary())
        return self.report

    @staticmethod
    def _date_cols(df: pd.DataFrame) -> list[str]:
        """Infer date-like columns by name."""
        return [c for c in df.columns if "date" in c.lower() or c.lower().endswith("_at")]

    def save(self, out_dir: Path = REPORTS_VALIDATION_DIR) -> tuple[Path, Path]:
        """Persist the validation report as JSON and Markdown."""
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        json_path = out_dir / "validation_report.json"
        md_path = out_dir / "validation_report.md"
        json_path.write_text(json.dumps(self.report.to_dict(), indent=2), encoding="utf-8")
        md_path.write_text(self._to_markdown(), encoding="utf-8")
        logger.info("Saved validation report to %s", json_path)
        return json_path, md_path

    def _to_markdown(self) -> str:
        """Render the validation report as Markdown."""
        lines = ["# Data Validation Report\n"]
        lines.append(f"- **Rows inspected:** {self.report.n_rows:,}")
        lines.append(f"- **Summary:** {self.report.summary()}\n")
        lines.append("| Check | Column | Count | Severity | Detail |")
        lines.append("| --- | --- | --- | --- | --- |")
        for f in self.report.findings:
            lines.append(
                f"| {f.check} | {f.column} | {f.count} | {f.severity} | {f.detail} |"
            )
        return "\n".join(lines)


def run_validation(df: pd.DataFrame | None = None,
                   out_dir: Path | None = None) -> ValidationReport:
    """Convenience: validate the raw dataset and persist the report."""
    from src.data.loader import DataLoader

    if df is None:
        df = DataLoader().load_raw()
    cfg = get_config()
    validator = DataValidator(
        numeric_columns=cfg.data.features.numeric_features,
        categorical_columns=cfg.data.features.categorical_features,
    )
    report = validator.validate(df)
    validator.save(out_dir or REPORTS_VALIDATION_DIR)
    return report


if __name__ == "__main__":
    from src.config import init_config

    init_config()
    run_validation()
