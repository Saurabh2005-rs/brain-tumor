"""
Brain Tumor Detection - Simplified Demo
Light Flask app without heavy dependencies
"""

from flask import Flask, render_template, request, jsonify
import os
from datetime import datetime

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    """Demo prediction endpoint"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save file
    filename = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filename)
    
    # Demo prediction (no model needed)
    import random
    is_tumor = random.choice([True, False])
    confidence = round(random.uniform(0.75, 0.99) * 100, 2)
    
    return jsonify({
        'success': True,
        'is_tumor': is_tumor,
        'prediction': 'TUMOR DETECTED' if is_tumor else 'NO TUMOR',
        'confidence': confidence,
        'probability_tumor': round(confidence if is_tumor else 100 - confidence, 2),
        'probability_no_tumor': round(100 - confidence if is_tumor else confidence, 2),
        'timestamp': datetime.now().isoformat(),
        'note': '⚠️ DEMO MODE - Model not loaded'
    })

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify({
        'status': 'running',
        'app': 'Brain Tumor Detection API',
        'mode': 'DEMO (no model)',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🧠 BRAIN TUMOR DETECTION - DEMO MODE")
    print("="*60)
    print("\n✓ Server starting on http://localhost:5000")
    print("✓ Open in browser: http://localhost:5000")
    print("\n⚠️  NOTE: Running in DEMO mode (no ML model)")
    print("    For full functionality, train the model first")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
