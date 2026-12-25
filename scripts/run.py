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

"""Convenience launcher scripts for training and serving."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

# Ensure the project root is importable when run as a script.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def run_training(model: str | None) -> int:
    """Run ``train.py`` using the project virtual environment interpreter."""
    cmd = [sys.executable, str(PROJECT_ROOT / "train.py")]
    if model:
        cmd += ["--model", model]
    return subprocess.call(cmd)


def run_api(host: str, port: int, reload: bool) -> int:
    """Launch the FastAPI service via uvicorn."""
    import os

    os.chdir(PROJECT_ROOT)
    cmd = [
        sys.executable, "-m", "uvicorn",
        "src.api.app:app",
        "--host", host,
        "--port", str(port),
    ]
    if reload:
        cmd.append("--reload")
    return subprocess.call(cmd)


def main() -> None:
    parser = argparse.ArgumentParser(description="Project task runner.")
    sub = parser.add_subparsers(dest="command", required=True)
    tr = sub.add_parser("train", help="Run training pipeline")
    tr.add_argument("--model", default=None)
    ap = sub.add_parser("api", help="Serve the FastAPI app")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-reload", dest="reload", action="store_false")
    args = parser.parse_args()

    if args.command == "train":
        raise SystemExit(run_training(args.model))
    if args.command == "api":
        raise SystemExit(run_api(args.host, args.port, args.reload))


if __name__ == "__main__":
    main()
