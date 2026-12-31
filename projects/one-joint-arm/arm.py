"""Pins and joystick steering shared by the arm scripts."""

import time

from uno import A0, SERVO_MAX_DEGREES, Uno

# Match schematic.svg.
SERVO_PIN = 9
JOYSTICK_X_PIN = A0
JOYSTICK_BUTTON_PIN = 2

START_DEGREES = 90
DEAD_ZONE = 0.1  # The stick does not rest at exactly the center.
MIN_CHANGE_DEGREES = 3  # Smaller changes are stick noise and make the servo buzz.
HOLD_S = 3.0  # Keep the stick still this long to leave the arm there.
HOLD_WOBBLE_DEGREES = 10  # A held stick drifts by about this much.
TICK_S = 0.02


def stick_degrees(stick: float) -> int:
    """Return the angle for a stick reading from 0.0 to 1.0."""
    if abs(stick * 2 - 1) < DEAD_ZONE:
        return START_DEGREES
    return round(stick * SERVO_MAX_DEGREES)


class Arm:
    def __init__(self, uno: Uno, start_degrees: int = START_DEGREES):
        self._servo = uno.servo(SERVO_PIN)
        self._stick = uno.analog(JOYSTICK_X_PIN)
        self.degrees = None
        self._is_held = False  # The arm stays put while the stick is centered.
        self._needs_center = False  # Ignore the stick on its way back.
        self._still_degrees = START_DEGREES
        self._still_since_s = 0.0
        self.move_to(start_degrees)

    def move_to(self, degrees: int) -> None:
        """Send the angle once. The servo travels there on its own."""
        if degrees != self.degrees:
            self._servo.move_to(degrees)
            self.degrees = degrees

    def steer(self) -> None:
        """Follow the stick, and stay put once it has been held still."""
        target = stick_degrees(self._stick.read())
        if target == START_DEGREES:
            self._needs_center = False
            self._still_degrees = START_DEGREES
            if not self._is_held:
                self.move_to(START_DEGREES)
        elif not self._needs_center:
            self._follow(target)

    def _follow(self, target: int) -> None:
        now_s = time.monotonic()
        if abs(target - self._still_degrees) > HOLD_WOBBLE_DEGREES:
            self._still_degrees, self._still_since_s = target, now_s
        self._is_held = now_s - self._still_since_s >= HOLD_S
        self._needs_center = self._is_held
        is_end = target in (0, SERVO_MAX_DEGREES)
        if is_end or abs(target - self.degrees) >= MIN_CHANGE_DEGREES:
            self.move_to(target)
