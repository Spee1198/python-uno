"""Pins and joystick steering shared by the arm scripts."""

from uno import A0, Uno

# Match schematic.svg.
SERVO_PIN = 9
JOYSTICK_X_PIN = A0
JOYSTICK_BUTTON_PIN = 2

START_DEGREES = 90.0
# Short of 0 and 180, where an SG90 can stall against its stop.
MIN_DEGREES = 15.0
MAX_DEGREES = 165.0
MAX_STEP_DEGREES = 6.0
EASING = 0.2  # Share of the remaining speed change made each tick.
DEAD_ZONE = 0.1  # The stick does not rest at exactly the center.
TICK_S = 0.02  # A servo takes a new position every 20 ms.


def next_step(step_degrees: float, stick: float) -> float:
    """Ease the step per tick toward what a stick reading from 0.0 to 1.0 asks for."""
    deflection = stick * 2 - 1
    push = max(abs(deflection) - DEAD_ZONE, 0.0) / (1 - DEAD_ZONE)
    target = push * MAX_STEP_DEGREES * (1 if deflection > 0 else -1)
    return step_degrees + (target - step_degrees) * EASING


class Arm:
    def __init__(self, uno: Uno, start_degrees: float = START_DEGREES):
        self._servo = uno.servo(SERVO_PIN)
        self._stick = uno.analog(JOYSTICK_X_PIN)
        self._step_degrees = 0.0
        self.move_to(start_degrees)

    def move_to(self, degrees: float) -> None:
        self._servo.glide_to(degrees)
        self.degrees = degrees

    def steer(self) -> None:
        """Move one step in the direction the stick is pushed."""
        self._step_degrees = next_step(self._step_degrees, self._stick.read())
        moved = self.degrees + self._step_degrees
        self.move_to(min(max(moved, MIN_DEGREES), MAX_DEGREES))
