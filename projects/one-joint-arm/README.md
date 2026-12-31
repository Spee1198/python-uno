# One-joint arm

A joystick steers a servo arm. The stick's position sets the angle. Hold it still for 3 seconds to leave the arm there. Press the stick to record moves, then press again to replay them.

## How it works

Python on the laptop reads the joystick and sends angles to the Uno over USB.
The Uno runs the shared firmware in `uno-python/firmware` and moves the servo.
The board stays plugged into the laptop while it runs.

## Wiring

Unplug USB and the power module before wiring.

![Wiring diagram](schematic.svg)

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Arduino CLI](https://docs.arduino.cc/arduino-cli/installation/).
Plug in the Uno, then run these once from the repository root:

```sh
arduino-cli core update-index
arduino-cli core install arduino:avr
arduino-cli lib install Servo ServoEasing@4.0.0
arduino-cli board list
cd uno-python
arduino-cli compile --fqbn arduino:avr:uno firmware
arduino-cli upload --verify -p PORT --fqbn arduino:avr:uno firmware
```

Replace `PORT` with the Uno's port from `board list`, such as `COM3` on Windows, `/dev/ttyACM0` on Linux, or `/dev/cu.usbmodem1101` on macOS.

## Run

Turn on the breadboard power module. From the repository root:

```sh
cd projects/one-joint-arm
uv run step2_joystick.py
```

| Command | What it does |
|---|---|
| `uv run step1_servo.py` | Moves to 0, 90, then 180 degrees |
| `uv run step2_joystick.py` | Follows the joystick, and reloads `arm.py` when you save it |
| `uv run step3_record_replay.py` | Records and replays moves |

Press Ctrl+C to stop.

If a script cannot open the board, close the serial monitor and any other script using it.
Upload the firmware again if another sketch was uploaded to the board.
