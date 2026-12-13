"""An MPU6050 accelerometer and gyroscope on D1 (SDA) and D2 (SCL), address 0x68.

The MPU6050 blocks call the functions here when the board is a Mieo.
Like the Adafruit MPU6050 library: read() takes a reading, then
acceleration() gives m/s2, gyro() rad/s and temperature() degrees C.
"""

import math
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


G = 9.80665

# The ranges and filters, by the names the blocks give them, as the values
# their registers take.
_ACCEL = {"MPU6050_RANGE_2_G": 0, "MPU6050_RANGE_4_G": 1, "MPU6050_RANGE_8_G": 2,
          "MPU6050_RANGE_16_G": 3}
_GYRO = {"MPU6050_RANGE_250_DEG": 0, "MPU6050_RANGE_500_DEG": 1, "MPU6050_RANGE_1000_DEG": 2,
         "MPU6050_RANGE_2000_DEG": 3}
_GYRO_LSB = (131.0, 65.5, 32.8, 16.4)
_BAND = {"MPU6050_BAND_260_HZ": 0, "MPU6050_BAND_184_HZ": 1, "MPU6050_BAND_94_HZ": 2,
         "MPU6050_BAND_44_HZ": 3, "MPU6050_BAND_21_HZ": 4, "MPU6050_BAND_10_HZ": 5,
         "MPU6050_BAND_5_HZ": 6}

_mpu = None
_event = {"a": (0.0, 0.0, 0.0), "g": (0.0, 0.0, 0.0), "temp": 0.0}


def init(accel="MPU6050_RANGE_2_G", gyro="MPU6050_RANGE_250_DEG", band="MPU6050_BAND_260_HZ"):
    global _mpu, _bus
    try:
        bus = _bus = _i2c()
        bus.writeto_mem(0x68, 0x6B, b"\x80")          # reset
        time.sleep_ms(100)
        bus.writeto_mem(0x68, 0x6B, b"\x01")          # wake, on the gyro's clock
        _mpu = (_ACCEL.get(accel, 0), _GYRO.get(gyro, 0))
        bus.writeto_mem(0x68, 0x1C, bytes([_mpu[0] << 3]))
        bus.writeto_mem(0x68, 0x1B, bytes([_mpu[1] << 3]))
        bus.writeto_mem(0x68, 0x1A, bytes([_BAND.get(band, 0)]))
    except OSError:
        _mpu = None
        _missing("MPU6050", 0x68)


def read():
    """getEvent(): acceleration in m/s2, turning in rad/s, temperature in C."""
    global _event
    if not _mpu:
        return
    try:
        data = _bus.readfrom_mem(0x68, 0x3B, 14)
    except OSError:
        return

    def word(i):
        value = (data[i] << 8) | data[i + 1]
        return value - 65536 if value > 32767 else value

    accel = 16384.0 / (1 << _mpu[0])
    gyro = _GYRO_LSB[_mpu[1]]
    rad = math.pi / 180
    _event = {
        "a": tuple(word(i) / accel * G for i in (0, 2, 4)),
        "g": tuple(word(i) / gyro * rad for i in (8, 10, 12)),
        "temp": word(6) / 340.0 + 36.53,
    }


def acceleration(axis):
    return _event["a"]["xyz".index(axis)]


def gyro(axis):
    return _event["g"]["xyz".index(axis)]


def temperature():
    return _event["temp"]
