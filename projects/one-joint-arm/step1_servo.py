import time

from arm import SERVO_PIN
from uno import Uno

POSITIONS_DEGREES = (0, 90, 180)
HOLD_S = 1.0

with Uno() as uno:
    servo = uno.servo(SERVO_PIN)
    for degrees in POSITIONS_DEGREES:
        print(f"{degrees} degrees")
        servo.move_to(degrees)
        time.sleep(HOLD_S)
