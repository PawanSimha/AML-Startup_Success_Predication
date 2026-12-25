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

"""Unit tests for configuration and utilities (templates).

These tests exercise the non-ML scaffolding so they pass immediately and give a
pattern to follow when model code is implemented. Add model/pipeline tests as
those modules are completed.
"""

from __future__ import annotations

from src.config import AppConfig, init_config
from src.paths import PROJECT_ROOT
from src.utils.decorators import flatten_dict


def test_config_defaults_load() -> None:
    cfg = init_config()
    assert isinstance(cfg, AppConfig)
    assert cfg.data.test_size == 0.2
    assert cfg.model.primary_model


def test_paths_exist() -> None:
    assert PROJECT_ROOT.exists()
    assert (PROJECT_ROOT / "datasets" / "raw").exists()


def test_flatten_dict() -> None:
    nested = {"a": 1, "b": {"c": 2, "d": {"e": 3}}}
    flat = flatten_dict(nested)
    assert flat == {"a": 1, "b.c": 2, "b.d.e": 3}


def test_dataset_file_present() -> None:
    candidates = list((PROJECT_ROOT / "datasets" / "raw").glob("*.csv"))
    assert candidates, "Expected at least one raw dataset CSV."
