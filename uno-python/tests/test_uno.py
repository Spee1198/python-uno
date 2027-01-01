"""Tests for uno.py with a fake serial port. No hardware needed."""

from types import SimpleNamespace

import pytest

import uno
from uno import Uno, UnoError


class FakeSerial:
    """Records commands Python writes and returns queued replies."""

    instances = []
    ready = True

    def __init__(self, port, baud_rate, timeout=None, write_timeout=None):
        self.port = port
        self.baud_rate = baud_rate
        self.writes = []
        self.is_open = True
        self.replies = [uno.READY_MESSAGE] if FakeSerial.ready else []
        FakeSerial.instances.append(self)

    def readline(self):
        if self.replies:
            return (self.replies.pop(0) + "\n").encode("ascii")
        return b""

    def write(self, data):
        self.writes.append(data.decode("ascii").strip())
        return len(data)

    def reset_input_buffer(self):
        pass

    def close(self):
        self.is_open = False


@pytest.fixture
def board(monkeypatch):
    FakeSerial.instances = []
    FakeSerial.ready = True
    monkeypatch.setattr(uno.serial, "Serial", FakeSerial)
    board = Uno(port="FAKE")
    fake = FakeSerial.instances[-1]
    yield board, fake
    if fake.is_open:
        fake.replies = ["ok 0"]
        board.close()


def test_startup_waits_for_ready_message(board):
    board, fake = board
    assert fake.port == "FAKE"
    assert fake.baud_rate == uno.BAUD_RATE


def test_startup_timeout_raises_and_closes_port(monkeypatch):
    FakeSerial.instances = []
    FakeSerial.ready = False
    monkeypatch.setattr(uno.serial, "Serial", FakeSerial)
    monkeypatch.setattr(uno, "STARTUP_TIMEOUT_S", 0.05)
    with pytest.raises(UnoError, match="did not answer"):
        Uno(port="FAKE")
    assert FakeSerial.instances[-1].is_open is False


def test_close_releases_pins(board):
    board, fake = board
    fake.replies = ["ok 0"]
    board.close()
    assert fake.writes == ["X"]
    assert fake.is_open is False


def test_send_returns_reply_value(board):
    board, fake = board
    fake.replies = ["ok 42"]
    assert board.send("R", 2) == 42
    assert fake.writes == ["R 2"]


def test_send_error_reply_raises_with_firmware_message(board):
    board, fake = board
    fake.replies = ["err bad pin"]
    with pytest.raises(UnoError, match="bad pin"):
        board.send("W", 99, 1)


def test_send_silence_raises(board):
    board, fake = board
    fake.replies = [""]
    with pytest.raises(UnoError, match="did not reply"):
        board.send("R", 2)


def test_find_port_picks_arduino_vendor_id(monkeypatch):
    ports = [
        SimpleNamespace(vid=0x1234, device="COM1"),
        SimpleNamespace(vid=uno.ARDUINO_USB_VENDOR_ID, device="COM3"),
    ]
    monkeypatch.setattr(uno.list_ports, "comports", lambda: ports)
    assert uno.find_port() == "COM3"


def test_find_port_raises_when_no_arduino(monkeypatch):
    monkeypatch.setattr(uno.list_ports, "comports", lambda: [])
    with pytest.raises(UnoError, match="No Arduino"):
        uno.find_port()


def test_led_on_off_and_brightness(board):
    board, fake = board
    fake.replies = ["ok 0", "ok 0", "ok 0", "ok 0"]
    led = board.led(9)
    led.on()
    led.off()
    led.set_brightness(0.5)
    assert fake.writes == ["M 9 1", "W 9 1", "W 9 0", "P 9 128"]


@pytest.mark.parametrize("fraction", [-0.1, 1.1])
def test_led_brightness_out_of_range_sends_nothing(board, fraction):
    board, fake = board
    fake.replies = ["ok 0"]
    led = board.led(9)
    with pytest.raises(ValueError, match="brightness"):
        led.set_brightness(fraction)
    assert fake.writes == ["M 9 1"]


def test_button_pressed_reads_low(board):
    board, fake = board
    fake.replies = ["ok 0", "ok 0", "ok 1"]
    button = board.button(2)
    assert button.is_pressed() is True
    assert button.is_pressed() is False
    assert fake.writes == ["M 2 2", "R 2", "R 2"]


def test_analog_read_returns_fraction(board):
    board, fake = board
    fake.replies = ["ok 512"]
    assert board.analog(uno.A0).read() == pytest.approx(512 / 1023)
    assert fake.writes == ["A 14"]


def test_servo_move_and_glide(board):
    board, fake = board
    fake.replies = ["ok 0", "ok 0", "ok 0"]
    servo = board.servo(9)
    servo.move_to(90)
    servo.glide_to(0)
    servo.glide_to(180)
    assert fake.writes == ["S 9 90", "G 9 544", "G 9 2400"]


@pytest.mark.parametrize("degrees", [-1, 181])
def test_servo_out_of_range_sends_nothing(board, degrees):
    board, fake = board
    servo = board.servo(9)
    with pytest.raises(ValueError, match="degrees"):
        servo.move_to(degrees)
    with pytest.raises(ValueError, match="degrees"):
        servo.glide_to(degrees)
    assert fake.writes == []


def test_buzzer_plays_note(board, monkeypatch):
    board, fake = board
    fake.replies = ["ok 0"]
    sleeps = []
    monkeypatch.setattr(uno.time, "sleep", sleeps.append)
    board.buzzer(6).play(440, 0.25)
    assert fake.writes == ["T 6 440 250"]
    assert sleeps == [0.25]


@pytest.mark.parametrize(
    "frequency_hz,duration_s",
    [(20, 0.25), (70000, 0.25), (440, 0)],
)
def test_buzzer_bad_input_sends_nothing(board, frequency_hz, duration_s):
    board, fake = board
    with pytest.raises(ValueError):
        board.buzzer(6).play(frequency_hz, duration_s)
    assert fake.writes == []


def test_distance_sensor_converts_echo_to_cm(board):
    board, fake = board
    fake.replies = ["ok 1000"]
    assert board.distance_sensor(7, 8).read_cm() == pytest.approx(17.15)
    assert fake.writes == ["U 7 8"]


def test_distance_sensor_no_echo_returns_none(board):
    board, fake = board
    fake.replies = ["ok 0"]
    assert board.distance_sensor(7, 8).read_cm() is None
