"""Stable boundary for Sonic-like PICO/XRoboToolkit motion input.

The vendor receiver remains an external process. Convert its messages into
K1-order joint targets before handing them to the policy runner.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class MotionFrame:
    timestamp: float
    joint_position: np.ndarray  # shape [22], K1 IsaacLab order
    joint_velocity: np.ndarray  # shape [22]
    root_quat_wxyz: np.ndarray  # shape [4]
    root_linear_velocity: np.ndarray | None = None
    root_angular_velocity: np.ndarray | None = None


class MotionSource:
    """Adapter contract used by deploy_k1.py.

    A Sonic/XRoboToolkit bridge should implement ``next`` and return None when
    no fresh frame is available. Do not block the 50 Hz policy loop.
    """

    def next(self) -> MotionFrame | None:
        raise NotImplementedError
