"""MQ-3 and MQ-6 gas sensor boards: AO gives how much, DO goes low when there is gas.

The Gas Sensor blocks call the functions here when the board is a Mieo.
"""

import pins


def _percent(pin):
    """An analog output (AO) as 0-100 %."""
    return pins.analogread(pin) * 100 / 4095


def level(pin):
    """How much gas, 0-100 %, from AO."""
    return _percent(pin)


def detected(pin):
    """True while DO is low: more gas than the board's knob is set to."""
    return pins.digitalread(pin) == 0
