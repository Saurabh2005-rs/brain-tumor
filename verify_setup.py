#!/usr/bin/env python3
"""
Setup Verification Script
Checks if all requirements are met and system is properly configured
"""

import sys
import os
import subprocess
from pathlib import Path

def print_header(text):
    print("\n" + "=" * 70)
    print(f"🧠 {text}")
    print("=" * 70)

def print_status(status, message):
    symbol = "✓" if status else "✗"
    color = "\033[92m" if status else "\033[91m"
    reset = "\033[0m"
    print(f"{color}{symbol}{reset} {message}")

def check_python_version():
    """Check Python version"""
    print_header("Python Version Check")
    
    version = sys.version_info
    status = version >= (3, 8)
    print_status(status, f"Python {version.major}.{version.minor}.{version.micro}")
    
    if not status:
        print("\n⚠️  Python 3.8+ is required!")
        print("   Download from: https://www.python.org/")
    
    return status

def check_required_packages():
    """Check if required packages are installed"""
    print_header("Required Packages Check")
    
    required = [
        'flask',
        'tensorflow',
        'keras',
        'numpy',
        'PIL',
        'cv2',
        'sklearn',
        'pandas'
    ]
    
    all_present = True
    for package in required:
        try:
            __import__(package)
            print_status(True, f"{package}")
        except ImportError:
            print_status(False, f"{package}")
            all_present = False
    
    if not all_present:
        print("\n💡 Run: pip install -r requirements.txt")
    
    return all_present

def check_directory_structure():
    """Check if all necessary directories exist"""
    print_header("Directory Structure Check")
    
    required_dirs = [
        'templates',
        'static',
        'static/css',
        'static/js',
        'uploads',
        'logs',
        'utils',
        'data'
    ]
    
    all_present = True
    for directory in required_dirs:
        exists = os.path.exists(directory)
        print_status(exists, f"Directory: {directory}")
        if not exists:
            all_present = False
    
    return all_present

def check_required_files():
    """Check if all necessary files exist"""
    print_header("Required Files Check")
    
    required_files = {
        'app.py': 'Main Flask application',
        'run.py': 'Application launcher',
        'train_model.py': 'Model training script',
        'create_model.py': 'Model creation script',
        'config.py': 'Configuration file',
        'requirements.txt': 'Python dependencies',
        'templates/index.html': 'Web interface',
        'static/css/style.css': 'Styling',
        'static/js/app.js': 'Frontend logic',
        'utils/pdf_generator.py': 'PDF generation',
        'utils/gradcam.py': 'Grad-CAM heatmap',
    }
    
    all_present = True
    for file_path, description in required_files.items():
        exists = os.path.exists(file_path)
        print_status(exists, f"{file_path} - {description}")
        if not exists:
            all_present = False
    
    return all_present

def check_model_exists():
    """Check if trained model exists"""
    print_header("Model Status Check")
    
    model_exists = os.path.exists('model.h5')
    print_status(model_exists, f"Model file: model.h5")
    
    if not model_exists:
        print("\n💡 Create model: python create_model.py")
        print("💡 Or train model: python train_model.py")
    
    return model_exists

def check_dataset_exists():
    """Check if dataset is available"""
    print_header("Dataset Status Check")
    
    data_exists = os.path.exists('data/brain_tumor_dataset/Training')
    print_status(data_exists, "Dataset: data/brain_tumor_dataset/Training")
    
    if not data_exists:
        print("\n💡 Download from: https://www.kaggle.com/datasets/sartajbhuvaji/brain-tumor-classification-mri")
        print("💡 Extract to: data/brain_tumor_dataset/")
    
    return data_exists

def check_ports():
    """Check if required ports are available"""
    print_header("Port Availability Check")
    
    import socket
    
    port = 5000
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', port))
    available = result != 0
    
    status_text = "Available" if available else "In use (may need to close other apps)"
    print_status(available, f"Port {port}: {status_text}")
    
    sock.close()
    return available

def run_diagnostics():
    """Run all diagnostic checks"""
    print_header("System Diagnostics")
    
    checks = {
        'Python Version': check_python_version(),
        'Required Packages': check_required_packages(),
        'Directory Structure': check_directory_structure(),
        'Required Files': check_required_files(),
        'Model File': check_model_exists(),
        'Dataset': check_dataset_exists(),
        'Port Availability': check_ports(),
    }
    
    print_header("Diagnostic Summary")
    
    for check_name, status in checks.items():
        print_status(status, check_name)
    
    all_passed = all(checks.values())
    
    if all_passed:
        print("\n✨ All checks passed! System is ready.")
        print("\n🚀 Ready to run: python run.py")
    else:
        print("\n⚠️  Some checks failed. See above for details.")
    
    return all_passed

def create_missing_directories():
    """Create missing directories"""
    required_dirs = [
        'templates',
        'static',
        'static/css',
        'static/js',
        'uploads',
        'logs',
        'utils',
        'data',
        'model'
    ]
    
    for directory in required_dirs:
        Path(directory).mkdir(parents=True, exist_ok=True)

def main():
    """Main diagnostic function"""
    try:
        print("\n")
        print("╔" + "=" * 68 + "╗")
        print("║" + " " * 15 + "BRAIN TUMOR CLASSIFICATION SYSTEM" + " " * 20 + "║")
        print("║" + " " * 22 + "Setup Verification Utility" + " " * 21 + "║")
        print("╚" + "=" * 68 + "╝")
        
        # Create missing directories
        create_missing_directories()
        
        # Run diagnostics
        all_passed = run_diagnostics()
        
        # Additional recommendations
        print_header("Recommendations")
        
        print("\n📚 Documentation Files:")
        print("  • GET_STARTED.md - Quick start guide (5 minutes)")
        print("  • COMPLETE_GUIDE.md - Full documentation")
        print("  • QUICK_START.md - Quick setup")
        
        print("\n🚀 Next Steps:")
        print("  1. Read: GET_STARTED.md")
        print("  2. Run: python run.py")
        print("  3. Open: http://localhost:5000")
        
        print("\n📊 For Best Results:")
        print("  • Download dataset from Kaggle (see links in docs)")
        print("  • Train model with: python train_model.py")
        print("  • Expected accuracy: 90-94%")
        
        print("\n" + "=" * 70)
        
        return 0 if all_passed else 1
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
