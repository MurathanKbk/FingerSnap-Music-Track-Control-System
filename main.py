import cv2
import time
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)


cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
print("Warming up camera... Please wait 2 seconds.")
time.sleep(2)

while True:
    success, frame = cap.read()
    if not success:
        print("Waiting for frame...")
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        time.sleep(0.1)
        continue

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Gesture Control", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()