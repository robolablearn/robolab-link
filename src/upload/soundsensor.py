"""Sound sensor boards: AO gives how loud, DO goes high on a loud sound.

The Sound Sensor blocks call the functions here when the board is a Mieo.
"""

import pins


def _percent(pin):
    """An analog output (AO) as 0-100 %."""
    return pins.analogread(pin) * 100 / 4095


def level(pin):
    """How loud, 0-100 %, from AO."""
    return _percent(pin)


def loud(pin):
    """True while DO is high: louder than the board's knob is set to."""
    return pins.digitalread(pin) == 1
