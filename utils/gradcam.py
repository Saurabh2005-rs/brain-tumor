"""
Grad-CAM (Gradient-weighted Class Activation Mapping) for model interpretability
Helps visualize which parts of the image the model uses for prediction
"""

import numpy as np
import cv2
import os
from datetime import datetime

try:
    import tensorflow as tf
    from tensorflow import keras
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    tf = None
    keras = None

class GradCAM:
    """Generate Grad-CAM heatmap from CNN predictions"""
    
    def __init__(self, model, layer_name=None):
        """
        Args:
            model: Keras model
            layer_name: Name of the convolutional layer to visualize (last conv layer by default)
        """
        self.model = model
        
        # If no layer specified, use the last convolutional layer
        if layer_name is None:
            for layer in reversed(model.layers):
                if len(layer.output_shape) == 4:  # Conv layer
                    layer_name = layer.name
                    break
        
        self.layer_name = layer_name
        self.grad_model = keras.models.Model(
            [model.inputs], 
            [model.get_layer(layer_name).output, model.output]
        )
    
    def generate(self, img_array, predicted_class=None):
        """
        Generate Grad-CAM heatmap for input image
        
        Args:
            img_array: Input image array (224, 224, 3)
            predicted_class: Class index for which to generate CAM (0 or 1 for binary)
        
        Returns:
            heatmap: Grad-CAM heatmap (224, 224)
        """
        with tf.GradientTape() as tape:
            conv_outputs, predictions = self.grad_model(img_array)
            
            if predicted_class is None:
                predicted_class = tf.argmax(predictions[0])
            
            class_channel = predictions[:, predicted_class]
        
        # Compute gradients
        grads = tape.gradient(class_channel, conv_outputs)
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        
        conv_outputs = conv_outputs[0]
        heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)
        
        # Normalize heatmap
        heatmap = tf.maximum(heatmap, 0) / tf.math.reduce_max(heatmap)
        heatmap = heatmap.numpy()
        
        return heatmap


def create_heatmap_image(original_image, heatmap, output_path=None):
    """
    Overlay Grad-CAM heatmap on original image
    
    Args:
        original_image: Original image path or numpy array
        heatmap: Grad-CAM heatmap (HxW)
        output_path: Where to save the heatmap image
    
    Returns:
        Saved image path or numpy array
    """
    # Load original image if path provided
    if isinstance(original_image, str):
        img = cv2.imread(original_image)
        if img is None:
            raise ValueError(f"Cannot read image: {original_image}")
    else:
        img = original_image
    
    # Resize heatmap to match image
    (h, w) = img.shape[:2]
    heatmap_resized = cv2.resize(heatmap, (w, h))
    
    # Normalize heatmap to 0-255
    heatmap_resized = np.uint8(255 * heatmap_resized)
    
    # Apply colormap
    heatmap_color = cv2.applyColorMap(heatmap_resized, cv2.COLORMAP_JET)
    
    # Overlay on original image
    if len(img.shape) == 2:  # Grayscale to RGB
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    
    superimposed_img = cv2.addWeighted(img, 0.6, heatmap_color, 0.4, 0)
    
    # Save if path provided
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cv2.imwrite(output_path, superimposed_img)
    
    return superimposed_img, output_path


def generate_gradcam_heatmap(model, image_array, original_image_path, output_dir='static/heatmaps'):
    """
    Complete pipeline: generate and save Grad-CAM heatmap
    
    Args:
        model: Trained model
        image_array: Preprocessed image array (1, 224, 224, 3)
        original_image_path: Path to original image for overlay
        output_dir: Directory to save heatmap
    
    Returns:
        dict with heatmap_path and heatmap file info
    """
    try:
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate Grad-CAM
        gradcam = GradCAM(model)
        heatmap = gradcam.generate(image_array)
        
        # Create overlay image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        heatmap_filename = f"gradcam_{timestamp}.jpg"
        heatmap_path = os.path.join(output_dir, heatmap_filename)
        
        superimposed_img, saved_path = create_heatmap_image(
            original_image_path, 
            heatmap, 
            heatmap_path
        )
        
        return {
            'status': 'success',
            'heatmap_path': heatmap_path,
            'heatmap_url': f"/{heatmap_path}",
            'filename': heatmap_filename
        }
    
    except Exception as e:
        return {
            'status': 'error',
            'message': str(e)
        }
