"""
Brain Tumor Detection - Streamlit Web Application
Alternative web interface using Streamlit
"""

import streamlit as st
import cv2
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow import keras
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="Brain Tumor Detection",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding-top: 1rem;
    }
    .stTitle {
        color: #667eea;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'model' not in st.session_state:
    st.session_state.model = None
    st.session_state.model_loaded = False

# Load model
@st.cache_resource
def load_model():
    try:
        if os.path.exists('model.h5'):
            model = keras.models.load_model('model.h5')
            return model, True
        else:
            return None, False
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None, False

# Preprocess image
def preprocess_image(image):
    """Preprocess image for prediction"""
    try:
        # Convert PIL image to OpenCV format
        if isinstance(image, Image.Image):
            img_array = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
        else:
            img_array = image
        
        # Resize to 224x224
        img_resized = cv2.resize(img_array, (224, 224))
        
        # Normalize to [0, 1]
        img_normalized = img_resized.astype('float32') / 255.0
        
        # Convert to RGB
        img_rgb = np.stack([img_normalized] * 3, axis=-1)
        
        # Add batch dimension
        img_batch = np.expand_dims(img_rgb, axis=0)
        
        return img_batch, True, "Preprocessing successful"
    except Exception as e:
        return None, False, f"Preprocessing error: {str(e)}"

# Make prediction
def predict_tumor(image_array):
    """Make prediction on preprocessed image"""
    try:
        prediction = st.session_state.model.predict(image_array, verbose=0)[0][0]
        
        is_tumor = prediction > 0.5
        confidence = max(prediction, 1 - prediction) * 100
        
        return {
            'success': True,
            'is_tumor': bool(is_tumor),
            'prediction': 'TUMOR DETECTED' if is_tumor else 'NO TUMOR',
            'confidence': round(confidence, 2),
            'probability_tumor': round(float(prediction) * 100, 2),
            'probability_no_tumor': round(float(1 - prediction) * 100, 2),
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

# Header
st.markdown("""
    <div style='text-align: center; padding: 2rem 0; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
    border-radius: 10px; color: white; margin-bottom: 2rem;'>
        <h1 style='margin: 0;'>🧠 Brain Tumor Detection</h1>
        <p style='margin: 0.5rem 0 0 0; opacity: 0.9;'>AI-Powered MRI Analysis System</p>
    </div>
""", unsafe_allow_html=True)

# Load model
st.session_state.model, st.session_state.model_loaded = load_model()

# Sidebar
with st.sidebar:
    st.header("📋 Information")
    
    st.subheader("About")
    st.info("""
    This application uses a Deep Learning CNN to detect brain tumors in MRI images.
    
    **Accuracy:** High-performance model trained on thousands of images
    **Speed:** Real-time analysis
    **Privacy:** Images are processed locally
    """)
    
    st.subheader("Model Status")
    if st.session_state.model_loaded:
        st.success("✓ Model Ready")
        st.caption(f"Model: model.h5")
    else:
        st.error("✗ Model Not Loaded")
        st.caption("Please train and save the model first")
    
    st.subheader("Instructions")
    st.markdown("""
    1. Upload a brain MRI image
    2. Click 'Analyze' button
    3. View prediction results
    4. Download report if needed
    """)
    
    st.divider()
    
    st.subheader("Supported Formats")
    st.caption("PNG, JPG, JPEG, GIF, BMP")

# Main content
if st.session_state.model_loaded:
    
    # Create columns
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📸 Upload Image")
        
        # Upload options
        upload_method = st.radio(
            "Choose upload method:",
            ["Upload File", "Take Photo"],
            horizontal=True
        )
        
        uploaded_image = None
        
        if upload_method == "Upload File":
            uploaded_file = st.file_uploader(
                "Choose an MRI image",
                type=['jpg', 'jpeg', 'png', 'gif', 'bmp'],
                help="Select a brain MRI image"
            )
            if uploaded_file:
                uploaded_image = Image.open(uploaded_file)
        else:
            uploaded_image = st.camera_input("Take a photo")
        
        if uploaded_image:
            st.image(uploaded_image, caption="Uploaded Image", use_column_width=True)
            
            if st.button("🔍 Analyze Image", type="primary", use_container_width=True):
                with st.spinner("Analyzing image..."):
                    # Preprocess
                    img_array, success, msg = preprocess_image(uploaded_image)
                    
                    if success:
                        # Predict
                        result = predict_tumor(img_array)
                        
                        if result['success']:
                            # Store result for display
                            st.session_state.result = result
                        else:
                            st.error(f"Prediction error: {result['error']}")
                    else:
                        st.error(f"Preprocessing error: {msg}")
    
    with col2:
        st.subheader("📊 Results")
        
        if 'result' in st.session_state:
            result = st.session_state.result
            
            # Determine color based on prediction
            if result['is_tumor']:
                color = "#FF6B6B"
                text_color = "red"
                icon = "⚠️"
            else:
                color = "#4ECDC4"
                text_color = "green"
                icon = "✓"
            
            # Display prediction
            st.markdown(f"""
                <div style='background: {color}; color: white; padding: 20px; 
                border-radius: 10px; text-align: center; margin-bottom: 20px;'>
                    <h2 style='margin: 0;'>{icon} {result['prediction']}</h2>
                    <h1 style='margin: 10px 0 0 0; font-size: 2.5em;'>{result['confidence']}%</h1>
                    <p style='margin: 10px 0 0 0; opacity: 0.9;'>Confidence Level</p>
                </div>
            """, unsafe_allow_html=True)
            
            # Metrics
            m1, m2 = st.columns(2)
            m1.metric("Tumor Probability", f"{result['probability_tumor']}%", 
                     delta=None if result['probability_tumor'] < 50 else "+", 
                     delta_color="inverse")
            m2.metric("No Tumor Probability", f"{result['probability_no_tumor']}%",
                     delta=None if result['probability_no_tumor'] < 50 else "+")
            
            # Detailed info
            with st.expander("📋 Detailed Results"):
                st.json({
                    'Prediction': result['prediction'],
                    'Confidence': f"{result['confidence']}%",
                    'Tumor Probability': f"{result['probability_tumor']}%",
                    'No Tumor Probability': f"{result['probability_no_tumor']}%",
                    'Timestamp': result['timestamp']
                })
            
            # Download results
            col_a, col_b = st.columns(2)
            with col_a:
                report_text = f"""
BRAIN TUMOR DETECTION REPORT
{'='*50}
Prediction: {result['prediction']}
Confidence: {result['confidence']}%
Tumor Probability: {result['probability_tumor']}%
No Tumor Probability: {result['probability_no_tumor']}%
Timestamp: {result['timestamp']}
{'='*50}
Generated by: Brain Tumor Detection AI System
                """
                st.download_button(
                    label="📄 Download Report",
                    data=report_text,
                    file_name=f"tumor_detection_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
    
    # Statistics section
    st.divider()
    
    st.subheader("📈 Model Information")
    
    info_col1, info_col2, info_col3 = st.columns(3)
    
    with info_col1:
        st.metric("Model Type", "Deep Learning CNN")
    
    with info_col2:
        st.metric("Input Size", "224x224x3")
    
    with info_col3:
        try:
            params = st.session_state.model.count_params()
            st.metric("Total Parameters", f"{params/1e6:.1f}M")
        except:
            st.metric("Total Parameters", "N/A")

else:
    # Model not loaded message
    st.error("""
    ⚠️ **Model Not Loaded**
    
    The machine learning model is not available. Please:
    
    1. **Train the model** using the Jupyter notebook: `brain_tumor_detection.ipynb`
    2. **Save the model** as `model.h5` in the project root
    3. **Restart** this application
    
    """)
    
    st.info("""
    **Quick Start:**
    - Follow the notebook guide to train the CNN model
    - Ensure the model is saved as `model.h5`
    - Then return here to use the application
    """)
