import base64
import io
from flask import Blueprint, request, jsonify
from PIL import Image
from ai_model.predict import SignPredictor
from backend.database import init_db, get_connection

api_bp = Blueprint('api', __name__)
model = SignPredictor()
init_db()

@api_bp.route('/predict', methods=['POST'])
def predict():
    payload = request.get_json(force=True)
    image_data = payload.get('image')
    if not image_data:
        return jsonify({'error': 'No image provided'}), 400
    try:
        header, encoded = image_data.split(',', 1) if ',' in image_data else (None, image_data)
        decoded = base64.b64decode(encoded)
        image = Image.open(io.BytesIO(decoded)).convert('RGB')
        result = model.predict(image)
        if not result:
            return jsonify({'prediction': 'Unknown', 'confidence': 0})
        return jsonify(result)
    except Exception as exc:
        return jsonify({'error': str(exc)}), 500

@api_bp.route('/save', methods=['POST'])
def save():
    payload = request.get_json(force=True)
    prediction = payload.get('prediction')
    confidence = payload.get('confidence')
    if prediction is None or confidence is None:
        return jsonify({'error': 'Missing prediction or confidence'}), 400
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO history (prediction, confidence) VALUES (?, ?)',
        (prediction, float(confidence))
    )
    conn.commit()
    conn.close()
    return jsonify({'status': 'saved'})

@api_bp.route('/history', methods=['GET'])
def history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT prediction, confidence, timestamp FROM history ORDER BY id DESC LIMIT 50')
    rows = cursor.fetchall()
    conn.close()
    data = [
        {'prediction': row[0], 'confidence': int(row[1]), 'timestamp': row[2]}
        for row in rows
    ]
    return jsonify(data)
