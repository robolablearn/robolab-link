"""A 16 x 2 LCD with an I2C backpack (PCF8574), on D1 (SDA) and D2 (SCL).

The LCD blocks call the functions here when the board is a Mieo.
They do what the LiquidCrystal_I2C library does on the other boards, so a
program shows the same thing everywhere and in Circuit Sim. If nothing
answers at the address, that is said once and the blocks do nothing.
"""

import time

from machine import I2C, Pin

import pins

_say = print
_bus = None


def _i2c():
    """The board's I2C bus: D1 SDA, D2 SCL."""
    return I2C(0, sda=Pin(pins.gpioof("D1")), scl=Pin(pins.gpioof("D2")), freq=400000)


def _missing(what, address):
    _say("{}: nothing answers at {} - wire SDA to D1, SCL to D2, VCC and GND,"
         " and check the address".format(what, hex(address)))


def _text(value):
    """A value the way Arduino's print() writes it: whole numbers as they
    are, other numbers with two decimals, True and False as 1 and 0."""
    if value is True:
        return "1"
    if value is False:
        return "0"
    if isinstance(value, float):
        if value != value:
            return "nan"
        if value in (float("inf"), float("-inf")):
            return "inf"
        if value == int(value):
            return str(int(value))
        return "{:.2f}".format(value)
    return str(value)


class _Lcd:
    """An HD44780 LCD behind a PCF8574 I2C backpack: P0 RS, P2 EN, P3 the
    backlight, P4-P7 the data lines D4-D7."""

    def __init__(self, address):
        self.address = address
        self.light = 0x08
        self.mode = 0x04                  # display on, no cursor, no blink
        _bus.writeto(address, bytes([self.light]))
        time.sleep_ms(50)
        for _ in range(3):                # into 8-bit mode whatever it was
            self._nibble(0x30)
            time.sleep_ms(5)
        self._nibble(0x20)                # then 4-bit
        time.sleep_ms(1)
        self._command(0x28)               # two lines, 5 x 8 dots
        self._command(0x08 | self.mode)
        self.clear()
        self._command(0x06)               # left to right, no shift

    def _write(self, byte):
        try:
            _bus.writeto(self.address, bytes([byte | self.light]))
        except OSError:
            pass

    def _nibble(self, data):
        self._write(data | 0x04)
        time.sleep_us(1)
        self._write(data & 0xFB)
        time.sleep_us(50)

    def _send(self, value, rs):
        self._nibble((value & 0xF0) | rs)
        self._nibble(((value << 4) & 0xF0) | rs)

    def _command(self, value):
        self._send(value, 0)

    def clear(self):
        self._command(0x01)
        time.sleep_ms(2)

    def setcursor(self, col, row):
        row = 1 if row >= 1 else 0
        col = max(0, col)
        self._command(0x80 | ((row * 0x40 + col) & 0x7F))

    def write(self, words):
        for letter in words:
            self._send(ord(letter) & 0xFF, 1)

    def backlight(self, on):
        self.light = 0x08 if on else 0
        self._write(0)

    def cursor(self, show, blink):
        self.mode = 0x04 | (0x02 if show else 0) | (0x01 if blink else 0)
        self._command(0x08 | self.mode)


_lcd = None


def init(address=0x27):
    global _lcd, _bus
    try:
        _bus = _i2c()
        _lcd = _Lcd(address)
    except OSError:
        _lcd = None
        _missing("LCD", address)


def set_cursor(col, row):
    if _lcd:
        _lcd.setcursor(int(col), int(row))


def print(value):
    if _lcd:
        _lcd.write(_text(value))


def clear():
    if _lcd:
        _lcd.clear()


def backlight(on):
    if _lcd:
        _lcd.backlight(on)


def cursor(show, blink):
    if _lcd:
        _lcd.cursor(show, blink)
