"""PIR motion sensor boards: OUT goes high while something warm moves in front.

The PIR Motion Sensor blocks call the functions here when the board is a Mieo.
"""

import pins


def motion(pin):
    """True while OUT is high: something warm is moving in front of the sensor."""
    return pins.digitalread(pin) == 1
