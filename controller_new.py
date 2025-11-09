import pyfirmata
comport = 'COM6'
board = pyfirmata.Arduino(comport)
leds = [
    board.get_pin('d:8:o'),
    board.get_pin('d:9:o'),
    board.get_pin('d:10:o'),
    board.get_pin('d:11:o'),
    board.get_pin('d:12:o')
]

def led(finger_count):
    # finger_count should be an integer (0-5)
    for i, led in enumerate(leds):
        if i < finger_count:
            led.write(1)
        else:
            led.write(0)