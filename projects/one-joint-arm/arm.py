"""Pins and joystick steering shared by the arm scripts."""

from uno import A0, SERVO_MAX_DEGREES, Uno

# Match schematic.svg.
SERVO_PIN = 9
JOYSTICK_X_PIN = A0
JOYSTICK_BUTTON_PIN = 2

START_DEGREES = 90.0
MAX_STEP_DEGREES = 3.0
DEAD_ZONE = 0.1  # The stick does not rest at exactly the center.
TICK_S = 0.02  # A servo takes a new position every 20 ms.


def next_degrees(degrees: float, stick: float) -> float:
    """Return the next arm angle for a stick reading from 0.0 to 1.0."""
    deflection = stick * 2 - 1
    if abs(deflection) < DEAD_ZONE:
        return degrees
    moved = degrees + deflection * MAX_STEP_DEGREES
    return min(max(moved, 0.0), float(SERVO_MAX_DEGREES))


class Arm:
    def __init__(self, uno: Uno):
        self._servo = uno.servo(SERVO_PIN)
        self._stick = uno.analog(JOYSTICK_X_PIN)
        self.move_to(START_DEGREES)

    def move_to(self, degrees: float) -> None:
        self._servo.move_to(degrees)
        self.degrees = degrees

    def steer(self) -> None:
        """Move one step in the direction the stick is pushed."""
        self.move_to(next_degrees(self.degrees, self._stick.read()))
