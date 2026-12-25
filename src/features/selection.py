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

"""Feature selection.

Ranks and filters features using five complementary techniques:

  1. Correlation analysis (with target and among features)
  2. Variance Threshold (drop near-constant features)
  3. Mutual Information (info-theoretic relevance)
  4. Recursive Feature Elimination (RFE with logistic regression)
  5. Tree-based importance (RandomForest, default params — ranking only)

These estimators are used **purely to rank features for the data-prep phase**;
no hyper-parameter tuning and no production model is trained here.

Outputs are written to ``reports/feature_selection/``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import (
    RFE,
    VarianceThreshold,
    mutual_info_classif,
)
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OrdinalEncoder

from src.config import get_config
from src.constants import TARGET_COLUMN
from src.logging_config import get_logger
from src.paths import REPORTS_FEATURE_SELECTION_DIR
from src.visualization import plots

logger = get_logger(__name__)


@dataclass
class SelectionResult:
    """Container for feature-selection outputs."""

    correlations: dict[str, float] = field(default_factory=dict)
    variance_kept: list[str] = field(default_factory=list)
    variance_dropped: list[str] = field(default_factory=list)
    mutual_info: dict[str, float] = field(default_factory=dict)
    rfe_selected: list[str] = field(default_factory=list)
    tree_importance: dict[str, float] = field(default_factory=dict)
    recommended_features: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Serialise the result."""
        return {
            "correlations_with_target": self.correlations,
            "variance_threshold": {"kept": self.variance_kept, "dropped": self.variance_dropped},
            "mutual_info": self.mutual_info,
            "rfe_selected": self.rfe_selected,
            "tree_importance": self.tree_importance,
            "recommended_features": self.recommended_features,
        }


