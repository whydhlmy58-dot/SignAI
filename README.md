# SignAI

SignAI is a full-stack AI web application for real-time sign language recognition and translation.
It uses a Flask backend, MediaPipe hand landmark extraction, TensorFlow gesture classification, and a cyberpunk-inspired frontend.

## Project Structure

- `frontend/`
  - `index.html` — Home page
  - `camera.html` — Live camera translation page
  - `history.html` — Translation history view
  - `learn.html` — Gesture learning page
  - `about.html` — Project and team information
  - `style.css` — Shared styling
  - `script.js` — Browser-side camera capture and API logic
- `backend/`
  - `app.py` — Flask server startup
  - `routes.py` — API endpoints for predict, save, and history
  - `database.py` — SQLite initialization and connection helper
  - `requirements.txt` — Python dependency list
- `ai_model/`
  - `collect_data.py` — Webcam data collection script
  - `preprocess.py` — Prepare images and labels for model training
  - `train.py` — Train the TensorFlow gesture classifier
  - `predict.py` — Load model and perform predictions using MediaPipe
  - `test_model.py` — Run quick accuracy test on dataset samples
  - `labels.pkl` — Gesture label mapping (generated after preprocessing)
  - `model.keras` — Trained model file (generated after training)
- `dataset/` — Gesture folders for each class
- `database/signai.db` — SQLite database file (created automatically)

## Installation

1. Install Python 3.11 or later.
2. Open a terminal in the project root: `c:\Users\org\Desktop\SignAI`
3. Create and activate a virtual environment:
   - `python -m venv venv`
   - `venv\Scripts\activate`
4. Install dependencies:
   - `pip install -r requirements.txt`

## Collect Dataset Images

1. Run the collection script:
   - `python ai_model\collect_data.py`
2. Press the number keys to capture images for each gesture:
   - `1` = hello
   - `2` = yes
   - `3` = no
   - `4` = thank_you
   - `5` = help
   - `6` = water
   - `7` = food
   - `8` = goodbye
   - `9` = please
   - `0` = sorry
3. Save 50+ samples per gesture for best performance.
4. Press `q` to exit.

## Train The Model

1. Preprocess the collected dataset:
   - `python ai_model\preprocess.py`
2. Train the model:
   - `python ai_model\train.py`
3. The trained model will be saved to `ai_model/model.keras`.

## Run The Flask Backend

1. Activate your virtual environment.
2. Start the server:
   - `python backend\app.py`
3. Flask will launch at `http://127.0.0.1:5000`

## Run The Website

Open the frontend pages directly in your browser using file paths or serve them from Flask at:

- `http://127.0.0.1:5000/index.html`
- `http://127.0.0.1:5000/camera.html`
- `http://127.0.0.1:5000/history.html`
- `http://127.0.0.1:5000/learn.html`
- `http://127.0.0.1:5000/about.html`

## Test Predictions

1. Open `camera.html`.
2. Click `Open Camera`.
3. Perform a gesture and click `Capture & Translate`.
4. The prediction and confidence will display.
5. Optionally enable `Auto Translate` for continuous inference.

## Add New Gestures

1. Add a new folder under `dataset/` with the new gesture name.
2. Update `GESTURES` in `ai_model/collect_data.py`, `preprocess.py`, and `test_model.py`.
3. Collect training images for the new gesture.
4. Re-run preprocessing and training.

## Troubleshooting

- If the camera does not open, ensure browser permissions are granted.
- If Flask cannot start, confirm Python is installed and dependencies are installed in the active environment.
- If you see `Model file not found`, run `python ai_model\train.py` after preprocessing.
- If predictions are always `No hand detected`, ensure your hand is visible and well-lit in the camera frame.
- For CORS issues, verify Flask is running on `http://127.0.0.1:5000` and the browser is loading from the same origin.

## Notes

- The frontend sends captured frames to `/predict` using a base64 JPEG payload.
- Backend uses MediaPipe to locate the hand region before classification.
- SQLite stores prediction history for retrieval in the history page.
