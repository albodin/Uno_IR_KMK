# Protocol with the SpotiLike host over the second USB serial port, one line each:
#   host -> board:  ping | hsv H S V | breathe H S V | off   (0-255, KMK hue scale)
#   board -> host:  pong spotilike <version> | press | release
# Input is only matched against these commands, never evaluated (unlike KMK's SerialACE).
import usb_cdc

from kmk.extensions.rgb import AnimationModes
from kmk.keys import make_key
from kmk.modules import Module

PROTOCOL_VERSION = 1
MAX_LINE = 64

_PONG = ('pong spotilike %d\n' % PROTOCOL_VERSION).encode()


def _byte(text):
    value = int(text)
    if value < 0 or value > 255:
        raise ValueError('out of range')
    return value


class HostLink(Module):
    def __init__(self, rgb):
        self.rgb = rgb
        self.serial = usb_cdc.data
        self._buffer = bytearray()

    def key(self):
        '''A key that reports press/release to the host instead of typing.'''
        return make_key(
            on_press=lambda *args: self._send(b'press\n'),
            on_release=lambda *args: self._send(b'release\n'),
        )

    def _send(self, message):
        serial = self.serial
        # never block the keyboard loop when no host is listening
        if serial is None or not serial.connected:
            return
        try:
            serial.write(message)
        except Exception:
            pass

    def _show(self, hue, sat, val, mode):
        rgb = self.rgb
        rgb.hue = hue
        rgb.sat = sat
        rgb.val = val
        rgb.animation_mode = mode

    def _handle(self, line):
        try:
            parts = line.decode().split()
        except Exception:
            return
        if not parts:
            return
        command = parts[0]
        try:
            if command == 'ping' and len(parts) == 1:
                self._send(_PONG)
            elif command == 'off' and len(parts) == 1:
                self._show(0, 0, 0, AnimationModes.STATIC)
            elif command in ('hsv', 'breathe') and len(parts) == 4:
                hue, sat, val = _byte(parts[1]), _byte(parts[2]), _byte(parts[3])
                if command == 'hsv':
                    self._show(hue, sat, val, AnimationModes.STATIC)
                else:
                    self._show(hue, sat, val, AnimationModes.BREATHING)
        except ValueError:
            pass

    def during_bootup(self, keyboard):
        if self.serial is None:
            return
        try:
            self.serial.timeout = 0
            self.serial.write_timeout = 0
        except AttributeError:
            pass

    def before_hid_send(self, keyboard):
        serial = self.serial
        if serial is None:
            return
        waiting = serial.in_waiting
        if not waiting:
            return
        self._buffer.extend(serial.read(waiting))
        while True:
            idx = self._buffer.find(b'\n')
            if idx < 0:
                if len(self._buffer) > MAX_LINE:
                    self._buffer = bytearray()
                return
            line = bytes(self._buffer[:idx])
            self._buffer = self._buffer[idx + 1:]
            if len(line) <= MAX_LINE:
                self._handle(line)

    def before_matrix_scan(self, keyboard):
        pass

    def after_matrix_scan(self, keyboard):
        pass

    def after_hid_send(self, keyboard):
        pass

    def on_powersave_enable(self, keyboard):
        pass

    def on_powersave_disable(self, keyboard):
        pass
