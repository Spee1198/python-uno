import time

from arm import TICK_S, Arm
from uno import Uno

print("Push the stick left or right. Ctrl+C quits.")
try:
    with Uno() as uno:
        arm = Arm(uno)
        while True:
            arm.steer()
            time.sleep(TICK_S)
except KeyboardInterrupt:
    print("Stopped")
