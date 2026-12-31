"""Control an Arduino Uno from Python over USB."""

import time
from typing import Self

import serial
from serial.tools import list_ports

ARDUINO_USB_VENDOR_ID = 0x2341
BAUD_RATE = 115200  # Matches BAUD_RATE in firmware/firmware.ino.
READY_MESSAGE = "ready uno-python 2"  # Matches READY_MESSAGE in firmware/firmware.ino.
STARTUP_TIMEOUT_S = 5.0
REPLY_TIMEOUT_S = 1.0

INPUT, OUTPUT, INPUT_PULLUP = 0, 1, 2
A0, A1, A2, A3, A4, A5 = range(14, 20)
BUILTIN_LED_PIN = 13

PWM_MAX = 255
ANALOG_MAX = 1023
SERVO_MAX_DEGREES = 180
# The Servo library's pulse widths for 0 and 180 degrees.
SERVO_MIN_PULSE_US = 544
SERVO_MAX_PULSE_US = 2400
MIN_TONE_HZ = 31
MAX_TONE_HZ = 65535
CM_PER_US = 0.0343  # Speed of sound at 20 C.


class UnoError(Exception):
    """The Uno is missing, silent, or rejected a command."""


def find_port() -> str:
    for port in list_ports.comports():
        if port.vid == ARDUINO_USB_VENDOR_ID:
            return port.device
    raise UnoError("No Arduino found on USB")


def _check_range(name: str, value: float, low: float, high: float) -> None:
    if not low <= value <= high:
        raise ValueError(f"{name} must be from {low} to {high}, got {value}")


class Uno:
    """An open connection. Use it in a `with` block so pins are released at the end."""

    def __init__(self, port: str | None = None):
        self._serial = serial.Serial(
            port or find_port(),
            BAUD_RATE,
            timeout=REPLY_TIMEOUT_S,
            write_timeout=REPLY_TIMEOUT_S,
        )
        try:
            self._wait_until_ready()
        except BaseException:
            self._serial.close()
            raise

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_exc_info) -> None:
        self.close()

    def close(self) -> None:
        """Turn every pin off and close the port."""
        if not self._serial.is_open:
            return
        try:
            self.send("X")
        finally:
            self._serial.close()

    def _read_line(self) -> str:
        return self._serial.readline().decode("ascii", errors="replace").strip()

    def _wait_until_ready(self) -> None:
        # Opening the port restarts the Uno.
        deadline = time.monotonic() + STARTUP_TIMEOUT_S
        while time.monotonic() < deadline:
            if self._read_line() == READY_MESSAGE:
                return
        raise UnoError("The Uno did not answer. Upload firmware/firmware.ino to it")

    def send(self, command: str, *args: int) -> int:
        """Send one command and return the Uno's answer."""
        self._serial.reset_input_buffer()
        self._serial.write(
            (" ".join([command, *map(str, args)]) + "\n").encode("ascii")
        )
        status, _, body = self._read_line().partition(" ")
        if status == "ok":
            return int(body)
        raise UnoError(body or "The Uno did not reply")

    def led(self, pin: int = BUILTIN_LED_PIN) -> "Led":
        return Led(self, pin)

    def button(self, pin: int) -> "Button":
        return Button(self, pin)

    def analog(self, pin: int) -> "AnalogInput":
        return AnalogInput(self, pin)

    def servo(self, pin: int) -> "Servo":
        return Servo(self, pin)

    def buzzer(self, pin: int) -> "Buzzer":
        return Buzzer(self, pin)

    def distance_sensor(self, trigger_pin: int, echo_pin: int) -> "DistanceSensor":
        return DistanceSensor(self, trigger_pin, echo_pin)


class Led:
    def __init__(self, uno: Uno, pin: int):
        self._uno, self._pin = uno, pin
        uno.send("M", pin, OUTPUT)

    def on(self) -> None:
        self._uno.send("W", self._pin, 1)

    def off(self) -> None:
        self._uno.send("W", self._pin, 0)

    def set_brightness(self, fraction: float) -> None:
        """Dim from 0.0 to 1.0. Needs pin 3, 5, 6, 9, 10 or 11."""
        _check_range("brightness", fraction, 0.0, 1.0)
        self._uno.send("P", self._pin, round(fraction * PWM_MAX))


class Button:
    """A button wired between the pin and GND."""

    def __init__(self, uno: Uno, pin: int):
        self._uno, self._pin = uno, pin
        uno.send("M", pin, INPUT_PULLUP)

    def is_pressed(self) -> bool:
        return self._uno.send("R", self._pin) == 0


class AnalogInput:
    """A joystick axis, knob or light sensor on A0 to A5."""

    def __init__(self, uno: Uno, pin: int):
        self._uno, self._pin = uno, pin

    def read(self) -> float:
        """Return the voltage as a fraction of 5 V, from 0.0 to 1.0."""
        return self._uno.send("A", self._pin) / ANALOG_MAX


class Servo:
    def __init__(self, uno: Uno, pin: int):
        self._uno, self._pin = uno, pin

    def move_to(self, degrees: float) -> None:
        _check_range("degrees", degrees, 0, SERVO_MAX_DEGREES)
        self._uno.send("S", self._pin, round(degrees))

    def glide_to(self, degrees: float) -> None:
        """Ease toward an angle. The Uno does the in-between steps."""
        _check_range("degrees", degrees, 0, SERVO_MAX_DEGREES)
        span_us = SERVO_MAX_PULSE_US - SERVO_MIN_PULSE_US
        pulse_us = SERVO_MIN_PULSE_US + degrees / SERVO_MAX_DEGREES * span_us
        self._uno.send("G", self._pin, round(pulse_us))


class Buzzer:
    """The passive buzzer."""

    def __init__(self, uno: Uno, pin: int):
        self._uno, self._pin = uno, pin

    def play(self, frequency_hz: float, duration_s: float) -> None:
        """Play one note and wait for it to finish."""
        _check_range("frequency_hz", frequency_hz, MIN_TONE_HZ, MAX_TONE_HZ)
        duration_ms = round(duration_s * 1000)
        if duration_ms < 1:
            raise ValueError("duration_s must be at least 0.001")
        self._uno.send("T", self._pin, round(frequency_hz), duration_ms)
        time.sleep(duration_s)


class DistanceSensor:
    """The HC-SR04 ultrasonic sensor."""

    def __init__(self, uno: Uno, trigger_pin: int, echo_pin: int):
        self._uno, self._trigger_pin, self._echo_pin = uno, trigger_pin, echo_pin

    def read_cm(self) -> float | None:
        """Return the distance, or None when nothing echoes back."""
        echo_us = self._uno.send("U", self._trigger_pin, self._echo_pin)
        return echo_us * CM_PER_US / 2 if echo_us else None
