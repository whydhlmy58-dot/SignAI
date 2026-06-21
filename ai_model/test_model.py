import os
import cv2
import numpy as np
from pathlib import Path
from predict import SignPredictor

TEST_DIR = Path(__file__).resolve().parent.parent / 'dataset'

if __name__ == '__main__':
    print('Testing SignAI model against dataset samples...')
    predictor = SignPredictor()
    labels = predictor.labels
    total = 0
    correct = 0
    for label in labels:
        label_dir = TEST_DIR / label
        if not label_dir.exists():
            continue
        for sample_path in label_dir.glob('*.jpg'):
            image = cv2.imread(str(sample_path))
            if image is None:
                continue
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            result = predictor.predict(image)
            predicted = result['prediction'].lower().replace(' ', '_')
            if predicted == label:
                correct += 1
            total += 1
    if total == 0:
        print('No test images available.')
    else:
        print(f'Test accuracy: {correct}/{total} = {correct/total*100:.2f}%')
