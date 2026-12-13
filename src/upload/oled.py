"""An SSD1306 OLED (128 x 64 or 128 x 32) on D1 (SDA) and D2 (SCL).

The OLED blocks call the functions here when the board is a Mieo.
They draw the way the Adafruit SSD1306 and GFX libraries draw on the other
boards: into memory first, onto the screen at show(). If nothing answers
at the address, that is said once and the blocks do nothing.
"""

import math

from machine import I2C, Pin

import pins

_say = print
_bus = None

WHITE = 1
BLACK = 0
INVERSE = 2


def _round(value):
    """Halves up, as the Arduino side and Circuit Sim round."""
    return int(math.floor(value + 0.5))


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


# The usual 5 x 7 font of small displays, ASCII 32 to 126: five columns a
# letter, the top dot in the lowest bit.
FONT = (
    b"\x00\x00\x00\x00\x00\x00\x00\x5f\x00\x00\x00\x07\x00\x07\x00\x14\x7f\x14\x7f\x14\x24\x2a\x7f\x2a\x12"
    b"\x23\x13\x08\x64\x62\x36\x49\x56\x20\x50\x00\x08\x07\x03\x00\x00\x1c\x22\x41\x00\x00\x41\x22\x1c\x00"
    b"\x2a\x1c\x7f\x1c\x2a\x08\x08\x3e\x08\x08\x00\x80\x70\x30\x00\x08\x08\x08\x08\x08\x00\x00\x60\x60\x00"
    b"\x20\x10\x08\x04\x02\x3e\x51\x49\x45\x3e\x00\x42\x7f\x40\x00\x72\x49\x49\x49\x46\x21\x41\x49\x4d\x33"
    b"\x18\x14\x12\x7f\x10\x27\x45\x45\x45\x39\x3c\x4a\x49\x49\x31\x41\x21\x11\x09\x07\x36\x49\x49\x49\x36"
    b"\x46\x49\x49\x29\x1e\x00\x00\x14\x00\x00\x00\x40\x34\x00\x00\x00\x08\x14\x22\x41\x14\x14\x14\x14\x14"
    b"\x00\x41\x22\x14\x08\x02\x01\x59\x09\x06\x3e\x41\x5d\x59\x4e\x7c\x12\x11\x12\x7c\x7f\x49\x49\x49\x36"
    b"\x3e\x41\x41\x41\x22\x7f\x41\x41\x41\x3e\x7f\x49\x49\x49\x41\x7f\x09\x09\x09\x01\x3e\x41\x41\x51\x73"
    b"\x7f\x08\x08\x08\x7f\x00\x41\x7f\x41\x00\x20\x40\x41\x3f\x01\x7f\x08\x14\x22\x41\x7f\x40\x40\x40\x40"
    b"\x7f\x02\x1c\x02\x7f\x7f\x04\x08\x10\x7f\x3e\x41\x41\x41\x3e\x7f\x09\x09\x09\x06\x3e\x41\x51\x21\x5e"
    b"\x7f\x09\x19\x29\x46\x26\x49\x49\x49\x32\x03\x01\x7f\x01\x03\x3f\x40\x40\x40\x3f\x1f\x20\x40\x20\x1f"
    b"\x3f\x40\x38\x40\x3f\x63\x14\x08\x14\x63\x03\x04\x78\x04\x03\x61\x59\x49\x4d\x43\x00\x7f\x41\x41\x41"
    b"\x02\x04\x08\x10\x20\x00\x41\x41\x41\x7f\x04\x02\x01\x02\x04\x40\x40\x40\x40\x40\x00\x03\x07\x08\x00"
    b"\x20\x54\x54\x78\x40\x7f\x28\x44\x44\x38\x38\x44\x44\x44\x28\x38\x44\x44\x28\x7f\x38\x54\x54\x54\x18"
    b"\x00\x08\x7e\x09\x02\x18\xa4\xa4\x9c\x78\x7f\x08\x04\x04\x78\x00\x44\x7d\x40\x00\x20\x40\x40\x3d\x00"
    b"\x7f\x10\x28\x44\x00\x00\x41\x7f\x40\x00\x7c\x04\x78\x04\x78\x7c\x08\x04\x04\x78\x38\x44\x44\x44\x38"
    b"\xfc\x18\x24\x24\x18\x18\x24\x24\x18\xfc\x7c\x08\x04\x04\x08\x48\x54\x54\x54\x24\x04\x04\x3f\x44\x24"
    b"\x3c\x40\x40\x20\x7c\x1c\x20\x40\x20\x1c\x3c\x40\x30\x40\x3c\x44\x28\x10\x28\x44\x4c\x90\x90\x90\x7c"
    b"\x44\x64\x54\x4c\x44\x00\x08\x36\x41\x00\x00\x00\x77\x00\x00\x00\x41\x36\x08\x00\x02\x01\x02\x04\x02"
)

