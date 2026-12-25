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

"""Training task runner.

Thin CLI wrapper around :func:`src.pipelines.training_pipeline.run_training_pipeline`.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure the project root is importable when run as a script.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import init_config  # noqa: E402
from src.logging_config import get_logger  # noqa: E402

logger = get_logger(__name__)


def main() -> None:
    init_config()
    from src.pipelines.training_pipeline import run_training_pipeline

    summary = run_training_pipeline()
    logger.info("Training complete. Best model: %s (ROC AUC=%.4f)",
                summary["best_model"], summary["best_metrics"].get("roc_auc", 0.0))


if __name__ == "__main__":
    main()
