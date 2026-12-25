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

"""Test stubs for the data loader and preprocessing modules.

Skeleton tests documenting the intended behaviour. Expand with concrete
assertions once the modules are implemented.
"""

from __future__ import annotations

import pandas as pd

from src.data.loader import DataLoader
from src.features.preprocessing import Preprocessor


def test_data_loader_peek() -> None:
    loader = DataLoader()
    head = loader.peek(n=2)
    assert isinstance(head, pd.DataFrame)
    assert len(head) <= 2


def test_preprocessor_build() -> None:
    pre = Preprocessor(numeric_features=["x"], categorical_features=[])
    transformer = pre.build_transformer()
    assert transformer is not None
