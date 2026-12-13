"""Light dependent resistors (LDR), wired from 3V3 to the pin, with a 10k
resistor from the pin to GND: the brighter, the higher the pin's voltage.

The Light Sensor blocks call the functions here when the board is a Mieo.
"""

import pins


def level(pin):
    """How bright it is, 0-100 %."""
    return pins.analogread(pin) * 100 / 4095


def dark(pin, below=30):
    """True while the light level is under `below` %."""
    return level(pin) < below
