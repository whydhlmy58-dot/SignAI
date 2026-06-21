import os
import pickle
import numpy as np
from pathlib import Path
import cv2
import mediapipe as mp
from tensorflow.keras.models import load_model

LABELS_PKL = Path(__file__).resolve().parent / 'labels.pkl'
MODEL_PATH = Path(__file__).resolve().parent / 'model.keras'

class SignPredictor:
    def __init__(self):
        self.labels = self._load_labels()
        self.model = self._load_model()
        self.mp_hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

    def _load_labels(self):
        if not LABELS_PKL.exists():
            raise RuntimeError('Label mapping not found. Train the model first.')
        with open(LABELS_PKL, 'rb') as file:
            return pickle.load(file)

    def _load_model(self):
        if not MODEL_PATH.exists():
            raise RuntimeError('Model file not found. Train the model first.')
        return load_model(str(MODEL_PATH))

    def _extract_hand_region(self, image):
        image_rgb = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        results = self.mp_hands.process(image_rgb)
        if not results.multi_hand_landmarks:
            return None
        height, width, _ = image.shape
        x_coords = [lm.x for lm in results.multi_hand_landmarks[0].landmark]
        y_coords = [lm.y for lm in results.multi_hand_landmarks[0].landmark]
        x_min = int(max(min(x_coords) * width - 20, 0))
        y_min = int(max(min(y_coords) * height - 20, 0))
        x_max = int(min(max(x_coords) * width + 20, width))
        y_max = int(min(max(y_coords) * height + 20, height))
        return image[y_min:y_max, x_min:x_max]

    def predict(self, image):
        frame = np.array(image)
        hand_region = self._extract_hand_region(frame)
        if hand_region is None or hand_region.size == 0:
            return {'prediction': 'No hand detected', 'confidence': 0}

        hand_region = cv2.resize(hand_region, (128, 128))
        hand_region = hand_region.astype('float32') / 255.0
        hand_region = np.expand_dims(hand_region, axis=0)
        predictions = self.model.predict(hand_region)
        best_idx = np.argmax(predictions[0])
        confidence = float(predictions[0][best_idx] * 100)
        return {
            'prediction': self.labels[best_idx].replace('_', ' ').title(),
            'confidence': int(confidence)
        }
