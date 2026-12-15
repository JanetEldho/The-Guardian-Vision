import cv2
import mediapipe as mp
import time
import requests
import os

# Initialize MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

tip_ids = [4, 8, 12, 16, 20]

prev_fingers = []

# -------------------------------
# STATE VARIABLES
# -------------------------------
gesture_stage = 0
gesture_start_time = None

fist_start_time = None

# Cooldown system
last_alert_time = 0
COOLDOWN = 10  # seconds

# -------------------------------
# ALERT FUNCTION (REUSABLE)
# -------------------------------
def send_alert(event, frame, current_time):
    if not os.path.exists("screenshots"):
        os.makedirs("screenshots")

    filename = f"screenshots/alert_{int(current_time)}.jpg"
    cv2.imwrite(filename, frame)

    print(f"📸 Screenshot saved: {filename}")

    try:
        response = requests.post(
            "http://127.0.0.1:5000/alert",
            json={
                "event": event,
                "time": current_time,
                "image": filename
            }
        )
        print(f"{event} sent:", response.status_code)
    except Exception as e:
        print("Error sending alert:", e)


# -------------------------------
# MAIN LOOP
# -------------------------------
while True:
    success, frame = cap.read()
    if not success:
        break
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):

            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            lm_list = []

            for id, lm in enumerate(hand_landmarks.landmark):
                h, w, c = frame.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append((cx, cy))

            if lm_list:
                fingers = []

                # Detect hand type
                hand_label = results.multi_handedness[idx].classification[0].label

                # Thumb logic
                if hand_label == "Right":
                    fingers.append(1 if lm_list[4][0] < lm_list[3][0] else 0)
                else:
                    fingers.append(1 if lm_list[4][0] > lm_list[3][0] else 0)

                # Other fingers
                for i in range(1, 5):
                    fingers.append(1 if lm_list[tip_ids[i]][1] < lm_list[tip_ids[i]-2][1] else 0)

                # Print only when changed
                if fingers != prev_fingers:
                    print("Hand:", hand_label, "| Fingers:", fingers)
                    prev_fingers = fingers.copy()

                # -------------------------------
                # GESTURE DEFINITIONS
                # -------------------------------
                is_open_palm = fingers == [1, 1, 1, 1, 1]
                is_fist = fingers == [0, 0, 0, 0, 0]
                is_thumb_tucked = fingers[0] == 0 and fingers[1:] == [1, 1, 1, 1]

                current_time = time.time()

                # -------------------------------
                # SOS SEQUENCE
                # -------------------------------

                if gesture_stage == 0:
                    if is_open_palm:
                        gesture_stage = 1
                        gesture_start_time = current_time
                        print("Stage 1: Open Palm")

                elif gesture_stage == 1:
                    if is_thumb_tucked:
                        gesture_stage = 2
                        print("Stage 2: Thumb Tucked")

                elif gesture_stage == 2:
                    if is_fist:
                        gesture_stage = 3
                        print("Stage 3: Fist")

                if gesture_stage == 3:

                    if current_time - last_alert_time > COOLDOWN:
                        print("🚨 SOS DISTRESS SIGNAL DETECTED 🚨")
                        send_alert("SOS_SEQUENCE", frame, current_time)
                        last_alert_time = current_time
                    else:
                        print("Cooldown active... skipping alert")

                    gesture_stage = 0
                    gesture_start_time = None

                # Reset if too slow
                if gesture_start_time and (current_time - gesture_start_time > 3):
                    gesture_stage = 0
                    gesture_start_time = None

                # -------------------------------
                # FIST HOLD DETECTION
                # -------------------------------
                if is_fist:

                    if fist_start_time is None:
                        fist_start_time = current_time

                    elif current_time - fist_start_time > 2:

                        print("🟠 FIST HOLD DETECTED")

                        if current_time - last_alert_time > COOLDOWN:
                            send_alert("FIST_HOLD", frame, current_time)
                            last_alert_time = current_time
                        else:
                            print("Cooldown active... skipping fist alert")

                        fist_start_time = None

                else:
                    fist_start_time = None

    cv2.imshow("Guardian Vision - Multi Event Detection", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()