# python-uno

Control an Arduino Uno from Python over USB, with projects built on top.

Python on the laptop owns the logic. The Uno runs one shared firmware sketch
that executes pin commands and replies. That split keeps project code in
Python, where it is easy to read, test, and change, and keeps the firmware
small and stable.

## How it works

```text
Python project code
  -> uno.py: typed classes (Led, Button, Servo, Buzzer, ...)
  -> USB serial, one text command per line at 115200 baud
  -> firmware.ino: parses the command, drives the pin, replies ok or err
  -> hardware
```

Example: `servo.move_to(90)` on pin 9 sends `S 9 90` and waits for `ok 0`.
An `err` reply or silence raises `UnoError` in Python instead of failing
quietly.

| Command | Meaning |
|---|---|
| `M pin mode` | Set pin mode (0 input, 1 output, 2 input pullup) |
| `W pin value` | Digital write |
| `R pin` | Digital read |
| `P pin level` | PWM write, 0 to 255 |
| `A pin` | Analog read, 0 to 1023 |
| `S pin degrees` | Servo move, 0 to 180 |
| `G pin pulse_us` | Servo glide to a pulse width |
| `T pin hz ms` | Buzzer tone |
| `U trig echo` | Ultrasonic echo time in microseconds |
| `X` | Release every pin |

## Projects

- [One-joint arm](projects/one-joint-arm/README.md): a joystick steers a
  servo arm, with record and replay of moves. Setup, wiring, and run
  commands live in that README.
- `uno-python/blink.py`: smallest example, blinks the built-in LED.

## Layout

- `uno-python/uno.py`: the Python library
- `uno-python/firmware/firmware.ino`: the shared Uno firmware
- `uno-python/tests/`: pytest suite with a fake serial port, no hardware
- `projects/`: one folder per build, each with its own README

## CI

CI is Docker, not GitHub Actions. Every test suite in this repo runs in
its own container, so a green run means the same thing on a laptop, on
GitHub, or on any other host.

How it works:

- Any folder with a `Dockerfile.test` is a test suite. The image installs
  its own dependencies and its default command runs its tests.
- `scripts/ci.sh` finds every `Dockerfile.test` in the repo, builds each
  image, and runs it. One failing suite fails CI.
- A new project joins CI by adding its own `Dockerfile.test` and tests.
  No CI file changes, and no project can quietly skip the gate.
- `.github/workflows/tests.yml` is a thin trigger only: check out the
  repo, run `bash scripts/ci.sh`. The CI definition lives in the script
  and the Dockerfiles. Delete the workflow and CI still runs anywhere
  Docker runs, it just stops running automatically on GitHub.
- Cleanup is automatic: containers run with `--rm` and every image CI
  builds is deleted when the script exits, pass or fail. Nothing is
  left behind to eat disk or usage.
- Usage stays small: push runs only on main (a PR branch runs through
  its pull request, never twice), docs-only changes skip CI, a new
  push cancels the stale in-progress run, and the job times out at
  10 minutes.

Run the whole gate locally:

```sh
bash scripts/ci.sh
```

Suites today:

- `uno-python`: pytest with a fake serial port that records commands and
  returns queued replies, so protocol, range checks, and error handling
  are verified without a board attached.

Hardware checks stay manual by design: CI has no Uno attached. Each
project README lists the wiring and run steps for its real-board check.

## Releases

Semantic versioning, milestone releases. A merged pull request is not
a release. A version is cut when something changes for a user of the
code: a new project working on real hardware, a library API change, or
a fix worth naming.

- Patch, `0.1.1`: a fix with no API change.
- Minor, `0.2.0`: new capability or a new working project, API stays
  compatible. While the version is `0.x`, a breaking API change also
  bumps the minor number.
- Major, `1.0.0`: the library API is stable enough to promise
  compatibility.

How a release happens:

1. The milestone pull request bumps the version in `pyproject.toml`
   and moves the `Unreleased` notes in `CHANGELOG.md` under the new
   version.
2. CI passes, the pull request merges to main.
3. A GitHub Release is created from main with tag `vX.Y.Z` and the
   changelog section as its notes.

`v0.1.0` is the first release, cut once Docker CI is merged and green.
Release automation (a tool that drafts the version bump and notes from
commit messages) waits until releases are frequent or other people
depend on the library. Until then the manual step is smaller than the
tooling.

## Known limits

- Servo position is open loop from Python. The servo holds its angle with
  its own internal feedback, but nothing reports the real angle back, so a
  blocked arm goes unnoticed. Proving position needs an outside sensor.
- The board stays tethered to the laptop over USB while a project runs.
- Pins 0 and 1 carry the USB link and are not available for projects.
- PWM on pins 9 and 10 stops working while a servo is in use, because the
  Servo library takes over that timer. The firmware returns an error for
  that case instead of letting it fail silently.
