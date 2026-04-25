"""
Image Processing Utilities for Brain Tumor Detection
"""

import cv2
import numpy as np
from PIL import Image
import os


class ImageProcessor:
    """Utility class for image preprocessing"""
    
    IMG_SIZE = 224
    
    @staticmethod
    def load_image(image_path):
        """
        Load image from file
        
        Args:
            image_path: Path to image file
            
        Returns:
            numpy array of image data or None if error
        """
        try:
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return None
            return img
        except Exception as e:
            print(f"Error loading image: {e}")
            return None
    
    @staticmethod
    def resize_image(img, size=IMG_SIZE):
        """
        Resize image to specified size
        
        Args:
            img: Input image (numpy array)
            size: Target size (default 224)
            
        Returns:
            Resized image
        """
        try:
            resized = cv2.resize(img, (size, size))
            return resized
        except Exception as e:
            print(f"Error resizing image: {e}")
            return None
    
    @staticmethod
    def normalize_image(img):
        """
        Normalize image pixel values to [0, 1]
        
        Args:
            img: Input image (numpy array)
            
        Returns:
            Normalized image
        """
        try:
            normalized = img.astype('float32') / 255.0
            return normalized
        except Exception as e:
            print(f"Error normalizing image: {e}")
            return None
    
    @staticmethod
    def convert_to_rgb(img):
        """
        Convert grayscale image to RGB by repeating channels
        
        Args:
            img: Grayscale image (numpy array)
            
        Returns:
            RGB image (numpy array with 3 channels)
        """
        try:
            rgb_img = np.stack([img] * 3, axis=-1)
            return rgb_img
        except Exception as e:
            print(f"Error converting to RGB: {e}")
            return None
    
    @staticmethod
    def preprocess(image_path):
        """
        Complete preprocessing pipeline
        
        Args:
            image_path: Path to image file
            
        Returns:
            Preprocessed image ready for model, error message if failed
        """
        try:
            # Load image
            img = ImageProcessor.load_image(image_path)
            if img is None:
                return None, "Error: Could not load image"
            
            # Resize
            img = ImageProcessor.resize_image(img)
            if img is None:
                return None, "Error: Could not resize image"
            
            # Normalize
            img = ImageProcessor.normalize_image(img)
            if img is None:
                return None, "Error: Could not normalize image"
            
            # Convert to RGB
            img = ImageProcessor.convert_to_rgb(img)
            if img is None:
                return None, "Error: Could not convert to RGB"
            
            # Add batch dimension
            img = np.expand_dims(img, axis=0)
            
            return img, "Success"
        
        except Exception as e:
            return None, f"Error during preprocessing: {str(e)}"
    
    @staticmethod
    def get_image_info(image_path):
        """
        Get information about image
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with image information
        """
        try:
            img = cv2.imread(image_path)
            if img is None:
                return None
            
            height, width, channels = img.shape
            file_size = os.path.getsize(image_path) / (1024 * 1024)
            
            return {
                'width': width,
                'height': height,
                'channels': channels,
                'size_mb': round(file_size, 2)
            }
        except Exception as e:
            print(f"Error getting image info: {e}")
            return None


class ModelUtils:
    """Utility class for model operations"""
    
    @staticmethod
    def format_prediction(prediction_prob, threshold=0.5):
        """
        Format raw prediction to readable output
        
        Args:
            prediction_prob: Raw probability from model (0-1)
            threshold: Classification threshold
            
        Returns:
            Dictionary with formatted prediction
        """
        is_tumor = prediction_prob > threshold
        confidence = max(prediction_prob, 1 - prediction_prob) * 100
        
        return {
            'is_tumor': bool(is_tumor),
            'prediction': 'TUMOR DETECTED' if is_tumor else 'NO TUMOR',
            'confidence': round(confidence, 2),
            'probability_tumor': round(float(prediction_prob) * 100, 2),
            'probability_no_tumor': round(float(1 - prediction_prob) * 100, 2),
            'threshold': threshold
        }
    
    @staticmethod
    def get_model_summary(model):
        """
        Get model summary information
        
        Args:
            model: Keras model object
            
        Returns:
            Dictionary with model information
        """
        try:
            return {
                'model_type': type(model).__name__,
                'total_params': int(model.count_params()),
                'trainable_params': int(np.sum([np.prod(w.shape) for w in model.trainable_weights])),
                'input_shape': list(model.input_shape),
                'output_shape': list(model.output_shape),
                'layers': len(model.layers)
            }
        except Exception as e:
            print(f"Error getting model summary: {e}")
            return None
