"""Rain sensor boards: AO falls as the plate gets wet, DO goes low when it is wet.

The Rain Sensor blocks call the functions here when the board is a Mieo.
"""

import pins


def _percent(pin):
    """An analog output (AO) as 0-100 %."""
    return pins.analogread(pin) * 100 / 4095


def wetness(pin):
    """How wet the plate is, 0-100 %, from AO."""
    return 100 - _percent(pin)


def wet(pin):
    """True while DO is low: the plate is wet."""
    return pins.digitalread(pin) == 0
