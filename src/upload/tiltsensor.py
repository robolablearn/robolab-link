"""Tilt (ball) switches, one leg on the pin and the other on GND: the pin's
pull-up resistor makes it high when the switch is tipped over and open.

The Tilt Switch blocks call the functions here when the board is a Mieo.
"""

import pins

_say = print
_ready = {}


def _pull_up(pin):
    """Turn on the pin's pull-up resistor, once."""
    if pin in _ready:
        return
    _ready[pin] = True
    try:
        pins.pinmode(pin, pins.INPULLUP)
    except ValueError as error:
        # S1 and S2 are inputs with no pull-up inside the chip.
        _say("Tilt switch:", error)
        pins.pinmode(pin, "in")


def tilted(pin):
    """True while the switch is tipped over."""
    _pull_up(pin)
    return pins.digitalread(pin) == 1
