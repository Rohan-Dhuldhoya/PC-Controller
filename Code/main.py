#Imports (CircuitPython)
import board
import time
from adafruit_ble import BLERadio
import analogio
import digitalio
from adafruit_debouncer import Button
from adafruit_ble import BLERadio
from adafruit_ble.advertising.standard import ProvideServicesAdvertisement
from adafruit_ble.services.standard.hid import HIDService
from adafruit_hid.mouse import Mouse

# Set up bluetooth low energy and advertise the name so your pc can see it (note for imports, I skipped this step for now but above you need to add to libs)
ble = BLERadio()
ble.name = "Your Cool Joystick"

hid = HIDService()
advertisement = ProvideServicesAdvertisement(hid) # These two lines broadcasts "look imma HID device, this so your pc knows what this is!"

mouse = Mouse(hid.devices) # This line is to connect the virtual mouse object to the service
ble.start_advertising(advertisement) # This line is where the broadcasting starts.

x_axis = analogio.AnalogIn(board.A0) # Establishes the left/right voltage on the software level
y_axis = analogio.AnalogIn(board.A1) # Establishes the samething for up/down

left_pin = digitalio.DigitalInOut(board.d2)