import importlib
import logging
import time
from pathlib import Path

import arm
from uno import Uno

logger = logging.getLogger(__name__)
ARM_PATH = Path(arm.__file__)


def reload_arm(uno: Uno, steering: arm.Arm) -> arm.Arm:
    """Load the saved arm.py and carry on from the same angle."""
    try:
        importlib.reload(arm)
        reloaded = arm.Arm(uno, steering.degrees)
    except Exception:  # A half-typed edit must not stop the arm.
        logger.exception("arm.py did not load, keeping the last version")
        return steering
    print("Reloaded arm.py")
    return reloaded


def main() -> None:
    print("Push the stick left or right. Ctrl+C quits.")
    with Uno() as uno:
        steering = arm.Arm(uno)
        loaded_ns = ARM_PATH.stat().st_mtime_ns
        while True:
            saved_ns = ARM_PATH.stat().st_mtime_ns
            if saved_ns != loaded_ns:
                loaded_ns = saved_ns
                steering = reload_arm(uno, steering)
            steering.steer()
            time.sleep(arm.TICK_S)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopped")
