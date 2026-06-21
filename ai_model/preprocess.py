import cv2
import numpy as np
import os
import pickle
from pathlib import Path
from tensorflow.keras.utils import to_categorical

GESTURES = [
    'hello', 'yes', 'no', 'thank_you', 'help', 'water', 'food', 'goodbye', 'please', 'sorry'
]

DATASET_DIR = Path(__file__).resolve().parent.parent / 'dataset'
PROCESSED_DIR = Path(__file__).resolve().parent / 'processed_data'
FEATURES_PATH = Path(__file__).resolve().parent / 'features.npy'
LABELS_PATH = Path(__file__).resolve().parent / 'labels.npy'
LABELS_PKL = Path(__file__).resolve().parent / 'labels.pkl'


def load_dataset():
    x_data = []
    y_data = []
    for idx, label in enumerate(GESTURES):
        label_dir = DATASET_DIR / label
        if not label_dir.exists():
            continue
        for sample_path in label_dir.glob('*.jpg'):
            image = cv2.imread(str(sample_path))
            if image is None:
                continue
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            image = cv2.resize(image, (128, 128))
            image = image.astype('float32') / 255.0
            x_data.append(image)
            y_data.append(idx)
    return np.array(x_data), np.array(y_data)


if __name__ == '__main__':
    print('Preprocessing dataset for SignAI...')
    x, y = load_dataset()
    if x.size == 0:
        raise RuntimeError('No dataset images found. Run collect_data.py first.')

    np.save(FEATURES_PATH, x)
    np.save(LABELS_PATH, y)
    with open(LABELS_PKL, 'wb') as file:
        pickle.dump(GESTURES, file)

    print(f'Saved features to {FEATURES_PATH}')
    print(f'Saved labels to {LABELS_PATH}')
    print(f'Saved labels mapping to {LABELS_PKL}')
