import cv2
import time
import os
from datetime import datetime

# ---------------- CONFIG ----------------
CAMERA_INDEX = 0
SAVE_FACES = True
FACE_SAVE_DIR = "detected_faces"
MIN_FACE_SIZE = (80, 80)
# ----------------------------------------


class ProfessionalFaceDetector:

    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

        if self.face_cascade.empty():
            raise IOError("Haar cascade file not loaded")

        self.cap = cv2.VideoCapture(CAMERA_INDEX)
        if not self.cap.isOpened():
            raise IOError("Cannot open webcam")

        self.prev_time = 0
        self.face_count = 0

        if SAVE_FACES:
            os.makedirs(FACE_SAVE_DIR, exist_ok=True)

        print("[INFO] Face Detector Started")

    def calculate_fps(self):
        current_time = time.time()
        fps = 1 / (current_time - self.prev_time) if self.prev_time else 0
        self.prev_time = current_time
        return int(fps)

    def detect_faces(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=7,
            minSize=MIN_FACE_SIZE
        )
        return faces

    def save_face(self, frame, x, y, w, h):
        face_img = frame[y:y+h, x:x+w]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{FACE_SAVE_DIR}/face_{timestamp}.jpg"
        cv2.imwrite(filename, face_img)

    def draw_ui(self, frame, fps, total_faces):
        cv2.putText(frame, f"FPS: {fps}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        cv2.putText(frame, f"Faces: {total_faces}", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        cv2.putText(frame, "Q: Quit | S: Save Face",
                    (20, frame.shape[0] - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    def run(self):
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("[ERROR] Frame not captured")
                break

            faces = self.detect_faces(frame)
            fps = self.calculate_fps()

            for (x, y, w, h) in faces:
                self.face_count += 1
                cv2.rectangle(frame, (x, y), (x + w, y + h),
                              (0, 255, 0), 2)
                cv2.putText(frame, "Face Detected",
                            (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8, (0, 255, 0), 2)

            self.draw_ui(frame, fps, len(faces))
            cv2.imshow("Professional Face Detector", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("[INFO] Exiting...")
                break
            elif key == ord('s') and SAVE_FACES:
                for (x, y, w, h) in faces:
                    self.save_face(frame, x, y, w, h)
                print("[INFO] Face image saved")

        self.cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    ProfessionalFaceDetector().run()
