"""
Brain Tumor Detection - Enhanced Flask Web Application
Features: Modern UI, prediction history, logging, API docs, PDF reports
GPU acceleration enabled
"""

# ⚡ GPU CONFIGURATION (MUST BE FIRST)
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Reduce TensorFlow logging

try:
    import gpu_config
    GPU_AVAILABLE = gpu_config.setup_gpu()
except Exception as e:
    print(f"Warning: GPU config failed - {e}")
    GPU_AVAILABLE = False

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import json
import numpy as np
from PIL import Image
from datetime import datetime
from werkzeug.utils import secure_filename
import logging
from pathlib import Path
import io

# Import new utility modules for advanced features
try:
    from utils.gradcam import generate_gradcam_heatmap
    GRADCAM_AVAILABLE = True
except (ImportError, AttributeError) as e:
    GRADCAM_AVAILABLE = False
    print(f"Warning: Grad-CAM not available - {e}")

try:
    from utils.pdf_generator import generate_pdf_report
    PDF_GEN_AVAILABLE = True
except (ImportError, AttributeError) as e:
    PDF_GEN_AVAILABLE = False
    print(f"Warning: PDF generation not available - {e}")

# Try to import cv2 and tensorflow
try:
    import cv2
    CV2_AVAILABLE = True
except (ImportError, AttributeError) as e:
    CV2_AVAILABLE = False
    print(f"Warning: OpenCV not available - {e}")

try:
    from tensorflow import keras
    TF_AVAILABLE = True
except ImportError as e:
    TF_AVAILABLE = False
    print(f"Warning: TensorFlow not available - {e}")

# Try to import reportlab for PDF generation
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# ============================================================================
# CONFIGURATION
# ============================================================================

app = Flask(__name__)
CORS(app)

# File upload configuration
UPLOAD_FOLDER = 'uploads'
LOGS_FOLDER = 'logs'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16 MB
IMG_SIZE = 224

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(LOGS_FOLDER, exist_ok=True)
os.makedirs('static/heatmaps', exist_ok=True)
os.makedirs('static/reports', exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# ============================================================================
# LOGGING SETUP
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOGS_FOLDER}/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Prediction history file
HISTORY_FILE = f'{LOGS_FOLDER}/predictions.json'

# ============================================================================
# GLOBAL MODEL STATE
# ============================================================================

class ModelManager:
    """Manages model loading and caching"""
    def __init__(self):
        self.model = None
        self.model_loaded = False
        self.load_model()
    
    def load_model(self):
        """Load model once at startup"""
        try:
            if not TF_AVAILABLE:
                logger.warning("[WARNING] TensorFlow not available. Running in DEMO mode.")
                self.model_loaded = False
                return
            
            # Log GPU status
            logger.info(f"[GPU] Mode: {'ENABLED' if GPU_AVAILABLE else 'DISABLED (Using CPU)'}")
            
            model_path = 'model.h5'
            if os.path.exists(model_path):
                self.model = keras.models.load_model(model_path)
                self.model_loaded = True
                logger.info("[SUCCESS] Model loaded successfully!")
                logger.info(f"[GPU] Model will use GPU for inference: {GPU_AVAILABLE}")
            else:
                logger.warning("[WARNING] Model file not found. Running in DEMO mode.")
                self.model_loaded = False
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model_loaded = False

model_manager = ModelManager()


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_prediction_to_history(result):
    """Save prediction result to history file"""
    try:
        history = []
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, 'r') as f:
                history = json.load(f)
        
        # Keep only last 50 predictions
        history.append(result)
        history = history[-50:]
        
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
        
        logger.info(f"Prediction saved to history: {result.get('prediction')}")
    except Exception as e:
        logger.error(f"Error saving to history: {e}")

def get_prediction_history(limit=5):
    """Get recent prediction history"""
    try:
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, 'r') as f:
                history = json.load(f)
                return history[-limit:]
        return []
    except Exception as e:
        logger.error(f"Error reading history: {e}")
        return []

def preprocess_image(image_path):
    """Preprocess image for model prediction"""
    try:
        if CV2_AVAILABLE:
            # Use OpenCV if available
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return None, False, "Invalid image file"
            
            # Resize to 224x224
            img_resized = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
            
            # Normalize to [0, 1]
            img_normalized = img_resized.astype('float32') / 255.0
            
            # Convert to RGB
            img_rgb = np.stack([img_normalized] * 3, axis=-1)
        else:
            # Use PIL as fallback
            img = Image.open(image_path).convert('L')  # Convert to grayscale
            img_resized = img.resize((IMG_SIZE, IMG_SIZE))
            img_array = np.array(img_resized).astype('float32') / 255.0
            img_rgb = np.stack([img_array] * 3, axis=-1)
        
        # Add batch dimension
        img_batch = np.expand_dims(img_rgb, axis=0)
        
        return img_batch, True, "Preprocessing successful"
    except Exception as e:
        return None, False, f"Preprocessing error: {str(e)}"

