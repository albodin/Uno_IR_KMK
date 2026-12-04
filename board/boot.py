import microcontroller

from kmk.bootcfg import bootcfg

# Hold the key while plugging in to get the CIRCUITPY drive.
# bootcfg ignores storage= unless sense= is given, and cdc_console=False would
# also disable the data port (usb_cdc.enable defaults to data=False).
bootcfg(
    sense=microcontroller.pin.GPIO5,  # the keyswitch, low while held
    cdc_console=True,
    cdc_data=True,
    storage=False,
)
