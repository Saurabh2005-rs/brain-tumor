# Configuration for Brain Tumor Classification Application

# Application Settings
DEBUG = True
PORT = 5000
HOST = '0.0.0.0'

# Model Settings
MODEL_PATH = 'model.h5'
IMG_SIZE = 224
NUM_CLASSES = 3
CLASS_NAMES = {
    0: 'Benign',
    1: 'Malignant', 
    2: 'Pituitary'
}

# File Upload Settings
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16 MB
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
UPLOAD_FOLDER = 'uploads'

# Directories
LOGS_FOLDER = 'logs'
HEATMAP_FOLDER = 'static/heatmaps'
REPORTS_FOLDER = 'static/reports'
DATA_FOLDER = 'data'

# Training Settings
BATCH_SIZE = 32
EPOCHS = 50
LEARNING_RATE = 0.001
FINE_TUNE_LEARNING_RATE = 0.0001
EARLY_STOPPING_PATIENCE = 5

# Model Accuracy Target
TARGET_ACCURACY = 0.90  # 90%

# Feature Flags
ENABLE_GRADCAM = True
ENABLE_PDF_REPORTS = True
ENABLE_HISTORY = True
DEMO_MODE = False

# API Configuration 
API_VERSION = '2.0'
API_TIMEOUT = 300  # 5 minutes

# Database/History
MAX_HISTORY_SIZE = 100
HISTORY_FILE = f'{LOGS_FOLDER}/predictions.json'

print("✓ Configuration loaded successfully")