# A letter the font has no picture for: a box.
NO_LETTER = b"\x7f\x41\x41\x41\x7f"


class _Oled:
    """An SSD1306 OLED, drawn the way Adafruit's GFX library draws: into a
    buffer first, sent to the screen by show()."""

    def __init__(self, width, height, address):
        self.width = max(1, min(128, int(width)))
        self.height = 32 if int(height) <= 32 else 64
        self.address = address
        self.pages = self.height // 8
        self.buffer = bytearray(self.width * self.pages)
        self.cx = 0
        self.cy = 0
        self.size = 1
        self.colour = WHITE
        self.background = WHITE           # the same colour: see-through
        tall = self.height == 64
        for command in (0xAE, 0xD5, 0x80, 0xA8, self.height - 1, 0xD3, 0x00, 0x40,
                        0x8D, 0x14, 0x20, 0x00, 0xA1, 0xC8,
                        0xDA, 0x12 if tall else 0x02, 0x81, 0xCF if tall else 0x8F,
                        0xD9, 0xF1, 0xDB, 0x40, 0xA4, 0xA6, 0x2E, 0xAF):
            _bus.writeto(address, bytes([0x00, command]))

    def _commands(self, *commands):
        try:
            for command in commands:
                _bus.writeto(self.address, bytes([0x00, command]))
        except OSError:
            pass

    def show(self):
        self._commands(0x21, 0, self.width - 1, 0x22, 0, self.pages - 1)
        try:
            _bus.writevto(self.address, (b"\x40", self.buffer))
        except AttributeError:
            _bus.writeto(self.address, b"\x40" + self.buffer)
        except OSError:
            pass

    def clear(self):
        for i in range(len(self.buffer)):
            self.buffer[i] = 0

    def pixel(self, x, y, colour):
        x = _round(x)
        y = _round(y)
        if x < 0 or y < 0 or x >= self.width or y >= self.height:
            return
        i = x + (y >> 3) * self.width
        bit = 1 << (y & 7)
        if colour == INVERSE:
            self.buffer[i] ^= bit
        elif colour == BLACK:
            self.buffer[i] &= ~bit & 0xFF
        else:
            self.buffer[i] |= bit

    def hline(self, x, y, w, colour):
        for i in range(int(w)):
            self.pixel(x + i, y, colour)

    def vline(self, x, y, h, colour):
        for i in range(int(h)):
            self.pixel(x, y + i, colour)

    def line(self, x0, y0, x1, y1, colour):
        ax, ay, bx, by = _round(x0), _round(y0), _round(x1), _round(y1)
        dx = abs(bx - ax)
        dy = -abs(by - ay)
        sx = 1 if ax < bx else -1
        sy = 1 if ay < by else -1
        err = dx + dy
        for _ in range(1000):
            self.pixel(ax, ay, colour)
            if ax == bx and ay == by:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                ax += sx
            if e2 <= dx:
                err += dx
                ay += sy

    def rect(self, x, y, w, h, colour):
        if w <= 0 or h <= 0:
            return
        self.hline(x, y, w, colour)
        if h > 1:
            self.hline(x, y + h - 1, w, colour)
        if h > 2:
            self.vline(x, y + 1, h - 2, colour)
            if w > 1:
                self.vline(x + w - 1, y + 1, h - 2, colour)

    def fillrect(self, x, y, w, h, colour):
        for i in range(int(h)):
            self.hline(x, y + i, w, colour)

    def corners(self, x0, y0, r, which, colour):
        # Quarters of a circle: 1 top left, 2 top right, 4 bottom right,
        # 8 bottom left.
        f = 1 - r
        ddx = 1
        ddy = -2 * r
        x = 0
        y = r
        while x < y:
            if f >= 0:
                y -= 1
                ddy += 2
                f += ddy
            x += 1
            ddx += 2
            f += ddx
            if which & 4:
                self.pixel(x0 + x, y0 + y, colour)
                self.pixel(x0 + y, y0 + x, colour)
            if which & 2:
                self.pixel(x0 + x, y0 - y, colour)
                self.pixel(x0 + y, y0 - x, colour)
            if which & 8:
                self.pixel(x0 - y, y0 + x, colour)
                self.pixel(x0 - x, y0 + y, colour)
            if which & 1:
                self.pixel(x0 - y, y0 - x, colour)
                self.pixel(x0 - x, y0 - y, colour)

    def sides(self, x0, y0, r, which, delta, colour):
        # Filled halves of a circle: 1 right, 2 left, `delta` apart.
        f = 1 - r
        ddx = 1
        ddy = -2 * r
        x = 0
        y = r
        px = x
        py = y
        d = delta + 1
        while x < y:
            if f >= 0:
                y -= 1
                ddy += 2
                f += ddy
            x += 1
            ddx += 2
            f += ddx
            if x < y + 1:
                if which & 1:
                    self.vline(x0 + x, y0 - y, 2 * y + d, colour)
                if which & 2:
                    self.vline(x0 - x, y0 - y, 2 * y + d, colour)
            if y != py:
                if which & 1:
                    self.vline(x0 + py, y0 - px, 2 * px + d, colour)
                if which & 2:
                    self.vline(x0 - py, y0 - px, 2 * px + d, colour)
                py = y
            px = x

    def circle(self, x0, y0, r, colour):
        if r < 0:
            return
        self.pixel(x0, y0 + r, colour)
        self.pixel(x0, y0 - r, colour)
        self.pixel(x0 + r, y0, colour)
        self.pixel(x0 - r, y0, colour)
        self.corners(x0, y0, r, 15, colour)

    def fillcircle(self, x0, y0, r, colour):
        if r < 0:
            return
        self.vline(x0, y0 - r, 2 * r + 1, colour)
        self.sides(x0, y0, r, 3, 0, colour)

    def roundrect(self, x, y, w, h, r, colour):
        r = max(0, min(r, min(w, h) // 2))
        self.hline(x + r, y, w - 2 * r, colour)
        self.hline(x + r, y + h - 1, w - 2 * r, colour)
        self.vline(x, y + r, h - 2 * r, colour)
        self.vline(x + w - 1, y + r, h - 2 * r, colour)
        self.corners(x + r, y + r, r, 1, colour)
        self.corners(x + w - r - 1, y + r, r, 2, colour)
        self.corners(x + w - r - 1, y + h - r - 1, r, 4, colour)
        self.corners(x + r, y + h - r - 1, r, 8, colour)

    def fillroundrect(self, x, y, w, h, r, colour):
        r = max(0, min(r, min(w, h) // 2))
        self.fillrect(x + r, y, w - 2 * r, h, colour)
        self.sides(x + w - r - 1, y + r, r, 1, h - 2 * r - 1, colour)
        self.sides(x + r, y + r, r, 2, h - 2 * r - 1, colour)

    def triangle(self, x0, y0, x1, y1, x2, y2, colour):
        self.line(x0, y0, x1, y1, colour)
        self.line(x1, y1, x2, y2, colour)
        self.line(x2, y2, x0, y0, colour)

    def filltriangle(self, x0, y0, x1, y1, x2, y2, colour):
        a, b, c = sorted(((_round(x0), _round(y0)), (_round(x1), _round(y1)),
                          (_round(x2), _round(y2))), key=lambda p: p[1])

        def across(p, q, y):
            if q[1] == p[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])

        for y in range(a[1], c[1] + 1):
            xa = across(a, c, y)
            xb = across(a, b, y) if y < b[1] else across(b, c, y)
            start = _round(min(xa, xb))
            end = _round(max(xa, xb))
            self.hline(start, y, end - start + 1, colour)

    def letter(self, x, y, code, size, colour, background):
        if 32 <= code <= 126:
            columns = FONT[(code - 32) * 5:(code - 32) * 5 + 5] + b"\x00"
        else:
            columns = NO_LETTER + b"\x00"
        opaque = background != colour
        for i in range(6):
            column = columns[i]
            for j in range(8):
                if (column >> j) & 1:
                    self.fillrect(x + i * size, y + j * size, size, size, colour)
                elif opaque:
                    self.fillrect(x + i * size, y + j * size, size, size, background)

    def write(self, words):
        size = self.size
        for character in words:
            code = ord(character)
            if code == 10:
                self.cx = 0
                self.cy += size * 8
            elif code != 13:
                if self.cx + size * 6 > self.width:
                    self.cx = 0
                    self.cy += size * 8
                self.letter(self.cx, self.cy, code, size, self.colour, self.background)
                self.cx += size * 6

    def scroll(self, kind, start, stop):
        if kind in (0, 1):
            self._commands(0x26 + kind, 0x00, start, 0x00, stop, 0x00, 0xFF, 0x2F)
        else:
            self._commands(0xA3, 0x00, self.height, 0x29 if kind == 2 else 0x2A,
                           0x00, start, 0x00, stop, 0x01, 0x2F)

    def stopscroll(self):
        self._commands(0x2E)

_oled = None


def init(width=128, height=64, address=0x3C):
    global _oled, _bus
    try:
        _bus = _i2c()
        _oled = _Oled(width, height, address)
    except OSError:
        _oled = None
        _missing("OLED", address)


def _draw(name, *args):
    if _oled:
        getattr(_oled, name)(*([int(a) for a in args[:-1]] + [args[-1]]))


def line(x0, y0, x1, y1, colour=WHITE):
    _draw("line", x0, y0, x1, y1, colour)


def rect(x, y, w, h, colour=WHITE):
    _draw("rect", x, y, w, h, colour)


def fill_rect(x, y, w, h, colour=WHITE):
    _draw("fillrect", x, y, w, h, colour)


def circle(x, y, r, colour=WHITE):
    _draw("circle", x, y, r, colour)


def fill_circle(x, y, r, colour=WHITE):
    _draw("fillcircle", x, y, r, colour)


def round_rect(x, y, w, h, r, colour=WHITE):
    _draw("roundrect", x, y, w, h, r, colour)


def fill_round_rect(x, y, w, h, r, colour=WHITE):
    _draw("fillroundrect", x, y, w, h, r, colour)


def triangle(x0, y0, x1, y1, x2, y2, colour=WHITE):
    _draw("triangle", x0, y0, x1, y1, x2, y2, colour)


def fill_triangle(x0, y0, x1, y1, x2, y2, colour=WHITE):
    _draw("filltriangle", x0, y0, x1, y1, x2, y2, colour)


def text_style(size, colour=WHITE, background=BLACK):
    if _oled:
        _oled.size = max(1, min(8, int(size)))
        _oled.colour = colour
        _oled.background = background


def set_cursor(x, y):
    if _oled:
        _oled.cx = int(x)
        _oled.cy = int(y)


def print(value, newline=True):
    if _oled:
        _oled.write(_text(value) + ("\n" if newline else ""))


def clear():
    if _oled:
        _oled.clear()


def show():
    if _oled:
        _oled.show()


def scroll(kind, start, stop):
    if _oled:
        _oled.scroll(int(kind), int(start), int(stop))


def stop_scroll():
    if _oled:
        _oled.stopscroll()
