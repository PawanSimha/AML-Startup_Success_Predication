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

"""Data preparation task runner.

Thin CLI wrapper around :class:`src.pipelines.data_prep_pipeline.DataPreparationPipeline`.
Mirrors the style of ``scripts/run.py`` (training / api tasks).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Ensure the project root is importable when run as a script.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import init_config  # noqa: E402
from src.logging_config import get_logger  # noqa: E402

logger = get_logger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the data preparation pipeline.")
    parser.add_argument(
        "--scheme", choices=["80-20", "70-15-15"], default=None,
        help="Override the train/val/test split scheme.",
    )
    args = parser.parse_args()

    init_config()
    if args.scheme:
        # Override the configured scheme for this run.
        from src.config import get_config

        get_config().data.features.split_scheme = args.scheme  # type: ignore[attr-defined]

    from src.pipelines.data_prep_pipeline import run_data_preparation

    summary = run_data_preparation()
    clean_shape = summary.get("clean_shape")
    featured_shape = summary.get("featured_shape")
    logger.info(
        "Prepared data: cleaned=%s featured=%s splits=%s",
        clean_shape, featured_shape, list(summary.get("split_paths", {}).keys()),
    )


if __name__ == "__main__":
    main()
