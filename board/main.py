# SpotiLike button. The host protocol is in hostlink.py.
import microcontroller

from kmk.extensions.rgb import RGB
from hostlink import HostLink
from uno import Uno_IR

keyboard = Uno_IR()

# animation_speed sets the "breathe" rate
rgb = RGB(pixel_pin=microcontroller.pin.GPIO4, num_pixels=1, val_default=0, animation_speed=3)
keyboard.extensions.append(rgb)

link = HostLink(rgb)
keyboard.modules.append(link)

keyboard.keymap = [[link.key()]]

keyboard.debug_enabled = False

if __name__ == '__main__':
    keyboard.go()
