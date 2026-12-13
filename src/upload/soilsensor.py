"""Soil moisture sensors: SIG gives how wet the soil is.

The Soil Moisture blocks call the functions here when the board is a Mieo.
"""

import pins


def moisture(pin):
    """How wet the soil is, 0-100 %."""
    return pins.analogread(pin) * 100 / 4095


def dry(pin, below=30):
    """True while the moisture is under `below` %: time to water."""
    return moisture(pin) < below
