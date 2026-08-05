"""
Virtual Mouse: Control your computer's cursor using hand gestures only.
Uses MediaPipe Hands for landmark detection, OpenCV for video, and
PyAutoGUI to actually move the OS cursor and trigger clicks.

Gestures:
  - Move index finger              -> Move cursor
  - Pinch thumb + index together   -> Left click
  - Pinch thumb + middle together  -> Right click
  - Index + middle both up, move vertically -> Scroll up/down
  - Press 'q'                       -> Quit
  
"""

import cv2
import numpy as np
import mediapipe as mp
import pyautogui
import time
import math

# --- Safety: lets you abort by slamming the mouse to a screen corner ---
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0  # don't add PyAutoGUI's default delay after each call

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
)

SCREEN_W, SCREEN_H = pyautogui.size()

# --- Tunable parameters ---
FRAME_REDUCTION = 100        # margin so you don't need to reach webcam edges
SMOOTHING = 6                # higher = smoother but more lag
CLICK_DISTANCE_THRESH = 35   # pixels; pinch distance to trigger a click
CLICK_COOLDOWN = 0.4         # seconds between allowed clicks (avoid double-fire)
SCROLL_THRESHOLD = 15        # pixels of vertical movement to count as a scroll tick
SCROLL_AMOUNT = 40           # scroll units per tick

prev_x, prev_y = 0, 0        # smoothed cursor position (previous frame)
last_left_click_time = 0
last_right_click_time = 0
prev_scroll_y = None


def distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def fingers_up(landmarks):
    """Returns [thumb, index, middle, ring, pinky] as booleans."""
    tip_ids = [4, 8, 12, 16, 20]
    pip_ids = [2, 6, 10, 14, 18]
    fingers = [landmarks[tip_ids[0]].x < landmarks[pip_ids[0]].x]  # thumb (approx)
    for tip, pip in zip(tip_ids[1:], pip_ids[1:]):
        fingers.append(landmarks[tip].y < landmarks[pip].y)
    return fingers


def main():
    global prev_x, prev_y, last_left_click_time, last_right_click_time, prev_scroll_y

    cap = cv2.VideoCapture(0)
    cap.set(3, 1280)
    cap.set(4, 720)

    while True:
        success, frame = cap.read()
        if not success:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        # Active tracking zone (so hand doesn't need to reach webcam edges)
        cv2.rectangle(frame, (FRAME_REDUCTION, FRAME_REDUCTION),
                      (w - FRAME_REDUCTION, h - FRAME_REDUCTION), (255, 0, 255), 2)

        status_text = "No hand"

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            landmarks = hand_landmarks.landmark

            index_tip = landmarks[8]
            thumb_tip = landmarks[4]
            middle_tip = landmarks[12]

            ix, iy = int(index_tip.x * w), int(index_tip.y * h)
            tx, ty = int(thumb_tip.x * w), int(thumb_tip.y * h)
            mx, my = int(middle_tip.x * w), int(middle_tip.y * h)

            fingers = fingers_up(landmarks)

            # ---------- Mode 1: Move cursor (index finger up, others down) ----------
            if fingers[1] and not fingers[2] and not fingers[3] and not fingers[4]:
                status_text = "Move"

                # Map from the reduced tracking box to full screen coordinates
                screen_x = np.interp(ix, (FRAME_REDUCTION, w - FRAME_REDUCTION), (0, SCREEN_W))
                screen_y = np.interp(iy, (FRAME_REDUCTION, h - FRAME_REDUCTION), (0, SCREEN_H))

                # Smooth the movement (exponential moving average) to reduce jitter
                curr_x = prev_x + (screen_x - prev_x) / SMOOTHING
                curr_y = prev_y + (screen_y - prev_y) / SMOOTHING

                pyautogui.moveTo(curr_x, curr_y)
                prev_x, prev_y = curr_x, curr_y
                cv2.circle(frame, (ix, iy), 10, (255, 0, 255), cv2.FILLED)

            # ---------- Mode 2: Scroll (index + middle up together) ----------
            elif fingers[1] and fingers[2] and not fingers[3] and not fingers[4]:
                status_text = "Scroll"
                avg_y = (iy + my) // 2

                if prev_scroll_y is not None:
                    delta = prev_scroll_y - avg_y
                    if abs(delta) > SCROLL_THRESHOLD:
                        pyautogui.scroll(SCROLL_AMOUNT if delta > 0 else -SCROLL_AMOUNT)
                        prev_scroll_y = avg_y
                else:
                    prev_scroll_y = avg_y

                cv2.circle(frame, (ix, iy), 10, (0, 255, 255), cv2.FILLED)
                cv2.circle(frame, (mx, my), 10, (0, 255, 255), cv2.FILLED)
            else:
                prev_scroll_y = None

            # ---------- Click detection: pinch gestures (checked every frame) ----------
            thumb_index_dist = distance((tx, ty), (ix, iy))
            thumb_middle_dist = distance((tx, ty), (mx, my))
            now = time.time()

            if thumb_index_dist < CLICK_DISTANCE_THRESH and now - last_left_click_time > CLICK_COOLDOWN:
                pyautogui.click()
                last_left_click_time = now
                status_text = "LEFT CLICK"
                cv2.line(frame, (tx, ty), (ix, iy), (0, 255, 0), 3)

            elif thumb_middle_dist < CLICK_DISTANCE_THRESH and now - last_right_click_time > CLICK_COOLDOWN:
                pyautogui.click(button="right")
                last_right_click_time = now
                status_text = "RIGHT CLICK"
                cv2.line(frame, (tx, ty), (mx, my), (0, 0, 255), 3)

        # --- UI overlay ---
        cv2.rectangle(frame, (0, 0), (300, 50), (0, 0, 0), -1)
        cv2.putText(frame, status_text, (10, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        cv2.imshow("Virtual Mouse - Hand Gesture Control", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
