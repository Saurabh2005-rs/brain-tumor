#!/usr/bin/env python3
"""
Main startup script for Brain Tumor Classification App
Handles model creation, dependency checks, app launch, and GPU configuration
"""

import sys
import os
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.8+"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def check_gpu_setup():
    """Check GPU availability and configuration"""
    print("\n🖥️  Checking GPU Configuration...")
    try:
        import gpu_config
        gpu_config.print_gpu_status()
        return True
    except Exception as e:
        print(f"⚠️  GPU check failed: {e}")
        print("   Falling back to CPU mode\n")
        return False

def install_dependencies():
    """Install required packages"""
    print("\n📦 Checking dependencies...")
    try:
        subprocess.check_call([
            sys.executable, '-m', 'pip', 'install', 
            '-r', 'requirements.txt', '--quiet'
        ])
        print("✓ All dependencies installed")
    except subprocess.CalledProcessError:
        print("⚠ Some dependencies may not have been installed")

def create_model_if_needed():
    """Create model if it doesn't exist"""
    print("\n🧠 Checking model...")
    if not os.path.exists('model.h5'):
        print("Creating model structure...")
        try:
            subprocess.check_call([sys.executable, 'create_model.py'])
        except Exception as e:
            print(f"❌ Error creating model: {e}")
            sys.exit(1)
    else:
        print("✓ Model found")

def check_folders():
    """Create necessary folders"""
    folders = ['uploads', 'logs', 'model', 'static/heatmaps', 'static/reports']
    for folder in folders:
        Path(folder).mkdir(parents=True, exist_ok=True)
    print("✓ Folders verified/created")

def show_menu():
    """Show startup menu"""
    print("\n" + "=" * 70)
    print("🧠 BRAIN TUMOR CLASSIFICATION SYSTEM")
    print("=" * 70)
    print("\nSelect an option:")
    print("1. Run Web Application (Recommended)")
    print("2. Train Model (Requires dataset)")
    print("3. Run Demo Mode")
    print("4. View API Documentation")
    print("5. Exit")
    print("\n" + "=" * 70)

def run_webapp():
    """Run Flask web application"""
    print("\n🚀 Starting web application...")
    print("Opening: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("-" * 70)
    
    try:
        subprocess.call([sys.executable, 'app.py'])
    except KeyboardInterrupt:
        print("\n✓ Application stopped")

def run_training():
    """Run model training"""
    print("\n📚 Starting model training...")
    print("-" * 70)
    
    if not os.path.exists('data/brain_tumor_dataset/Training'):
        print("❌ Dataset not found at expected location")
        print("\nTo download the dataset:")
        print("1. Go to: https://www.kaggle.com/datasets/sartajbhuvaji/brain-tumor-classification-mri")
        print("2. Download the dataset")
        print("3. Extract to: data/brain_tumor_dataset/")
        return
    
    try:
        subprocess.call([sys.executable, 'train_model.py'])
    except KeyboardInterrupt:
        print("\n✓ Training stopped")

def show_api_docs():
    """Show API documentation"""
    print("\n" + "=" * 70)
    print("📚 API DOCUMENTATION")
    print("=" * 70)
    print("""
Base URL: http://localhost:5000/api

ENDPOINTS:
==========

1. Health Check
   GET /health
   
2. Get Status
   GET /status
   Response: Model status, accuracy, version
   
3. Predict (Main Endpoint)
   POST /predict
   Body: multipart/form-data with 'file'
   Response: prediction, confidence, all_predictions
   
4. Get Prediction History
   GET /history?limit=10
   Response: Recent predictions
   
5. Generate Report
   POST /report
   Body: {result, filepath}
   Response: PDF file
   
6. Generate Heatmap
   POST /heatmap
   Body: {filepath}
   Response: Heatmap image URL

For full details, visit: http://localhost:5000/api/docs
""")
    print("=" * 70)

def main():
    """Main menu loop"""
    check_python_version()
    check_gpu_setup()
    install_dependencies()
    create_model_if_needed()
    check_folders()
    
    while True:
        show_menu()
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            run_webapp()
        elif choice == '2':
            run_training()
        elif choice == '3':
            print("\n✓ Running in demo mode...")
            os.environ['DEMO_MODE'] = '1'
            run_webapp()
        elif choice == '4':
            show_api_docs()
        elif choice == '5':
            print("\n✓ Exiting... Goodbye!")
            sys.exit(0)
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Application terminated by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