def predict_tumor(image_array):
    """Make prediction on preprocessed image - supports both binary and multi-class"""
    try:
        if not model_manager.model_loaded:
            # Demo mode - random prediction for multi-class
            import random
            classes = ['No Tumor', 'Glioma', 'Meningioma', 'Pituitary']
            predicted_idx = random.randint(0, 3)
            confidence_scores = np.random.dirichlet(np.ones(4))
            demo_mode = True
        else:
            predictions = model_manager.model.predict(image_array, verbose=0)[0]
            predicted_idx = np.argmax(predictions)
            confidence_scores = predictions
            demo_mode = False
        
        # Map predictions to class names
        class_names = ['No Tumor', 'Glioma', 'Meningioma', 'Pituitary']
        tumor_type = class_names[predicted_idx]
        confidence = float(confidence_scores[predicted_idx]) * 100
        
        # Check if tumor detected
        is_tumor = tumor_type != 'No Tumor'
        
        # Build result
        result = {
            'success': True,
            'is_tumor': bool(is_tumor),
            'tumor_type': tumor_type,
            'prediction': 'TUMOR DETECTED' if is_tumor else 'NO TUMOR',
            'confidence': round(confidence, 2),
            'all_predictions': {
                class_names[i]: round(float(confidence_scores[i]) * 100, 2)
                for i in range(len(class_names))
            },
            'timestamp': datetime.now().isoformat(),
            'demo_mode': demo_mode
        }
        
        return result
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        return {
            'success': False,
            'error': str(e)
        }

# ============================================================================
# ROUTES - WEB INTERFACE
# ============================================================================

@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')

# ============================================================================
# ROUTES - API ENDPOINTS
# ============================================================================

