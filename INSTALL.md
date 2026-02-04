# 💻 Installation Guide

Quick installation instructions untuk Screenshot to Social Post Generator Optimizer.

---

## ⚡ Quick Install (3 Steps)

### 1. Extract Project
```bash
# Extract ZIP atau navigate ke folder
cd screenshot-optimizer
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Application
```bash
streamlit run app.py
```

**Done!** App akan otomatis buka di `http://localhost:8501`

---

## 📋 Detailed Installation

### Prerequisites

**Required:**
- Python 3.8 or higher
- pip (Python package manager)

**Recommended:**
- Virtual environment (venv/conda)
- 4GB RAM
- Modern browser (Chrome, Firefox, Safari, Edge)

**Check Python Version:**
```bash
python --version
# Should output: Python 3.8.x or higher
```

---

## 🔧 Installation Methods

### Method 1: Basic Install (Recommended)

```bash
# Navigate to project directory
cd screenshot-optimizer

# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run app.py
```

---

### Method 2: Virtual Environment (Best Practice)

**Using venv:**
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run app.py
```

**Using conda:**
```bash
# Create environment
conda create -n screenshot-optimizer python=3.10

# Activate
conda activate screenshot-optimizer

# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run app.py
```

---

### Method 3: Development Install

For development atau testing:

```bash
# Install in editable mode
pip install -e .

# With dev dependencies
pip install -e ".[dev]"

# Run app
streamlit run app.py
```

---

## 🐍 Dependencies Explained

```txt
streamlit>=1.32.0          # Web framework
numpy>=1.24.3              # Numerical computations
pandas>=2.0.3              # Data manipulation
matplotlib>=3.7.2          # Visualizations
Pillow>=10.0.0             # Image processing
opencv-python>=4.8.0.76    # Computer vision
scikit-learn>=1.3.0        # Machine learning
openpyxl>=3.1.2           # Excel export
```

**Total Download Size:** ~200-300MB (termasuk dependencies)

---

## 🔍 Verification

### Test Installation

```bash
# Check if Streamlit installed
streamlit --version

# Should output: Streamlit, version 1.32.0 or higher
```

### Test App Launch

```bash
# Run app
streamlit run app.py

# Check console for:
# "You can now view your Streamlit app in your browser."
# "Local URL: http://localhost:8501"
```

### Test in Browser

1. Buka `http://localhost:8501`
2. Verify halaman load dengan header "Screenshot to Social Post Optimizer"
3. Try upload sample image
4. If successful, installation complete! ✅

---

## 🚨 Troubleshooting

### Common Issues

#### Issue 1: Python not found
```
'python' is not recognized as an internal or external command
```

**Solution:**
- Install Python dari python.org
- Add Python to PATH
- Atau gunakan `python3` instead of `python`

---

#### Issue 2: pip not found
```
'pip' is not recognized as an internal or external command
```

**Solution:**
```bash
# Windows
python -m pip install --upgrade pip

# macOS/Linux
python3 -m pip install --upgrade pip
```

---

#### Issue 3: opencv-python install fails
```
ERROR: Could not build wheels for opencv-python
```

**Solution:**
```bash
# Try headless version
pip uninstall opencv-python
pip install opencv-python-headless
```

---

#### Issue 4: Permission denied
```
PermissionError: [Errno 13] Permission denied
```

**Solution:**
```bash
# Use --user flag
pip install --user -r requirements.txt

# Or use sudo (Linux/macOS)
sudo pip install -r requirements.txt
```

---

#### Issue 5: Port 8501 already in use
```
OSError: [Errno 98] Address already in use
```

**Solution:**
```bash
# Use different port
streamlit run app.py --server.port 8502

# Or kill existing process
# Windows
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# Linux/macOS
lsof -ti:8501 | xargs kill -9
```

---

#### Issue 6: Module not found after install
```
ModuleNotFoundError: No module named 'streamlit'
```

**Solution:**
```bash
# Verify correct Python environment
which python  # Linux/macOS
where python  # Windows

# Reinstall in correct environment
pip install -r requirements.txt
```

---

## 🌐 Network Configuration

### Firewall Settings

If app tidak accessible dari browser:

**Windows:**
1. Windows Defender Firewall
2. Allow Python through firewall
3. Allow port 8501

**macOS:**
1. System Preferences → Security & Privacy
2. Firewall Options
3. Allow Python connections

**Linux:**
```bash
# UFW (Ubuntu)
sudo ufw allow 8501/tcp
sudo ufw reload
```

---

### Remote Access (Optional)

To access dari device lain di network:

```bash
streamlit run app.py --server.address 0.0.0.0
```

Then access via: `http://YOUR_LOCAL_IP:8501`

**Find your local IP:**
```bash
# Windows
ipconfig

# macOS/Linux
ifconfig
# or
ip addr show
```

---

## 🐳 Docker Installation (Alternative)

If you prefer Docker:

### Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
```

### Build & Run
```bash
# Build image
docker build -t screenshot-optimizer .

# Run container
docker run -p 8501:8501 screenshot-optimizer

# Access at http://localhost:8501
```

---

## 🔄 Update Instructions

To update app to newer version:

```bash
# Pull latest code
git pull origin main

# Update dependencies
pip install --upgrade -r requirements.txt

# Restart app
streamlit run app.py
```

---

## 🗑️ Uninstall

To completely remove:

```bash
# Deactivate virtual environment (if using)
deactivate

# Remove virtual environment
rm -rf venv/  # Linux/macOS
rmdir /s venv  # Windows

# Or remove individual packages
pip uninstall -r requirements.txt -y

# Delete project folder
cd ..
rm -rf screenshot-optimizer/
```

---

## ✅ Post-Installation Checklist

After successful installation:

- [ ] App runs without errors
- [ ] Web interface loads properly
- [ ] Can upload images
- [ ] Can generate optimized posts
- [ ] Can download results
- [ ] All tabs functional (Upload, Analytics, Batch)

If all checked, you're ready to use the app! 🎉

---

## 📞 Installation Help

**Need help?**

**Email:** aryhharyanto@proton.me
**Subject:** `[Installation Help] Your Issue`

**Include:**
- Operating System (Windows/macOS/Linux)
- Python version
- Error message (copy-paste)
- Steps already tried

**Response time:** 1-3 business days

---

## 🎓 Next Steps

After installation:

1. **Read Quick Start:** QUICKSTART.md
2. **Try First Post:** Upload sample image
3. **Explore Features:** Check all tabs
4. **Read Full Guide:** USAGE_GUIDE.md
5. **Deploy (Optional):** DEPLOYMENT.md

---

**Installation Date:** February 04, 2026
**Version:** 1.0.0
**Maintained By:** Ary HH

---

*Happy Installing! 🚀*
