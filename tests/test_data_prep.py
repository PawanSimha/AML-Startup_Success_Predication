# StartupIQ --- AI-powered startup success prediction with explainable intelligence.
# Copyright (C) 2026 PawanSimha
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

"""Tests for the data preparation modules.

Covers profiling, validation, cleaning, feature engineering, feature selection,
and splitting. All tests read the raw dataset and assert on shapes/contracts;
no model is trained.
"""

from __future__ import annotations

import pandas as pd
import pytest

from src.config import get_config, init_config
from src.constants import TARGET_COLUMN
from src.data.loader import DataLoader
from src.data.profile import DataProfiler
from src.data.validation import DataValidator
from src.features.builder import FeatureBuilder
from src.features.preprocessing import Preprocessor
from src.features.selection import FeatureSelector
from src.data.split import DataSplitter


@pytest.fixture(scope="module")
def raw_df() -> pd.DataFrame:
    init_config()
    return DataLoader().load_raw()


@pytest.fixture(scope="module")
def prepared_df(raw_df: pd.DataFrame) -> pd.DataFrame:
    cleaned = Preprocessor().clean(raw_df)
    return FeatureBuilder(target_column=get_config().target_column).build_features(cleaned)


def test_profiler_runs(raw_df: pd.DataFrame) -> None:
    profiler = DataProfiler()
    profile = profiler.profile_dataframe(raw_df)
    assert profile.n_rows == len(raw_df)
    assert "status" in profile.target_candidates
    assert profile.numeric_columns  # funding_rounds at least


def test_validator_runs(raw_df: pd.DataFrame) -> None:
    cfg = get_config()
    validator = DataValidator(
        numeric_columns=cfg.data.features.numeric_features,
        categorical_columns=cfg.data.features.categorical_features,
    )
    report = validator.validate(raw_df)
    assert report.n_rows == len(raw_df)
    assert report.summary()["total"] > 0


def test_preprocessor_drops_operating_and_adds_target(raw_df: pd.DataFrame) -> None:
    cleaned = Preprocessor().clean(raw_df)
    assert TARGET_COLUMN in cleaned.columns
    # 'operating' rows are dropped, so the derived target must be binary 0/1.
    assert set(cleaned[TARGET_COLUMN].unique()).issubset({0, 1})
    assert "permalink" not in cleaned.columns  # ignored column dropped


def test_feature_builder_adds_features(raw_df: pd.DataFrame) -> None:
    cleaned = Preprocessor().clean(raw_df)
    featured = FeatureBuilder().build_features(cleaned)
    cfg = get_config()
    for feat in cfg.data.features.engineered_features:
        assert feat in featured.columns


def test_split_produces_expected_sizes(prepared_df: pd.DataFrame) -> None:
    splitter = DataSplitter(scheme="80-20", target_column=get_config().target_column)
    splits = splitter.split(prepared_df)
    total = len(splits["train"]) + len(splits["test"])
    assert total == len(prepared_df)
    assert abs(len(splits["test"]) / len(prepared_df) - 0.2) < 0.02


def test_feature_selection_runs(prepared_df: pd.DataFrame) -> None:
    selector = FeatureSelector(target_column=get_config().target_column)
    result = selector.run(prepared_df)
    assert result.tree_importance
    assert result.recommended_features
