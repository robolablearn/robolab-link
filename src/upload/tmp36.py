"""TMP36 temperature sensors: OUT is 0.5 V at 0 C, and 10 mV more for each
degree.

The TMP36 Temperature blocks call the functions here when the board is a Mieo.
"""

import pins


def temperature(pin, fahrenheit=False):
    """The temperature in C, or in F when `fahrenheit` is True."""
    volts = pins.analogread(pin) * 3.3 / 4095
    celsius = (volts - 0.5) * 100
    return celsius * 1.8 + 32 if fahrenheit else celsius
