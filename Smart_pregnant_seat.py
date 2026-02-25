import cv2
import numpy as np
import time
import subprocess

# -----------------------------
# Voice Engine Setup
# -----------------------------
def speak(text, lang='en'):
    if lang == 'ko':
        voice_command = (
            'Add-Type -AssemblyName System.Speech; '
            '$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
            '$s.SelectVoice("Microsoft Heami Desktop"); '
            f'$s.Speak("{text}")'
        )
    else:
        voice_command = (
            'Add-Type -AssemblyName System.Speech; '
            '$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
            f'$s.Speak("{text}")'
        )
    subprocess.Popen(['PowerShell', '-Command', voice_command])

def speak_bilingual(korean, english, korean_delay=2):
    speak(korean, lang='ko')           # Korean speaks first
    time.sleep(korean_delay)           # wait for Korean to finish
    speak(english, lang='en')

# -----------------------------
# Smart Seat Class (State Machine)
# -----------------------------
class SmartSeat:
    def __init__(self):
        self.state = "CLOSED"
        self.timer_start = None

    def open_seat(self):
        if self.state != "OPEN":
            speak_bilingual(
                "임산부석이 열립니다",
                "The pregnant seat is opening",
                korean_delay=2
            )
        self.state = "OPEN"
        self.timer_start = None

    def start_countdown(self):
        if self.state != "COUNTDOWN":
            speak_bilingual(
                "배지가 감지되지 않았습니다. 10초 후 닫힙니다",
                "No badge detected. Seat will close in 10 seconds",
                korean_delay=4  # longer sentence needs more delay
            )
            self.timer_start = time.time()
        self.state = "COUNTDOWN"

    def close_seat(self):
        if self.state != "CLOSED":
            speak_bilingual(
                "임산부석이 닫힙니다",
                "The pregnant seat is closing",
                korean_delay=2
            )
        self.state = "CLOSED"
        self.timer_start = None

# -----------------------------
# Initialize
# -----------------------------
seat = SmartSeat()
cap = cv2.VideoCapture(0)

print("Smart Pregnancy Seat System Started")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.resize(frame, (640, 480))
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    lower_pink = np.array([140, 50, 50])
    upper_pink = np.array([170, 255, 255])

    mask = cv2.inRange(hsv, lower_pink, upper_pink)

    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    badge_detected = False

    for contour in contours:
        area = cv2.contourArea(contour)
        if area > 2000:
            badge_detected = True
            x, y, w, h = cv2.boundingRect(contour)
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 255), 3)
            cv2.putText(frame, "Pregnant Badge Detected",
                        (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7, (255, 0, 255), 2)

    # -----------------------------
    # Seat Logic
    # -----------------------------
    if badge_detected:
        seat.open_seat()
    else:
        if seat.state == "OPEN":
            seat.start_countdown()

        if seat.state == "COUNTDOWN":
            elapsed = time.time() - seat.timer_start
            remaining = int(10 - elapsed)

            if elapsed >= 10:
                seat.close_seat()
            else:
                cv2.putText(frame,
                            f"Closing in {remaining} sec",
                            (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1, (0, 0, 255), 2)

    cv2.putText(frame,
                f"Seat State: {seat.state}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 255, 0), 2)

    cv2.imshow("Smart Pregnancy Seat System", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()