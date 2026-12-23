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

left_pin = digitalio.DigitalInOut(board.D2) # "claims" the space
left_pin.direction = digitalio.Direction.INPUT # Starts the listeining for left click
left_pin.pull = digitalio.Pull.UP # Turns on the ESP32's internal pull up resistor
left_btn = Button(left_pin) # One button = one clicks (Debouncer due to physics, many clicks may happen this issues a latency to prevent this.)

#Samething for right except on pin D3
right_pin = digitalio.DigitalInOut(board.D3)
right_pin.direction = digitalio.Direction.INPUT
right_pin.pull = digitalio.Pull.UP
right_btn = Button(right_pin)


# Calibration (Used a bit help from Google for this. This is because I need to learn about deadzones, and mathematical centers.)
CENTER = 32768 # Theoretical mid of the reading
DEADZONE= 3000 # Ignore small jitter like a small slight move (maybe next time I create this, I can add some physical resistance)
MAX_SPEED = 15 # Essentially a DPI, how much it the pixel moves per twist, but I wonder if I could possibly use some type of gravity math, and physics, so more forceful, fast pushes end up moving it more like a modern smartphone.

def get_speed(raw_val): # Creating a instruction about how fast to go (this is what I meant by forceful vs not and how it would work)
    offset = raw_val - CENTER # Essentially just math finding out how far the stick is pushed from the baseline (center)
    if abs(offset) < DEADZONE: # If stick is in the dead zone (if statement) 
        return 0 # Makes cursor stay still
    return int((offset / CENTER) * MAX_SPEED) # Some extra math to convert decimal into pixel speed (Used a bit of google for this)

#Now we have the final step. The Main loop. This consistently checking certain peramemeters, while it may drain a bit of battery I deem it neccesary.
while True:
    if not ble.connected:
        if not ble.advertising:
            ble.start_advertising(advertisement)
        time.sleep(0.1)
        continue

    left_btn.update()
    right_btn.update()

    if left_btn.fell:
        mouse.press(Mouse.LEFT_BUTTON)
    if left_btn.rose:
        mouse.release(Mouse.LEFT_BUTTON)
    if right_btn.fell:
        mouse.press(Mouse.RIGHT_BUTTON)
    if right_btn.rose:
        mouse.release(Mouse.RIGHT_BUTTON)

    move_x = get_speed(x_axis.value)
    move_y = get_speed(y_axis.value)

    if move_x !=0 or move_y !=0: # Sends a packet if there a movement of the joystick
        mouse.move(x=move_x, y=move_y)

    time.sleep(0.01) # Pauses for smooth tracking instead of rapid movements.