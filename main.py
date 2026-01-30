#!/usr/bin/env python3
"""
Stop Touching - A habit-breaking app that detects nose touching and interrupts your workflow.
"""

import cv2
import time
import signal
import sys
import os
import urllib.request

# Model URLs
MODELS = {
    "hand_landmarker.task": "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",
    "face_landmarker.task": "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task",
}


def ensure_models():
    """Download model files if they don't exist."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(base_dir, "models")
    os.makedirs(models_dir, exist_ok=True)

    for filename, url in MODELS.items():
        filepath = os.path.join(models_dir, filename)
        if not os.path.exists(filepath):
            print(f"Downloading {filename}...")
            urllib.request.urlretrieve(url, filepath)
            print(f"  Downloaded to {filepath}")


from detector import NoseTouchDetector
from overlay import show_overlay
from config import (
    CAMERA_INDEX,
    CAMERA_WIDTH,
    CAMERA_HEIGHT,
    COOLDOWN_PERIOD,
    FRAME_SKIP,
    OVERLAY_DURATION,
)


class StopTouchingApp:
    """Main application class."""

    def __init__(self):
        self.detector = None
        self.cap = None
        self.running = False
        self.last_trigger_time = 0
        self.frame_count = 0

    def start(self):
        """Start the application."""
        print("Starting Stop Touching app...")
        print(f"  - Overlay duration: {OVERLAY_DURATION}s")
        print(f"  - Cooldown period: {COOLDOWN_PERIOD}s")
        print("  - Press Ctrl+C to quit")
        print()

        # Initialize detector
        print("Initializing hand/face detector...")
        self.detector = NoseTouchDetector()

        # Initialize camera
        print("Opening camera...")
        self.cap = cv2.VideoCapture(CAMERA_INDEX)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

        if not self.cap.isOpened():
            print("ERROR: Could not open camera!")
            print("Make sure you've granted camera permissions in System Settings.")
            sys.exit(1)

        print("Camera opened successfully!")
        print()
        print("Monitoring for nose touching... Keep your hands away from your face!")
        print()

        self.running = True
        self._run_loop()

    def _run_loop(self):
        """Main detection loop."""
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                print("WARNING: Failed to read frame from camera")
                time.sleep(0.1)
                continue

            self.frame_count += 1

            # Skip frames for performance
            if self.frame_count % FRAME_SKIP != 0:
                continue

            # Convert to RGB for MediaPipe
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Check for nose touching
            if self.detector.is_touching_nose(frame_rgb):
                current_time = time.time()

                # Check cooldown
                if current_time - self.last_trigger_time >= COOLDOWN_PERIOD:
                    self.last_trigger_time = current_time
                    self._trigger_overlay()

            # Small sleep to prevent CPU spinning
            time.sleep(0.01)

    def _trigger_overlay(self):
        """Trigger the black screen overlay."""
        print(f"[{time.strftime('%H:%M:%S')}] DETECTED! Nose touch detected - showing overlay...")
        show_overlay()
        print(f"[{time.strftime('%H:%M:%S')}] Overlay dismissed. Resuming monitoring...")

    def stop(self):
        """Stop the application."""
        print("\nShutting down...")
        self.running = False

        if self.cap:
            self.cap.release()

        if self.detector:
            self.detector.close()

        print("Goodbye! Keep those hands away from your nose!")


def main():
    # Ensure models are downloaded
    ensure_models()

    app = StopTouchingApp()

    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        app.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        app.start()
    except KeyboardInterrupt:
        app.stop()


if __name__ == "__main__":
    main()
