"""
Hand-to-nose detection using MediaPipe Tasks API.
"""

import os
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from config import DETECTION_THRESHOLD


class NoseTouchDetector:
    """Detects when a hand is touching the nose using MediaPipe Tasks API."""

    # Hand landmark indices for fingertips
    FINGERTIP_INDICES = [4, 8, 12, 16, 20]  # thumb, index, middle, ring, pinky

    # Face landmark index for nose tip
    NOSE_TIP_INDEX = 1

    def __init__(self):
        # Get model paths
        base_dir = os.path.dirname(os.path.abspath(__file__))
        hand_model_path = os.path.join(base_dir, "models", "hand_landmarker.task")
        face_model_path = os.path.join(base_dir, "models", "face_landmarker.task")

        # Configure hand landmarker
        hand_options = vision.HandLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=hand_model_path),
            running_mode=vision.RunningMode.IMAGE,
            num_hands=2,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.hand_landmarker = vision.HandLandmarker.create_from_options(hand_options)

        # Configure face landmarker
        face_options = vision.FaceLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=face_model_path),
            running_mode=vision.RunningMode.IMAGE,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.face_landmarker = vision.FaceLandmarker.create_from_options(face_options)

        self.threshold = DETECTION_THRESHOLD

    def is_touching_nose(self, frame_rgb: np.ndarray) -> bool:
        """
        Check if any fingertip is close to the nose.

        Args:
            frame_rgb: RGB image (numpy array, uint8)

        Returns:
            True if hand is touching nose, False otherwise
        """
        # Convert numpy array to MediaPipe Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)

        # Detect hands and face
        hand_results = self.hand_landmarker.detect(mp_image)
        face_results = self.face_landmarker.detect(mp_image)

        # Need both hands and face detected
        if not hand_results.hand_landmarks:
            return False
        if not face_results.face_landmarks:
            return False

        # Get nose position from first face
        face_landmarks = face_results.face_landmarks[0]
        nose = face_landmarks[self.NOSE_TIP_INDEX]
        nose_pos = np.array([nose.x, nose.y, nose.z])

        # Check each hand
        for hand_landmarks in hand_results.hand_landmarks:
            # Check each fingertip
            for fingertip_idx in self.FINGERTIP_INDICES:
                fingertip = hand_landmarks[fingertip_idx]
                fingertip_pos = np.array([fingertip.x, fingertip.y, fingertip.z])

                # Calculate distance (normalized coordinates)
                distance = np.linalg.norm(fingertip_pos - nose_pos)

                if distance < self.threshold:
                    return True

        return False

    def close(self):
        """Release resources."""
        self.hand_landmarker.close()
        self.face_landmarker.close()
