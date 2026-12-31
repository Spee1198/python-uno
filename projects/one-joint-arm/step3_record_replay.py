import time
from dataclasses import dataclass

from arm import JOYSTICK_BUTTON_PIN, TICK_S, Arm
from uno import Button, Uno

CLICK_TIMEOUT_S = 300.0
SETTLE_S = 0.5


@dataclass(frozen=True)
class Frame:
    time_s: float
    degrees: float


def steer_until_click(arm: Arm, button: Button) -> list[Frame]:
    """Steer until the stick is pressed and return every position on the way."""
    frames = []
    was_pressed = True  # Ignore a press still held from the last click.
    started_s = time.monotonic()
    while (elapsed_s := time.monotonic() - started_s) < CLICK_TIMEOUT_S:
        arm.steer()
        frames.append(Frame(elapsed_s, arm.degrees))
        is_pressed = button.is_pressed()
        if is_pressed and not was_pressed:
            return frames
        was_pressed = is_pressed
        time.sleep(TICK_S)
    raise TimeoutError(f"The stick was not pressed for {CLICK_TIMEOUT_S:.0f} s")


def replay(arm: Arm, frames: list[Frame]) -> None:
    arm.move_to(frames[0].degrees)
    time.sleep(SETTLE_S)
    started_s = time.monotonic()
    for frame in frames:
        time.sleep(max(0.0, started_s + frame.time_s - time.monotonic()))
        arm.move_to(frame.degrees)


def main() -> None:
    with Uno() as uno:
        arm = Arm(uno)
        button = uno.button(JOYSTICK_BUTTON_PIN)
        while True:
            print("Steer to a start position, then press the stick to record.")
            steer_until_click(arm, button)
            print("Recording. Press the stick to stop and replay.")
            frames = steer_until_click(arm, button)
            print("Replaying")
            replay(arm, frames)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopped")
