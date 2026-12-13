"""DHT11, DHT21 and DHT22 temperature and humidity sensors.

The DHT blocks call the functions here when the board is a Mieo.
Named dhtsensor because "dht" is MicroPython's own driver, which this uses.
The sensor measures at most every 2 seconds; in between, the last reading
is given again.
"""

import time

import dht
from machine import Pin

import pins

_dhts = {}


def init(no, pin, model):
    """A DHT11, DHT21 or DHT22 on a pin, known by its number."""
    gpio = Pin(pins.gpioof(pin))
    sensor = dht.DHT11(gpio) if str(model) == "11" else dht.DHT22(gpio)
    _dhts[no] = [sensor, None, (float("nan"), float("nan"))]


def _dht(no):
    # The sensor measures at most every 2 seconds; in between, and after a
    # failed reading, the last one is kept.
    entry = _dhts.get(no)
    if entry is None:
        return (float("nan"), float("nan"))
    now = time.ticks_ms()
    if entry[1] is None or time.ticks_diff(now, entry[1]) >= 2000:
        try:
            entry[0].measure()
            entry[2] = (entry[0].temperature(), entry[0].humidity())
        except OSError:
            pass
        entry[1] = now
    return entry[2]


def temperature(no, fahrenheit=False):
    value = _dht(no)[0]
    return value * 1.8 + 32 if fahrenheit else value


def humidity(no):
    return _dht(no)[1]
