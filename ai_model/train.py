import os
import numpy as np
from pathlib import Path
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping
from preprocess import load_dataset, LABELS_PKL
import pickle

MODEL_PATH = Path(__file__).resolve().parent / 'model.keras'

if __name__ == '__main__':
    print('Training SignAI gesture model...')
    x, y = load_dataset()
    if x.size == 0:
        raise RuntimeError('No training data found. Run preprocess.py first.')

    num_classes = len(pickle.load(open(LABELS_PKL, 'rb')))
    y_categorical = np.eye(num_classes)[y]

    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=(128, 128, 3)),
        BatchNormalization(),
        MaxPooling2D((2, 2)),
        Dropout(0.2),
        Conv2D(64, (3, 3), activation='relu'),
        BatchNormalization(),
        MaxPooling2D((2, 2)),
        Dropout(0.25),
        Conv2D(128, (3, 3), activation='relu'),
        BatchNormalization(),
        MaxPooling2D((2, 2)),
        Dropout(0.3),
        Flatten(),
        Dense(128, activation='relu'),
        Dropout(0.4),
        Dense(num_classes, activation='softmax')
    ])

    model.compile(optimizer=Adam(learning_rate=0.0005), loss='categorical_crossentropy', metrics=['accuracy'])

    callbacks = [
        EarlyStopping(monitor='val_loss', patience=8, restore_best_weights=True),
        ModelCheckpoint(str(MODEL_PATH), save_best_only=True, monitor='val_loss')
    ]

    history = model.fit(
        x, y_categorical,
        validation_split=0.2,
        epochs=40,
        batch_size=16,
        callbacks=callbacks
    )

    print('Training complete. Model saved to', MODEL_PATH)
