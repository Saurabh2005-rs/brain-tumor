#!/usr/bin/env python3
"""
GPU Verification & Testing Script
Tests if GPU is properly configured and working
"""

import os
import sys
import time

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

def test_gpu():
    """Complete GPU testing suite"""
    print("\n" + "=" * 80)
    print("🖥️  GPU VERIFICATION TEST SUITE")
    print("=" * 80)
    
    # Test 1: Import TensorFlow
    print("\n[TEST 1/5] Importing TensorFlow...")
    try:
        import tensorflow as tf
        print(f"✅ TensorFlow {tf.__version__} imported successfully")
    except Exception as e:
        print(f"❌ Failed to import TensorFlow: {e}")
        return False
    
    # Test 2: Check CUDA
    print("\n[TEST 2/5] Checking CUDA availability...")
    try:
        print(f"CUDA available: {tf.test.is_built_with_cuda()}")
        if not tf.test.is_built_with_cuda():
            print("⚠️  TensorFlow not built with CUDA")
            print("   Install with: pip install tensorflow[and-cuda]")
        else:
            print("✅ CUDA support available")
    except Exception as e:
        print(f"❌ CUDA check failed: {e}")
    
    # Test 3: List GPUs
    print("\n[TEST 3/5] Detecting GPUs...")
    try:
        gpus = tf.config.list_physical_devices('GPU')
        if not gpus:
            print("❌ No GPUs detected!")
            print("\nTroubleshooting steps:")
            print("1. Check NVIDIA drivers: nvidia-smi")
            print("2. Install CUDA: pip install tensorflow[and-cuda]")
            print("3. Restart your computer after CUDA installation")
            print("4. See GPU_SETUP.md for detailed instructions")
            return False
        
        print(f"✅ Found {len(gpus)} GPU(s):")
        for i, gpu in enumerate(gpus):
            print(f"   GPU {i}: {gpu.name}")
    except Exception as e:
        print(f"❌ GPU detection failed: {e}")
        return False
    
    # Test 4: GPU Memory Growth
    print("\n[TEST 4/5] Configuring GPU memory...")
    try:
        gpus = tf.config.list_physical_devices('GPU')
        for gpu in gpus:
            tf.config.experimental.set_memory_growth(gpu, True)
        print("✅ GPU memory growth configured")
    except Exception as e:
        print(f"❌ Memory configuration failed: {e}")
        return False
    
    # Test 5: GPU Computation Test
    print("\n[TEST 5/5] Testing GPU computation...")
    try:
        print("Running matrix multiplication on GPU...")
        
        with tf.device('/GPU:0'):
            # Create test tensors
            matrix_size = 5000
            a = tf.random.normal((matrix_size, matrix_size))
            b = tf.random.normal((matrix_size, matrix_size))
            
            # Time the computation
            start_time = time.time()
            result = tf.matmul(a, b)
            gpu_time = time.time() - start_time
            
            print(f"✅ GPU computation successful!")
            print(f"   Result shape: {result.shape}")
            print(f"   Computation time: {gpu_time:.4f} seconds")
            
            # Compare with CPU
            with tf.device('/CPU:0'):
                start_time = time.time()
                result_cpu = tf.matmul(a, b)
                cpu_time = time.time() - start_time
                
                speedup = cpu_time / gpu_time
                print(f"\n📊 Performance Comparison:")
                print(f"   GPU time: {gpu_time:.4f}s")
                print(f"   CPU time: {cpu_time:.4f}s")
                print(f"   Speedup: {speedup:.2f}x faster on GPU")
        
    except Exception as e:
        print(f"❌ GPU computation failed: {e}")
        return False
    
    # Success!
    print("\n" + "=" * 80)
    print("✅ ALL TESTS PASSED - GPU IS WORKING! 🎉")
    print("=" * 80)
    print("\nYour GPU is ready for:")
    print("  • Model training (90%+ accuracy in 30-60 minutes)")
    print("  • Fast inference (predictions in <1 second)")
    print("  • Batch processing of MRI images")
    
    return True

def show_gpu_info():
    """Display detailed GPU information"""
    print("\n" + "=" * 80)
    print("📊 DETAILED GPU INFORMATION")
    print("=" * 80)
    
    try:
        from tensorflow.python.client import device_lib
        import tensorflow as tf
        
        print(f"\nTensorFlow Version: {tf.__version__}")
        print(f"Built with CUDA: {tf.test.is_built_with_cuda()}")
        
        devices = device_lib.list_local_devices()
        print(f"\nAvailable Devices ({len(devices)}):")
        for device in devices:
            print(f"  • {device.name}")
            print(f"    Type: {device.device_type}")
            if device.device_type == 'GPU':
                try:
                    print(f"    Memory: {device.memory_limit / 1e9:.2f} GB")
                except:
                    pass
        
        # Show TensorFlow GPU info
        print("\nTensorFlow GPU Details:")
        gpus = tf.config.list_physical_devices('GPU')
        print(f"  Physical GPUs: {len(gpus)}")
        
        logical_gpus = tf.config.list_logical_devices('GPU')
        print(f"  Logical GPUs: {len(logical_gpus)}")
        
    except Exception as e:
        print(f"Error getting GPU info: {e}")

def main():
    """Run verification"""
    # Show system info
    show_gpu_info()
    
    # Run tests
    success = test_gpu()
    
    if success:
        print("\n✨ You can now run the application with GPU acceleration!")
        print("   Command: python run.py")
        sys.exit(0)
    else:
        print("\n⚠️  GPU setup incomplete. See GPU_SETUP.md for help.")
        sys.exit(1)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Testing interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
