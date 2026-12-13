"""Potentiometers (knobs), the ends on 3V3 and GND and the middle leg on the
pin.

The Potentiometer blocks call the functions here when the board is a Mieo.
"""

import pins


def position(pin):
    """Where the knob is turned to, 0-100 %."""
    return pins.analogread(pin) * 100 / 4095


def scaled(pin, top=180):
    """Where the knob is turned to, from 0 to `top` (an angle for a servo, say)."""
    return pins.analogread(pin) * top / 4095