@app.route('/api/status', methods=['GET'])
def api_status():
    """Get application status"""
    return jsonify({
        'status': 'running',
        'app': 'Brain Tumor Detection API',
        'version': '2.0',
        'model_loaded': model_manager.model_loaded,
        'mode': 'Production' if model_manager.model_loaded else 'DEMO',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """Predict tumor from uploaded image"""
    try:
        # Validate file
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only PNG, JPG, JPEG allowed'}), 400
        
        # Save file
        filename = secure_filename(f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        logger.info(f"File saved: {filepath}")
        
        # Preprocess image
        img_array, success, msg = preprocess_image(filepath)
        if not success:
            os.remove(filepath)
            return jsonify({'error': msg}), 400
        
        # Make prediction
        result = predict_tumor(img_array)
        
        if not result['success']:
            os.remove(filepath)
            return jsonify(result), 500
        
        # Add metadata
        result['filename'] = filename
        result['filepath'] = filepath
        result['patient_name'] = request.form.get('patient_name', '')
        result['patient_age'] = request.form.get('patient_age', '')
        
        # Save to history
        save_prediction_to_history(result)
        
        logger.info(f"Prediction: {result['prediction']} (Confidence: {result['confidence']}%)")
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Prediction API error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/heatmap', methods=['POST'])
def api_heatmap():
    """Generate Grad-CAM heatmap for prediction"""
    try:
        if not CV2_AVAILABLE:
            return jsonify({'error': 'OpenCV not available'}), 400
        
        data = request.get_json()
        filepath = data.get('filepath')
        
        if not filepath or not os.path.exists(filepath):
            return jsonify({'error': 'Image file not found'}), 400
        
        # Preprocess image
        img_array, success, msg = preprocess_image(filepath)
        if not success:
            return jsonify({'error': msg}), 400
        
        # Generate heatmap
        heatmap_result = generate_gradcam_heatmap(
            model_manager.model if model_manager.model_loaded else None,
            img_array,
            filepath,
            output_dir='static/heatmaps'
        )
        
        logger.info(f"Heatmap generated: {heatmap_result}")
        return jsonify(heatmap_result), 200 if heatmap_result['status'] == 'success' else 500
    
    except Exception as e:
        logger.error(f"Heatmap API error: {e}")
        return jsonify({'error': str(e), 'status': 'error'}), 500

@app.route('/api/report', methods=['POST'])
def api_report():
    """Generate and download enhanced PDF report with heatmap"""
    try:
        if not PDF_GEN_AVAILABLE or not PDF_AVAILABLE:
            return jsonify({'error': 'PDF generation is not available on this server'}), 503

        data = {}

        if request.is_json:
            data = request.get_json(silent=True) or {}
        elif request.form:
            data = request.form.to_dict(flat=True)
        else:
            raw = request.get_data(as_text=True)
            if raw:
                try:
                    data = json.loads(raw) or {}
                except Exception:
                    data = {}

        if isinstance(data, dict) and 'result' in data and isinstance(data['result'], str):
            try:
                data['result'] = json.loads(data['result'])
            except Exception:
                pass

        result = data.get('result') if isinstance(data, dict) else None
        image_path = data.get('filepath')
        heatmap_path = data.get('heatmap_path')
        patient_name = data.get('patient_name')
        patient_age = data.get('patient_age')

        if not result:
            return jsonify({'error': 'No result provided'}), 400

        if patient_name:
            result['patient_name'] = patient_name
        if patient_age:
            result['patient_age'] = patient_age

        # Generate PDF
        pdf_result = generate_pdf_report(
            prediction_result=result,
            image_path=image_path,
            heatmap_path=heatmap_path,
            output_path=None
        )

        if not pdf_result:
            return jsonify({'error': 'Failed to generate PDF'}), 500

        logger.info("PDF report generated successfully")

        return send_file(
            pdf_result,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
    except Exception as e:
        logger.error(f"Report API error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def api_history():
    """Get prediction history"""
    try:
        limit = request.args.get('limit', 5, type=int)
        history = get_prediction_history(limit)
        return jsonify({
            'success': True,
            'history': history,
            'count': len(history)
        }), 200
    except Exception as e:
        logger.error(f"History API error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/clear-history', methods=['DELETE'])
def api_clear_history():
    """Clear prediction history"""
    try:
        if os.path.exists(HISTORY_FILE):
            os.remove(HISTORY_FILE)
        
        # Optionally clear uploads folder
        for file in os.listdir(UPLOAD_FOLDER):
            file_path = os.path.join(UPLOAD_FOLDER, file)
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
            except:
                pass
        
        logger.info("History and uploads cleared")
        return jsonify({'success': True, 'message': 'History cleared'}), 200
    
    except Exception as e:
        logger.error(f"Clear history error: {e}")
        return jsonify({'error': str(e)}), 500

# ============================================================================
# ROUTES - API DOCUMENTATION
# ============================================================================

@app.route('/api/docs', methods=['GET'])
def api_docs():
    """API Documentation"""
    docs = {
        'title': 'Brain Tumor Detection API v2.0',
        'description': 'AI-powered medical image analysis API',
        'base_url': 'http://localhost:5000/api',
        'endpoints': [
            {
                'name': 'Status',
                'method': 'GET',
                'path': '/status',
                'description': 'Get application status and model info',
                'response': {
                    'status': 'running',
                    'model_loaded': True,
                    'mode': 'Production'
                }
            },
            {
                'name': 'Predict',
                'method': 'POST',
                'path': '/predict',
                'description': 'Submit image for tumor detection',
                'parameters': {
                    'file': 'Image file (PNG, JPG, JPEG)'
                },
                'response': {
                    'success': True,
                    'prediction': 'TUMOR DETECTED or NO TUMOR',
                    'confidence': 95.5,
                    'probability_tumor': 95.5,
                    'probability_no_tumor': 4.5
                }
            },
            {
                'name': 'History',
                'method': 'GET',
                'path': '/history?limit=5',
                'description': 'Get recent predictions',
                'parameters': {
                    'limit': 'Number of records (default: 5)'
                }
            },
            {
                'name': 'Generate Report',
                'method': 'POST',
                'path': '/report',
                'description': 'Generate PDF report for prediction',
                'body': {
                    'result': 'Prediction result object',
                    'filepath': 'Path to uploaded image'
                }
            },
            {
                'name': 'Clear History',
                'method': 'DELETE',
                'path': '/clear-history',
                'description': 'Clear all prediction history'
            }
        ]
    }
    return jsonify(docs), 200

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🧠 BRAIN TUMOR DETECTION - ENHANCED WEB APP v2.0")
    print("="*70)
    print(f"\n✓ Server starting on http://localhost:5000")
    print(f"✓ Open browser: http://localhost:5000")
    print(f"✓ API Docs: http://localhost:5000/api/docs")
    print(f"\n📊 Model Status: {'✓ LOADED' if model_manager.model_loaded else '⚠ DEMO MODE'}")
    print(f"📁 Upload folder: {os.path.abspath(UPLOAD_FOLDER)}")
    print(f"📝 Logs folder: {os.path.abspath(LOGS_FOLDER)}")
    print("="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
