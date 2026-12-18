#!/usr/bin/env python3
"""Local MuJoCo replay entry point."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "supermimic_deploy_k1"))
from play_mujoco import main

if __name__ == "__main__":
    main()
