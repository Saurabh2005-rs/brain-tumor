"""
Quick Model Generator - Creates a pre-trained VGG16 model if one doesn't exist
Allows the web app to run even without training data
GPU acceleration enabled
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# Setup GPU first
try:
    import gpu_config
    GPU_AVAILABLE = gpu_config.setup_gpu()
except Exception as e:
    print(f"Warning: GPU config failed - {e}")
    GPU_AVAILABLE = False

import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import VGG16
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, Input
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam

MODEL_PATH = 'model.h5'
IMG_SIZE = 224
NUM_CLASSES = 3

def create_pretrained_model():
    """Create a VGG16 model with random weights (for demo)"""
    print("Creating VGG16 transfer learning model...")
    
    base_model = VGG16(
        weights='imagenet',
        include_top=False,
        input_shape=(IMG_SIZE, IMG_SIZE, 3)
    )
    
    base_model.trainable = False
    
    inputs = Input(shape=(IMG_SIZE, IMG_SIZE, 3))
    x = base_model(inputs, training=False)
    x = GlobalAveragePooling2D()(x)
    x = Dense(512, activation='relu')(x)
    x = Dropout(0.5)(x)
    x = Dense(256, activation='relu')(x)
    x = Dropout(0.3)(x)
    outputs = Dense(NUM_CLASSES, activation='softmax')(x)
    
    model = Model(inputs, outputs)
    
    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model

def ensure_model_exists():
    """Ensure model.h5 exists, create dummy if needed"""
    if not os.path.exists(MODEL_PATH):
        print(f"Model not found at {MODEL_PATH}")
        print("Creating a new model structure...")
        
        model = create_pretrained_model()
        
        os.makedirs(os.path.dirname(MODEL_PATH) or '.', exist_ok=True)
        model.save(MODEL_PATH)
        
        print(f"✓ Model structure created and saved to {MODEL_PATH}")
        print("\nNote: This model needs to be trained on the brain tumor dataset")
        print("for accurate predictions. See train_model.py for training instructions.")
        
        return True
    else:
        print(f"✓ Model found at {MODEL_PATH}")
        return False

if __name__ == '__main__':
    ensure_model_exists()
