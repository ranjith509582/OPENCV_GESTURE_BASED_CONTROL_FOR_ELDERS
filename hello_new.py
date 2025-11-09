import cv2
import mediapipe as mp
import pyfirmata

# Arduino setup
comport = 'COM3'
board = pyfirmata.Arduino(comport)

led = board.get_pin('d:8:o')      # LED on pin 8
buzzer = board.get_pin('d:9:o')   # Buzzer on pin 9
motor = board.get_pin('d:10:o')   # Motor on pin 10

def control_devices(finger_count):
    # Turn all outputs off first
    led.write(0)
    buzzer.write(0)
    motor.write(0)

    if finger_count == 1:
        led.write(1)
    elif finger_count == 2:
        buzzer.write(1)
    elif finger_count == 3:
        motor.write(1)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

video = cv2.VideoCapture(0)

tip_ids = [4, 8, 12, 16, 20]

while True:
    ret, frame = video.read()
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)
    finger_count = 0

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            lm_list = []
            for id, lm in enumerate(hand_landmarks.landmark):
                h, w, _ = frame.shape
                lm_list.append((int(lm.x * w), int(lm.y * h)))
            fingers = []
            # Thumb
            if lm_list[tip_ids[0]][0] > lm_list[tip_ids[0] - 1][0]:
                fingers.append(1)
            else:
                fingers.append(0)
            # Other fingers
            for i in range(1, 5):
                if lm_list[tip_ids[i]][1] < lm_list[tip_ids[i] - 2][1]:
                    fingers.append(1)
                else:
                    fingers.append(0)
            finger_count = sum(fingers)
            # Only act for 1, 2, or 3 fingers
            if finger_count in [1, 2, 3]:
                control_devices(finger_count)
                if finger_count == 1:
                    status = "LED ON"
                elif finger_count == 2:
                    status = "BUZZER ON"
                elif finger_count == 3:
                    status = "MOTOR ON"
            else:
                status = "ALL OFF"
                control_devices(0)  # Ensure all devices are OFF
            cv2.putText(frame, f'Finger count: {finger_count} - {status}', (20, 460), cv2.FONT_HERSHEY_COMPLEX, 1, (255,255,255), 1, cv2.LINE_AA)
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("frame", frame)
    k = cv2.waitKey(1)
    if k == ord("k"):
        break

video.release()
cv2.destroyAllWindows()