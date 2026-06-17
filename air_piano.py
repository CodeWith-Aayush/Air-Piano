import cv2
import mediapipe as mp
import pygame
import time

pygame.init()
pygame.mixer.init()

notes = {
    "C": pygame.mixer.Sound("c2.wav.wav"),
    "C#": pygame.mixer.Sound("c1s.wav.wav"),
    "D": pygame.mixer.Sound("d1.wav.wav"),
    "D#": pygame.mixer.Sound("d1s.wav.wav"),
    "E": pygame.mixer.Sound("e1.wav.wav"),
    "F": pygame.mixer.Sound("f1.wav.wav"),
    "F#": pygame.mixer.Sound("f1s.wav.wav"),
    "G": pygame.mixer.Sound("g1.wav.wav"),
    "G#": pygame.mixer.Sound("g1s.wav.wav"),
    "A": pygame.mixer.Sound("a1.wav.wav"),
    "A#": pygame.mixer.Sound("a1 (1).wav.wav")
}

cap = cv2.VideoCapture(0)

mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    model_complexity=1,
    min_detection_confidence=0.9,
    min_tracking_confidence=0.9
)

mp_draw = mp.solutions.drawing_utils

screen_width = 1366
screen_height = 768

cap.set(3, screen_width)
cap.set(4, screen_height)

cv2.namedWindow("Air Piano", cv2.WINDOW_NORMAL)
cv2.setWindowProperty(
    "Air Piano",
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)

strike_line = 520

keys = [
    ("C", 20, 120),
    ("C#", 130, 230),
    ("D", 240, 340),
    ("D#", 350, 450),
    ("E", 460, 560),
    ("F", 570, 670),
    ("F#", 680, 780),
    ("G", 790, 890),
    ("G#", 900, 1000),
    ("A", 1010, 1110),
    ("A#", 1120, 1220)
]

finger_tips = [8, 12]

previous_positions = {}

last_played = {}

cooldown = 0.15

while True:

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    frame = cv2.resize(
        frame,
        (screen_width, screen_height)
    )

    rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    result = hands.process(rgb)

    overlay = frame.copy()

    cv2.rectangle(
        overlay,
        (0, strike_line - 50),
        (1366, strike_line + 50),
        (0,255,255),
        -1
    )

    cv2.addWeighted(
        overlay,
        0.15,
        frame,
        0.85,
        0,
        frame
    )

    cv2.line(
        frame,
        (0, strike_line),
        (1366, strike_line),
        (0,255,255),
        4
    )

    cv2.putText(
        frame,
        "AIR PIANO STRIKE ZONE",
        (20, strike_line - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0,255,255),
        3
    )

    for note, x1, x2 in keys:

        cv2.rectangle(
            frame,
            (x1, strike_line + 70),
            (x2, strike_line + 180),
            (255,255,255),
            -1
        )

        cv2.rectangle(
            frame,
            (x1, strike_line + 70),
            (x2, strike_line + 180),
            (0,0,0),
            3
        )

        cv2.putText(
            frame,
            note,
            (x1 + 25, strike_line + 145),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.2,
            (0,0,0),
            3
        )

    if result.multi_hand_landmarks:

        for hand_index, hand_landmarks in enumerate(result.multi_hand_landmarks):

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            for tip_id in finger_tips:

                fingertip = hand_landmarks.landmark[tip_id]

                x = int(fingertip.x * screen_width)
                y = int(fingertip.y * screen_height)

                cv2.circle(
                    frame,
                    (x, y),
                    14,
                    (0,255,0),
                    -1
                )

                finger_key = f"{hand_index}_{tip_id}"

                if finger_key not in previous_positions:
                    previous_positions[finger_key] = y

                previous_y = previous_positions[finger_key]

                downward_speed = y - previous_y

                if downward_speed > 18:

                    for note, x1, x2 in keys:

                        if x1 < x < x2 and strike_line - 50 < y < strike_line + 50:

                            current_time = time.time()

                            unique_note = f"{note}_{finger_key}"

                            if unique_note not in last_played:
                                last_played[unique_note] = 0

                            if current_time - last_played[unique_note] > cooldown:

                                notes[note].play()

                                last_played[unique_note] = current_time

                            cv2.rectangle(
                                frame,
                                (x1, strike_line + 70),
                                (x2, strike_line + 180),
                                (0,255,0),
                                -1
                            )

                            cv2.rectangle(
                                frame,
                                (x1, strike_line + 70),
                                (x2, strike_line + 180),
                                (0,0,0),
                                3
                            )

                            cv2.putText(
                                frame,
                                note,
                                (x1 + 25, strike_line + 145),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1.2,
                                (0,0,0),
                                3
                            )

                previous_positions[finger_key] = y

    cv2.putText(
        frame,
        "FULLSCREEN AIR PIANO",
        (420, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.4,
        (0,255,255),
        4
    )

    cv2.imshow("Air Piano", frame)

    key = cv2.waitKey(1)

    if key == 27:
        break

cap.release()
cv2.destroyAllWindows()