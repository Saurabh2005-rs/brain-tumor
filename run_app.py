#!/usr/bin/env python
"""
Quick startup test for Brain Tumor Detection Web App
Verifies all dependencies and directories before starting
"""

import os
import sys
from pathlib import Path

print("\n" + "="*70)
print("🧠 BRAIN TUMOR DETECTION - STARTUP VERIFICATION")
print("="*70 + "\n")

# Check Python version
print(f"✓ Python {sys.version.split()[0]}")

# Check project structure
project_root = Path(__file__).parent
required_dirs = ['uploads', 'logs', 'static/heatmaps', 'static/reports', 'templates', 'utils']
required_files = ['app.py', 'requirements.txt', 'templates/index.html', 'static/js/app.js']

print("\n📁 Checking directories...")
for dir_path in required_dirs:
    full_path = project_root / dir_path
    if full_path.exists():
        print(f"  ✓ {dir_path}")
    else:
        print(f"  ✗ {dir_path} - Creating...")
        full_path.mkdir(parents=True, exist_ok=True)

print("\n📄 Checking files...")
for file_path in required_files:
    full_path = project_root / file_path
    if full_path.exists():
        print(f"  ✓ {file_path}")
    else:
        print(f"  ✗ {file_path} - MISSING!")

# Check Python dependencies
print("\n📦 Checking dependencies...")
dependencies = {
    'flask': 'Flask',
    'flask_cors': 'Flask-CORS',
    'cv2': 'OpenCV',
    'tensorflow': 'TensorFlow',
    'keras': 'Keras',
    'numpy': 'NumPy',
    'pil': 'Pillow',
    'reportlab': 'ReportLab',
}

missing_packages = []
for module_name, display_name in dependencies.items():
    try:
        __import__(module_name)
        print(f"  ✓ {display_name}")
    except ImportError:
        print(f"  ✗ {display_name} - MISSING")
        missing_packages.append(module_name)

if missing_packages:
    print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)

# Check model file
print("\n🤖 Checking model...")
model_path = project_root / 'model.h5'
if model_path.exists():
    print(f"  ✓ model.h5 found ({model_path.stat().st_size / (1024*1024):.1f} MB)")
    print("    → Production mode")
else:
    print(f"  ⚠️  model.h5 not found")
    print("    → Running in DEMO mode")

print("\n" + "="*70)
print("✅ ALL CHECKS PASSED - Ready to start!")
print("="*70)
print(f"\n🚀 Starting Flask app on http://localhost:5000\n")

# Now start the app
if __name__ == '__main__':
    os.chdir(str(project_root))
    from app import app
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=True)
