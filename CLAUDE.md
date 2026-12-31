# Arduino projects

Projects for an Arduino Uno R3 and the Elegoo Most Complete Starter Kit. The owner writes Python, not C. Put project logic in Python and keep C++ in the firmware small.

## Layout

- `uno-python/uno.py`: Python library that controls the Uno over USB.
- `uno-python/firmware/firmware.ino`: sketch that runs the library's commands on the Uno. It must be on the board for `uno.py` to work.
- `uno-python/blink.py`: smallest example.
- `projects/<name>/`: one folder per project, with its scripts, `schematic.svg`, and a `pyproject.toml` that depends on `uno-python` by path.
- `Blink/Blink.ino`: standalone test sketch. Uploading it replaces the firmware.
- `backups/`: program read off the board before the first upload. Do not overwrite it.

## Commands

Run from `uno-python/`. Find the port with `arduino-cli board list`. It was COM3 at setup.

- Run a script: `uv run blink.py`
- Run a project: `uv run step1_servo.py` from `projects/one-joint-arm/`
- Compile: `arduino-cli compile --warnings all --fqbn arduino:avr:uno firmware`
- Upload: `arduino-cli upload --verify -p COM3 --fqbn arduino:avr:uno firmware`
- Format and lint: `uvx ruff format .` then `uvx ruff check .`

A new machine needs `arduino-cli core install arduino:avr` and `arduino-cli lib install Servo ServoEasing@4.0.0`.

## Protocol

Python sends one text line, such as `W 13 1`. The Uno answers `ok <number>` or `err <message>`. The command letters are in `runPinCommand` in the firmware, plus `X`, which releases every pin. A new command needs a case there and a method in `uno.py`. `BAUD_RATE` and `READY_MESSAGE` must match in both files.

## Hardware limits

- Python runs on the laptop. The Uno has 2 KB of RAM and cannot run Python.
- A command takes about 4 ms round trip. Put anything that needs tighter timing in the firmware.
- One program can hold the serial port at a time. Close the serial monitor before running a script or uploading.
- Opening the port restarts the Uno. Closing `Uno` releases every pin.
- Pins 0 and 1 carry the USB link. Use 2 to 13 and A0 to A5.
- PWM works on 3, 5, 6, 9, 10 and 11. Using a servo disables it on 9 and 10.
- Use a 220 ohm resistor in series with each external LED.
- Power motors and servos from the breadboard power module with its ground tied to the Uno's ground.
- Unplug USB before changing wiring.

## Rules

- Projects share the library and firmware in `uno-python/`. Never copy either into a project.
- Pin constants in a project match its `schematic.svg`.
- Test hardware changes on the board. A clean compile is not proof.
- Say which parts were not wired up during a test.
- Do not commit `.venv/` or `__pycache__/`.