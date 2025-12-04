import os
# Suppress MediaPipe/TensorFlow logs
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import argparse
import sys

# Argument parsing
parser = argparse.ArgumentParser(description="Virtual Mouse")
parser.add_argument('--headless', action='store_true', help='Run without webcam and GUI')
args = parser.parse_args()

if args.headless:
    print("Running in headless mode: webcam and GUI disabled.")
    sys.exit(0)

# Prevent mouse from going out of screen
pyautogui.FAILSAFE = False

# Mediapipe hands setup
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# Get screen size
screen_w, screen_h = pyautogui.size()

# Check if a finger is up
def finger_up(landmarks, tip_id, pip_id):
    return landmarks[tip_id].y < landmarks[pip_id].y

# Calculate distance between two landmarks
def distance(p1, p2):
    return np.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

def main():
    print("Initializing webcam...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open webcam. Please check if your camera is connected and not used by another application.")
        return

    print("Webcam initialized. Starting Virtual Mouse... Press 'q' to exit.")

    with mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7) as hands:
        while True:
            success, img = cap.read()
            if not success:
                print("Error: Failed to read frame from webcam.")
                break

            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            results = hands.process(img_rgb)

            if results.multi_hand_landmarks:
                for handLms in results.multi_hand_landmarks:
                    mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)
                    landmarks = handLms.landmark

                    index_tip = landmarks[8]
                    index_pip = landmarks[6]
                    thumb_tip = landmarks[4]

                    # Move cursor when index finger is up
                    if finger_up(landmarks, 8, 6):
                        x = int(index_tip.x * screen_w)
                        y = int(index_tip.y * screen_h)
                        pyautogui.moveTo(x, y)
                        cv2.putText(img, "MOVE", (10, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                    # Click when thumb + index touch
                    if distance(index_tip, thumb_tip) < 0.03:
                        pyautogui.click()
                        cv2.putText(img, "CLICK!", (10, 80),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

                    # Scroll when index finger is down
                    if not finger_up(landmarks, 8, 6):
                        pyautogui.scroll(-30)
                        cv2.putText(img, "SCROLL", (10, 120),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

            cv2.imshow("Virtual Mouse", img)
            if cv2.waitKey(1) == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