class FeatureSelector:
    """Runs the five feature-selection techniques and aggregates results."""

    def __init__(self, target_column: str = TARGET_COLUMN,
                 categorical_columns: list[str] | None = None,
                 random_seed: int = 42) -> None:
        cfg = get_config()
        self.target_column = target_column
        self.categorical_columns = categorical_columns or cfg.data.features.categorical_features
        self.random_seed = random_seed
        self.result = SelectionResult()

    # ------------------------------------------------------------------ #
    def _encode_categoricals(self, df: pd.DataFrame, feature_cols: list[str]) -> pd.DataFrame:
        """Ordinal-encode categorical features so selectors receive numerics."""
        enc = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
        out = df.copy()
        cat_cols = [c for c in self.categorical_columns if c in feature_cols and c in out.columns]
        if cat_cols:
            out[cat_cols] = enc.fit_transform(out[cat_cols].astype(str))
        return out

    def run(self, df: pd.DataFrame, top_n: int = 15) -> SelectionResult:
        """Execute all selection techniques and return the aggregated result."""
        logger.info("Running feature selection on %d rows.", len(df))
        y = df[self.target_column].astype(int)
        feature_cols = [c for c in df.columns if c != self.target_column]
        X = self._encode_categoricals(df, feature_cols)
        X = X[feature_cols]

        # 1. Correlation with target -------------------------------- #
        X_num = X.select_dtypes(include=[np.number])
        corr_target = X_num.corrwith(y).dropna().to_dict()
        self.result.correlations = {k: round(float(v), 4) for k, v in corr_target.items()}

        # 2. Variance threshold ------------------------------------- #
        vt = VarianceThreshold(threshold=0.01)
        vt.fit(X_num.fillna(0))
        kept_mask = vt.get_support()
        self.result.variance_kept = list(X_num.columns[kept_mask])
        self.result.variance_dropped = list(X_num.columns[~kept_mask])

        # 3. Mutual information ------------------------------------- #
        mi = mutual_info_classif(X_num.fillna(0), y, random_state=self.random_seed)
        self.result.mutual_info = {
            c: round(float(v), 4) for c, v in sorted(
                zip(X_num.columns, mi), key=lambda kv: kv[1], reverse=True)
        }

        # 4. RFE ---------------------------------------------------- #
        rfe = RFE(
            LogisticRegression(max_iter=1000, random_state=self.random_seed),
            n_features_to_select=min(top_n, X_num.shape[1]),
        )
        rfe.fit(X_num.fillna(0), y)
        self.result.rfe_selected = list(X_num.columns[rfe.support_])

        # 5. Tree-based importance ---------------------------------- #
        rf = RandomForestClassifier(
            n_estimators=100, random_state=self.random_seed, n_jobs=-1
        )
        rf.fit(X_num.fillna(0), y)
        importances = rf.feature_importances_
        self.result.tree_importance = {
            c: round(float(v), 4) for c, v in sorted(
                zip(X_num.columns, importances), key=lambda kv: kv[1], reverse=True)
        }

        # Aggregate: features selected by >=2 methods -------------- #
        votes: dict[str, int] = {}
        for feat in self.result.rfe_selected:
            votes[feat] = votes.get(feat, 0) + 1
        for feat in self.result.variance_kept:
            votes[feat] = votes.get(feat, 0) + 1
        for feat in list(self.result.mutual_info)[:top_n]:
            votes[feat] = votes.get(feat, 0) + 1
        for feat in list(self.result.tree_importance)[:top_n]:
            votes[feat] = votes.get(feat, 0) + 1
        self.result.recommended_features = [
            f for f, v in sorted(votes.items(), key=lambda kv: kv[1], reverse=True)
            if v >= 2
        ]
        logger.info(
            "Recommended %d features via majority vote.",
            len(self.result.recommended_features),
        )
        return self.result

    # ------------------------------------------------------------------ #
    def save(self, out_dir: Path = REPORTS_FEATURE_SELECTION_DIR) -> tuple[Path, Path, Path]:
        """Persist the selection report (JSON, MD) and an importance figure."""
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        json_path = out_dir / "feature_selection.json"
        md_path = out_dir / "feature_selection.md"
        json_path.write_text(json.dumps(self.result.to_dict(), indent=2), encoding="utf-8")
        md_path.write_text(self._to_markdown(), encoding="utf-8")
        fig_path = plots.plot_feature_importance(
            self.result.tree_importance, name="tree_feature_importance"
        )
        logger.info("Saved feature-selection report to %s", json_path)
        return json_path, md_path, fig_path

    def _to_markdown(self) -> str:
        """Render the selection report as Markdown."""
        r = self.result
        lines = ["# Feature Selection Report\n"]
        lines.append("## Recommended Features (majority vote, >=2 methods)\n")
        lines.append(", ".join(f"`{f}`" for f in r.recommended_features) or "_none_")
        lines.append("\n## Correlation with Target\n")
        for k, v in sorted(r.correlations.items(), key=lambda kv: abs(kv[1]), reverse=True):
            lines.append(f"- {k}: {v}")
        lines.append("\n## Mutual Information (top)\n")
        for k, v in list(r.mutual_info.items())[:15]:
            lines.append(f"- {k}: {v}")
        lines.append("\n## Tree-based Importance (top)\n")
        for k, v in list(r.tree_importance.items())[:15]:
            lines.append(f"- {k}: {v}")
        lines.append("\n## Variance Threshold\n")
        lines.append(f"- Dropped: {r.variance_dropped or 'none'}")
        lines.append(f"- RFE selected: {r.rfe_selected}")
        return "\n".join(lines)


def run_selection(df: pd.DataFrame | None = None,
                  out_dir: Path | None = None) -> SelectionResult:
    """Convenience: run feature selection and persist the report."""
    from src.data.loader import DataLoader
    from src.features.builder import FeatureBuilder
    from src.features.preprocessing import Preprocessor

    if df is None:
        raw = DataLoader().load_raw()
        pre = Preprocessor()
        cleaned = pre.clean(raw)
        df = FeatureBuilder().build_features(cleaned)
    sel = FeatureSelector()
    sel.run(df)
    sel.save(out_dir or REPORTS_FEATURE_SELECTION_DIR)
    return sel.result


if __name__ == "__main__":
    from src.config import init_config

    init_config()
    run_selection()
