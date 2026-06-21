const apiBase = 'http://127.0.0.1:5000';
let videoStream;
let autoTranslateInterval;
let isSpeechEnabled = true;

const cameraFeed = document.getElementById('cameraFeed');
const captureCanvas = document.getElementById('captureCanvas');
const predictionText = document.getElementById('predictionText');
const confidenceText = document.getElementById('confidenceText');
const startCameraBtn = document.getElementById('startCameraBtn');
const captureBtn = document.getElementById('captureBtn');
const autoBtn = document.getElementById('autoBtn');
const speechToggle = document.getElementById('speechToggle');
const historyBody = document.getElementById('historyBody');

async function openCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
        videoStream = stream;
        cameraFeed.srcObject = stream;
        cameraFeed.play();
    } catch (error) {
        console.error('Camera error:', error);
        alert('Unable to access webcam. Please allow camera permissions.');
    }
}

function captureFrame() {
    const context = captureCanvas.getContext('2d');
    captureCanvas.width = cameraFeed.videoWidth || 640;
    captureCanvas.height = cameraFeed.videoHeight || 480;
    context.drawImage(cameraFeed, 0, 0, captureCanvas.width, captureCanvas.height);
    return captureCanvas.toDataURL('image/jpeg', 0.8);
}

async function sendPrediction(imageData) {
    try {
        const response = await fetch(`${apiBase}/predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image: imageData })
        });
        return await response.json();
    } catch (error) {
        console.error('Prediction request failed:', error);
        return { prediction: 'Error', confidence: 0 };
    }
}

async function handleTranslate() {
    if (!cameraFeed.srcObject) {
        await openCamera();
    }
    if (!cameraFeed.videoWidth) {
        await new Promise(resolve => setTimeout(resolve, 250));
    }
    const imageData = captureFrame();
    predictionText.textContent = 'Analyzing gesture...';
    const result = await sendPrediction(imageData);
    predictionText.textContent = result.prediction || 'Unknown';
    confidenceText.textContent = `${result.confidence || 0}%`;
    if (isSpeechEnabled && result.prediction && result.prediction !== 'Unknown') {
        speakText(result.prediction);
    }
    if (result.prediction && result.prediction !== 'Error') {
        await saveHistory(result.prediction, result.confidence || 0);
    }
}

async function saveHistory(prediction, confidence) {
    try {
        await fetch(`${apiBase}/save`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prediction, confidence })
        });
    } catch (error) {
        console.error('Save history failed:', error);
    }
}

function speakText(text) {
    if (!window.speechSynthesis) {
        return;
    }
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1;
    utterance.pitch = 1;
    utterance.volume = 1;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
}

async function loadHistory() {
    if (!historyBody) return;
    historyBody.innerHTML = '<tr><td colspan="3">Loading history...</td></tr>';
    try {
        const response = await fetch(`${apiBase}/history`);
        const data = await response.json();
        if (!Array.isArray(data) || data.length === 0) {
            historyBody.innerHTML = '<tr><td colspan="3">No translations recorded yet.</td></tr>';
            return;
        }
        historyBody.innerHTML = data.map(record => `
            <tr>
                <td>${new Date(record.timestamp).toLocaleString()}</td>
                <td>${record.prediction}</td>
                <td>${record.confidence}%</td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Load history error:', error);
        historyBody.innerHTML = '<tr><td colspan="3">Unable to load history.</td></tr>';
    }
}

function toggleAutoTranslate() {
    if (autoTranslateInterval) {
        clearInterval(autoTranslateInterval);
        autoTranslateInterval = null;
        autoBtn.textContent = 'Auto Translate';
        return;
    }
    autoBtn.textContent = 'Stop Auto';
    autoTranslateInterval = setInterval(handleTranslate, 4000);
}

if (startCameraBtn) {
    startCameraBtn.addEventListener('click', openCamera);
}
if (captureBtn) {
    captureBtn.addEventListener('click', handleTranslate);
}
if (autoBtn) {
    autoBtn.addEventListener('click', toggleAutoTranslate);
}
if (speechToggle) {
    speechToggle.addEventListener('change', event => {
        isSpeechEnabled = event.target.checked;
    });
}

if (window.location.pathname.endsWith('history.html')) {
    loadHistory();
}

window.addEventListener('beforeunload', () => {
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
    }
    if (autoTranslateInterval) {
        clearInterval(autoTranslateInterval);
    }
});
