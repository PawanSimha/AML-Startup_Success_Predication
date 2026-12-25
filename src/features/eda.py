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

"""ML data diagnostics (EDA).

Produces a comprehensive set of professional visualisations and a Markdown
diagnostics report covering schema, quality, distributions, correlations and
target balance. All figures are written to ``reports/figures/`` and numerical
summaries to ``reports/data_profile/``. The diagnostic pass reads the raw
dataset (with light parsing for plotting only) and never mutates it.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import get_config
from src.data.loader import DataLoader
from src.logging_config import get_logger
from src.paths import REPORTS_DATA_PROFILE_DIR, REPORTS_FIGURES_DIR
from src.visualization import plots

logger = get_logger(__name__)


class EDAExplorer:
    """Runs EDA and persists figures, summaries, and a Markdown report."""

    def __init__(self, figures_dir: Path = REPORTS_FIGURES_DIR,
                 profile_dir: Path = REPORTS_DATA_PROFILE_DIR) -> None:
        self.figures_dir = Path(figures_dir)
        self.profile_dir = Path(profile_dir)
        self.generated_figures: list[str] = []

    # ------------------------------------------------------------------ #
    def _parse_funding(self, df: pd.DataFrame) -> pd.Series:
        """Parse the text funding column into a numeric series (plotting only)."""
        return pd.to_numeric(df["funding_total_usd"].replace("-", np.nan), errors="coerce")

    def run(self, df: pd.DataFrame | None = None) -> list[str]:
        """Execute the full EDA and return the list of generated figure paths."""
        if df is None:
            df = DataLoader().load_raw()
        cfg = get_config()
        df = df.copy()
        df["funding_total_usd_num"] = self._parse_funding(df)

        logger.info("Running EDA on %d rows.", len(df))

        # Missing values ------------------------------------------------- #
        self.generated_figures.append(str(plots.plot_missing_values(df)))

        # Correlation matrix (numeric subset) ---------------------------- #
        num_subset = df[["funding_total_usd_num", "funding_rounds"]].copy()
        corr_path = plots.plot_correlation_matrix(num_subset)
        if corr_path:
            self.generated_figures.append(str(corr_path))

        # Target distribution -------------------------------------------- #
        self.generated_figures.append(
            str(plots.plot_target_distribution(df[cfg.data.target.source_column]))
        )

        # Funding distributions ------------------------------------------ #
        self.generated_figures.append(
            str(plots.plot_distribution(df["funding_total_usd_num"], "funding_distribution"))
        )
        self.generated_figures.append(
            str(plots.plot_distribution(
                df["funding_total_usd_num"], "funding_distribution_log",
                log_scale=True,
            ))
        )
        self.generated_figures.append(
            str(plots.plot_distribution(df["funding_rounds"], "funding_rounds_distribution"))
        )

        # Industry distributions (from pipe-separated category_list) ------ #
        industries = df["category_list"].dropna().str.split("|").explode().str.strip()
        self.generated_figures.append(
            str(plots.plot_categorical_counts(industries, "industry_distribution", top_n=20))
        )

        # Country distributions ------------------------------------------ #
        self.generated_figures.append(
            str(plots.plot_categorical_counts(
                df["country_code"].dropna(), "country_distribution", top_n=20))
        )

        # Categorical distributions -------------------------------------- #
        self.generated_figures.append(
            str(plots.plot_categorical_counts(
                df["state_code"].dropna(), "state_distribution", top_n=20))
        )

        # Feature relationships ------------------------------------------ #
        self.generated_figures.append(
            str(plots.plot_scatter(
                df, x="funding_rounds", y="funding_total_usd_num",
                hue=cfg.data.target.source_column,
                name="scatter_funding_vs_rounds",
            ))
        )

        # Outlier detection ---------------------------------------------- #
        self.generated_figures.append(
            str(plots.plot_box(df, "funding_total_usd_num", name="box_funding"))
        )
        self.generated_figures.append(
            str(plots.plot_box(df, "funding_rounds", name="box_funding_rounds"))
        )

        # Numerical summary + skewness ----------------------------------- #
        self._save_numerical_summary(df)

        # Class imbalance analysis --------------------------------------- #
        self._save_class_balance(df, cfg.data.target.source_column)

        # EDA report ----------------------------------------------------- #
        self._save_markdown(df, cfg.data.target.source_column)

        logger.info("EDA complete: %d figures generated.", len(self.generated_figures))
        return self.generated_figures

    # ------------------------------------------------------------------ #
    def _save_numerical_summary(self, df: pd.DataFrame) -> Path:
        """Write descriptive statistics and skewness to CSV + JSON."""
        num = df.select_dtypes(include=[np.number]).drop(
            columns=[c for c in df.select_dtypes(include=[np.number]).columns
                     if c == "funding_total_usd_num"],
            errors="ignore",
        )
        desc = num.describe(percentiles=[0.01, 0.25, 0.5, 0.75, 0.99]).T
        desc["skew"] = num.skew()
        desc["missing_pct"] = (num.isna().mean() * 100).round(2)
        out = self.profile_dir / "eda_numerical_summary.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        desc.to_csv(out)
        logger.info("Saved numerical summary to %s", out)
        return out

    def _save_class_balance(self, df: pd.DataFrame, target: str) -> Path:
        """Persist class-balance counts/percentages as JSON."""
        vc = df[target].value_counts(dropna=False)
        balance = {
            str(k): {"count": int(v), "pct": round(float(v / len(df) * 100), 3)}
            for k, v in vc.items()
        }
        out = self.profile_dir / "class_balance.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(balance, indent=2), encoding="utf-8")
        return out

    def _save_markdown(self, df: pd.DataFrame, target: str) -> Path:
        """Write the EDA Markdown report referencing generated figures."""
        vc = df[target].value_counts(dropna=False)
        lines = ["# Exploratory Data Analysis Report\n"]
        lines.append(f"- **Rows:** {len(df):,}")
        lines.append(f"- **Columns:** {df.shape[1]}")
        lines.append("\n## Target Distribution (`" + target + "`)\n")
        for k, v in vc.items():
            lines.append(f"- {k}: {v:,} ({v / len(df) * 100:.1f}%)")
        lines.append("\n## Generated Figures\n")
        for fig in self.generated_figures:
            name = Path(fig).stem
            lines.append(f"![{name}](figures/{Path(fig).name})")
        lines.append("\n## Notes\n")
        lines.append("- Funding is highly right-skewed; log-scale visualisation used.")
        lines.append("- `funding_total_usd` stored as text with '-' for missing.")
        lines.append("- Dates contain impossible future years; handled in cleaning.")
        out = self.profile_dir.parent / "EDA.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(lines), encoding="utf-8")
        logger.info("Saved EDA report to %s", out)
        return out


def run_eda(df: pd.DataFrame | None = None) -> list[str]:
    """Convenience: run EDA on the raw dataset and persist outputs."""
    return EDAExplorer().run(df)


if __name__ == "__main__":
    from src.config import init_config

    init_config()
    run_eda()
