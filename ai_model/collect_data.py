import cv2
import os
from pathlib import Path

GESTURES = [
    'hello', 'yes', 'no', 'thank_you', 'help', 'water', 'food', 'goodbye', 'please', 'sorry'
]
DATASET_DIR = Path(__file__).resolve().parent.parent / 'dataset'

if __name__ == '__main__':
    print('SignAI Data Collection Script')
    print('Press the number key corresponding to the gesture class to record frames.')
    print('1=hello 2=yes 3=no 4=thank_you 5=help 6=water 7=food 8=goodbye 9=please 0=sorry')
    print('Press q to quit.')

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError('Cannot open webcam')

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        overlay = frame.copy()
        cv2.putText(overlay, 'Collecting gesture images for SignAI', (16, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(overlay, 'Press class key or q to quit', (16, 62), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

        for idx, label in enumerate(GESTURES, start=1):
            cv2.putText(overlay, f'{idx} - {label}', (16, 100 + idx * 26), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 120, 120), 1)

        cv2.imshow('SignAI Collect Data', overlay)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break
        if key in [ord(str(i)) for i in range(10)]:
            label_key = int(chr(key))
            if label_key == 0:
                label = GESTURES[-1]
            else:
                label = GESTURES[label_key - 1]
            label_dir = DATASET_DIR / label
            label_dir.mkdir(parents=True, exist_ok=True)
            count = len(list(label_dir.glob('*.jpg')))
            frame_path = label_dir / f'{count + 1:03d}.jpg'
            cv2.imwrite(str(frame_path), frame)
            print(f'Saved {frame_path}')

    cap.release()
    cv2.destroyAllWindows()
