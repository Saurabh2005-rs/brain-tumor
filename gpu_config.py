"""
GPU Configuration Module
Automatically detects and configures CUDA/GPU for TensorFlow
"""

import os
import sys

def setup_gpu():
    """Configure TensorFlow to use GPU"""
    try:
        import tensorflow as tf
        from tensorflow.python.client import device_lib
    except ImportError:
        print("⚠️  TensorFlow not installed yet!")
        print("\n🔧 Install TensorFlow with GPU support:")
        print("   pip install tensorflow[and-cuda] --upgrade")
        print("\nThis will install:")
        print("   • TensorFlow 2.16")
        print("   • CUDA 12.1 support")
        print("   • cuDNN library")
        return False
    
    try:
        # Enable GPU memory growth (prevents OOM errors)
        gpus = tf.config.list_physical_devices('GPU')
        
        if not gpus:
            print("⚠️  No GPU detected. Using CPU.")
            print("\n🔧 To use GPU, install:")
            print("   1. NVIDIA CUDA Toolkit (https://developer.nvidia.com/cuda-downloads)")
            print("   2. cuDNN (https://developer.nvidia.com/cudnn)")
            print("   3. pip install tensorflow[and-cuda]")
            return False
        
        print(f"✅ Found {len(gpus)} GPU(s)")
        
        for gpu in gpus:
            try:
                tf.config.experimental.set_memory_growth(gpu, True)
                print(f"   ✓ {gpu.name} - Memory growth enabled")
            except RuntimeError as e:
                print(f"   ⚠️  {e}")
        
        # Get GPU details
        print("\n📊 GPU Details:")
        devices = device_lib.list_local_devices()
        for device in devices:
            if device.device_type == 'GPU':
                print(f"   Device: {device.name}")
                print(f"   Type: {device.device_type}")
                print(f"   Memory: {device.memory_limit / 1e9:.2f} GB")
        
        # Verify GPU is available to TensorFlow
        with tf.device('/GPU:0'):
            test_tensor = tf.constant([[1.0, 2.0], [3.0, 4.0]])
            print(f"\n✅ GPU is accessible and working!")
            print(f"   Test tensor device: {test_tensor.device}")
        
        return True
    
    except Exception as e:
        print(f"⚠️  GPU setup error: {e}")
        print("   Falling back to CPU")
        return False

def check_gpu_availability():
    """Check if GPU is available"""
    try:
        import tensorflow as tf
        gpus = tf.config.list_physical_devices('GPU')
        return len(gpus) > 0
    except:
        return False

def get_device_strategy():
    """Get strategy for distributed training"""
    try:
        import tensorflow as tf
        gpus = tf.config.list_physical_devices('GPU')
        if len(gpus) > 1:
            strategy = tf.distribute.MirroredStrategy()
            print(f"✅ Using MirroredStrategy for {len(gpus)} GPUs")
            return strategy
        elif len(gpus) == 1:
            print("✅ Using single GPU")
            return None
        else:
            print("⚠️  No GPU available, using CPU")
            return None
    except Exception as e:
        print(f"Setup error: {e}")
        return None

def print_gpu_status():
    """Print comprehensive GPU status"""
    try:
        import tensorflow as tf
    except ImportError:
        print("\n⚠️  TensorFlow not installed. Install with:")
        print("   pip install tensorflow[and-cuda] --upgrade")
        return
    
    print("\n" + "=" * 70)
    print("🖥️  GPU/DEVICE STATUS")
    print("=" * 70)
    
    print(f"\nTensorFlow Version: {tf.__version__}")
    print(f"GPU Available: {check_gpu_availability()}")
    
    gpus = tf.config.list_physical_devices('GPU')
    print(f"Number of GPUs: {len(gpus)}")
    
    if gpus:
        for i, gpu in enumerate(gpus):
            print(f"\nGPU {i}:")
            print(f"  Name: {gpu.name}")
            print(f"  Type: {gpu.device_type}")
    else:
        print("\n⚠️  No GPUs detected. See GPU_SETUP.md for installation help.")
    
    print("\nAll Available Devices:")
    try:
        from tensorflow.python.client import device_lib
        for device in device_lib.list_local_devices():
            print(f"  - {device.name} ({device.device_type})")
    except:
        pass
    
    print("\n" + "=" * 70 + "\n")

if __name__ == '__main__':
    print_gpu_status()
    setup_gpu()
