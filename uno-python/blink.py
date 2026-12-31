import time

from uno import Uno

BLINK_COUNT = 10
BLINK_INTERVAL_S = 0.3

with Uno() as uno:
    led = uno.led()
    for _ in range(BLINK_COUNT):
        led.on()
        time.sleep(BLINK_INTERVAL_S)
        led.off()
        time.sleep(BLINK_INTERVAL_S)
