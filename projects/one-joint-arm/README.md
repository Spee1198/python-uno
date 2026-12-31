# One-joint arm

A joystick steers a servo arm. The stick's position sets the angle. Hold it still for 3 seconds to leave the arm there. Press the stick to record moves, then press again to replay them.

## How it works

Python on the laptop reads the joystick and sends angles to the Uno over USB.
The Uno runs the shared firmware in `uno-python/firmware` and moves the servo.
The board stays plugged into the laptop while it runs.

## Wiring

Unplug USB and the power module before wiring.

![Wiring diagram](schematic.svg)

## Run

From this folder:

| Command | What it does |
|---|---|
| `uv run step1_servo.py` | Moves to 0, 90, then 180 degrees |
| `uv run step2_joystick.py` | Follows the joystick, and reloads `arm.py` when you save it |
| `uv run step3_record_replay.py` | Records and replays moves |

Press Ctrl+C to stop.
