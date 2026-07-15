import cv2
import time
import math
import subprocess
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)


# --- Media Control Function ---
def control_media(action):
    # By writing this as a multi-line block and feeding it into standard input,
    # we completely bypass the macOS terminal quote-stripping bug.
    # (If you use Spotify, change "com.apple.Music" to "com.spotify.client")
    
    script = f"""
    tell application id "com.apple.Music"
        {action}
    end tell
    """
    
    try:
        subprocess.run(["osascript", "-"], input=script.encode('utf-8'))
    except Exception as e:
        print(f"Failed to control media: {e}") 


cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
print("Warming up camera... Please wait 2 seconds.")
time.sleep(2)

#cooldown variables to prevent rapid-fire trigering
last_action_time = 0
cooldown_seconds = 1.5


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
            # New gesture logic start
            #get the dimensions of the video frame
            h,w,c = frame.shape
            landmarks = hand_landmarks.landmark

            #Extract specific (x,y) coordinates for finger tips
            tx, ty = int(landmarks[4].x * w), int(landmarks[4].y * h)  #tumb
            ix, iy = int(landmarks[8].x * w), int(landmarks[8].y *  h) #index
            mx, my = int(landmarks[12].x * w), int(landmarks[12].y * h) #middle
            rx, ry = int(landmarks[16].x * w), int(landmarks[16].y * h) #ring

            #Calculate the straight-line distance between the thumb and each finger
            dist_index = math.hypot(ix-tx, iy-ty)
            dist_middle = math.hypot(mx-tx, my-ty)
            dist_ring = math.hypot(rx-tx, ry-ty)

            #cooldown timer so one snap doesn't skip a lot of sogs
            current_time = time.time()
            if current_time - last_action_time > cooldown_seconds:
                # pixel threshold for a "snap" or pinch
                threshold = 50

                #1st finger snap (Thumb + Index) = Play/Pause
                if dist_index < threshold:
                    print("Snap detected: Play/Pause")
                    control_media("playpause")
                    last_action_time = current_time
                #2nd finger snap (Thumb + Middle) = Next Track    
                elif dist_middle < threshold:
                    print("Snap detected: Next Track")
                    control_media("next track")
                    last_action_time = current_time
                #3rd finger snap (Thumb + Ring) = Previous Track
                elif dist_ring < threshold:
                    print("Snap detected: Previous Track")
                    control_media("previous track")
                    last_action_time = current_time
    #NEW GESTURE END LOGIC
                
    cv2.imshow("Gesture Control", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()