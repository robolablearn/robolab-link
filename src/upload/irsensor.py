"""IR obstacle sensor boards: OUT goes low when something is in front.

The IR Sensor blocks call the functions here when the board is a Mieo.
"""

import pins


def obstacle(pin):
    """True while OUT is low: something is in front of the sensor."""
    return pins.digitalread(pin) == 0
