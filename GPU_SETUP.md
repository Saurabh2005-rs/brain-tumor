# 🖥️ GPU Setup Guide for Brain Tumor Detection

## ✅ Quick Check - Is GPU Working?

Run this to check your GPU status:
```bash
python gpu_config.py
```

---

## 🚀 Setup GPU (Windows with NVIDIA GPU)

### Option 1: **Automatic Setup** (Recommended)
```bash
pip install tensorflow[and-cuda]
```

This installs:
- TensorFlow with GPU support
- CUDA 12.1
- cuDNN (automatically)

### Option 2: **Manual Setup** (If Option 1 doesn't work)

#### Step 1: Install NVIDIA CUDA Toolkit
- Visit: https://developer.nvidia.com/cuda-downloads
- Download CUDA 12.1 for Windows
- Run installer and follow prompts
- **Important:** Remember the installation path (usually C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1)

#### Step 2: Install cuDNN
- Download from: https://developer.nvidia.com/cudnn
- Extract to: `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1`
- Copy files from bin, include, lib folders

#### Step 3: Set Environment Variables
```bash
# Add to System Environment Variables:
CUDA_HOME = C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1
PATH = %CUDA_HOME%\bin;%PATH%
```

#### Step 4: Install TensorFlow with GPU
```bash
pip install tensorflow[and-cuda] --upgrade
```

#### Step 5: Verify Installation
```python
import tensorflow as tf
print("GPUs:", tf.config.list_physical_devices('GPU'))
```

---

## ⚙️ Optimize for Your GPU

### For NVIDIA GPUs with Different VRAM:

**Less than 4GB VRAM:**
```python
# In your training code
tf.config.experimental.set_memory_growth(gpu, True)
```

**4GB - 8GB VRAM:**
```python
BATCH_SIZE = 32
EPOCHS = 50
```

**8GB+ VRAM (Recommended for this project):**
```python
BATCH_SIZE = 64  # Increase for faster training
EPOCHS = 100
```

---

## 🧪 Test GPU with Simple Script

Create `test_gpu.py`:
```python
import tensorflow as tf
import gpu_config

print("Testing GPU Setup...")
print(f"TensorFlow Version: {tf.__version__}")
gpu_config.print_gpu_status()

# Test computation on GPU
with tf.device('/GPU:0'):
    a = tf.random.normal((1000, 1000))
    b = tf.random.normal((1000, 1000))
    c = tf.matmul(a, b)
    print(f"✅ GPU Computation Successful!")
    print(f"Result shape: {c.shape}")
```

Run it:
```bash
python test_gpu.py
```

---

## 🔧 Troubleshooting

### **Problem: "No GPU detected"**
- **Solution 1:** Reinstall with `pip install tensorflow[and-cuda] --upgrade`
- **Solution 2:** Check NVIDIA drivers: https://www.nvidia.com/Download/driverDetails.aspx
- **Solution 3:** Verify CUDA path in environment variables

### **Problem: "CUDA not found"**
- **Solution:** Download CUDA from https://developer.nvidia.com/cuda-downloads
- Ensure cuDNN is installed in CUDA folder

### **Problem: "Out of Memory (OOM)"**
This is fixed in code with:
```python
gpus = tf.config.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
```

### **Problem: "Using CPU instead of GPU"**
- Run `python gpu_config.py` to diagnose
- Most likely missing CUDA or cuDNN
- Try: `pip uninstall tensorflow && pip install tensorflow[and-cuda]`

---

## 🚀 Launch App with GPU

Once GPU is set up, just run normally:
```bash
python run.py
```

The app will automatically detect and use GPU! You'll see:
```
✅ Found 1 GPU(s)
   ✓ /physical_device:GPU:0 - Memory growth enabled
✅ GPU is accessible and working!
```

---

## 📊 Monitor GPU Usage During Training

**Command Prompt (Windows):**
```bash
nvidia-smi -l 1
```

This shows:
- GPU Memory Usage
- GPU Utilization %
- Temperature
- Power Draw

---

## 💡 Tips for Best Performance

1. **Use GPU for Inference:** Already enabled in web app
2. **Batch Process:** Process multiple images at once for better GPU utilization
3. **Monitor Memory:** Keep eye on `nvidia-smi` during training
4. **Mixed Precision:** For large models, enables faster training
5. **XLA Compilation:** Optimizes GPU execution

---

## ✨ You're Ready!

Once setup, your brain tumor detection model will train **5-10x faster** on GPU! 🚀

For questions, run: `python gpu_config.py`
