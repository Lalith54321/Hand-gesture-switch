import cv2
import mediapipe as mp
import serial
import time

# Replace with your Arduino COM port
ARDUINO_PORT = 'COM6'
BAUD = 9600

# Attempt to connect to Arduino
try:
    arduino = serial.Serial(ARDUINO_PORT, BAUD, timeout=1)
    time.sleep(2)  # Wait for Arduino connection
    print("✅ Connected to Arduino on", ARDUINO_PORT)
except Exception as e:
    print(f"⚠ Could not open Arduino port {ARDUINO_PORT}: {e}")
    arduino = None

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Cooldown
last_gesture_time = 0
cooldown = 5  # seconds

# Gesture display timer
last_display_time = 0
last_gesture_name = "None"

# Gesture map
gesture_names = {
    1: "Thumbs Up",
    2: "Fist",
    3: "Open Palm",
    5: "Victory ✌",
    0: "Unknown"
}

def detect_gesture(hand_landmarks):
    tips = [4, 8, 12, 16, 20]
    fingers = []
    landmarks = hand_landmarks.landmark

    # Thumb
    if landmarks[tips[0]].x < landmarks[tips[0] - 1].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers
    for i in range(1, 5):
        if landmarks[tips[i]].y < landmarks[tips[i] - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    # Map to gestures
    if fingers == [1, 0, 0, 0, 0]:
        return 1  # Thumbs Up
    if fingers == [0, 0, 0, 0, 0]:
        return 2  # Fist
    if fingers == [1, 1, 1, 1, 1]:
        return 3  # Open Palm
    if fingers == [0, 1, 1, 0, 0]:
        return 5  # Victory ✌

    return 0  # Unknown

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Error: Could not open webcam.")
    exit()

print("\n🖐 Available Gestures:")
for g_id, g_name in gesture_names.items():
    if g_id != 0:
        print(f"  {g_id} → {g_name}")
print("\nShow gestures to the webcam. Press 'q' to quit.\n")

while True:
    success, img = cap.read()
    if not success:
        print("Failed to capture frame.")
        continue

    img = cv2.flip(img, 1)
    rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_img)
    gesture = 0

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            gesture = detect_gesture(hand_landmarks)

            current_time = time.time()
            if gesture != 0 and (current_time - last_gesture_time) > cooldown:
                last_gesture_time = current_time
                last_display_time = current_time
                last_gesture_name = gesture_names.get(gesture, "Unknown")

                print(f"✅ Detected: {last_gesture_name} (ID {gesture})")

                if arduino:
                    arduino.write(bytes([gesture]))

    # Show last detected gesture for 1 second
    if time.time() - last_display_time <= 1:
        cv2.putText(img, f"Gesture: {last_gesture_name}", (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    else:
        cv2.putText(img, "Waiting...", (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Hand Gesture Recognition", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
if arduino:
    arduino.close()
