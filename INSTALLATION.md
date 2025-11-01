# 🔧 Installation & Troubleshooting Guide

## System Requirements

- **Python**: 3.8 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 500MB free space
- **Internet**: Stable connection required
- **OS**: Windows 10/11, macOS 10.14+, or Linux

## Installation Methods

### Method 1: Quick Install (Recommended)

#### Windows
```bash
# 1. Open PowerShell or Command Prompt
# 2. Navigate to project directory
cd "d:\Python311\AI-Powered Adaptive Learning Prototype"

# 3. Activate virtual environment
cbtmcq\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt
```

#### Mac/Linux
```bash
# 1. Open Terminal
# 2. Navigate to project directory
cd "/path/to/AI-Powered Adaptive Learning Prototype"

# 3. Activate virtual environment
source cbtmcq/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

### Method 2: Manual Package Installation

If you encounter SSL or network issues:

```bash
# Activate virtual environment first
# Then install packages one by one:

pip install streamlit --trusted-host pypi.org --trusted-host files.pythonhosted.org
pip install google-generativeai --trusted-host pypi.org --trusted-host files.pythonhosted.org
pip install pandas --trusted-host pypi.org --trusted-host files.pythonhosted.org
pip install plotly --trusted-host pypi.org --trusted-host files.pythonhosted.org
pip install reportlab --trusted-host pypi.org --trusted-host files.pythonhosted.org
pip install python-dateutil --trusted-host pypi.org --trusted-host files.pythonhosted.org
```

### Method 3: Using Conda (Alternative)

```bash
# Create conda environment
conda create -n cbtmcq python=3.10

# Activate environment
conda activate cbtmcq

# Install packages
conda install -c conda-forge streamlit pandas plotly
pip install google-generativeai reportlab python-dateutil
```

## Common Installation Issues

### Issue 1: SSL Certificate Error

**Error Message:**
```
SSLError: HTTPSConnectionPool... certificate verify failed
```

**Solution:**
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

Or update certificates:
```bash
# Windows
pip install --upgrade certifi

# Mac
/Applications/Python\ 3.x/Install\ Certificates.command
```

### Issue 2: Permission Denied

**Error Message:**
```
PermissionError: [Errno 13] Permission denied
```

**Solution:**
```bash
# Use --user flag
pip install --user -r requirements.txt

# Or run as administrator (Windows)
# Right-click PowerShell/CMD → "Run as administrator"
```

### Issue 3: Module Not Found

**Error Message:**
```
ModuleNotFoundError: No module named 'streamlit'
```

**Solution:**
```bash
# Ensure virtual environment is activated
# Check with:
which python  # Mac/Linux
where python  # Windows

# Should point to cbtmcq folder
# If not, activate again:
cbtmcq\Scripts\activate  # Windows
source cbtmcq/bin/activate  # Mac/Linux
```

### Issue 4: Python Version Mismatch

**Error Message:**
```
Requires Python '>=3.8' but the running Python is 3.7.x
```

**Solution:**
```bash
# Check Python version
python --version

# If < 3.8, upgrade Python:
# Windows: Download from python.org
# Mac: brew install python@3.11
# Linux: sudo apt install python3.11

# Recreate virtual environment with new Python
python3.11 -m venv cbtmcq
```

### Issue 5: Pip Not Found

**Error Message:**
```
'pip' is not recognized as an internal or external command
```

**Solution:**
```bash
# Ensure pip is installed
python -m ensurepip --upgrade

# Use pip via python -m
python -m pip install -r requirements.txt
```

## Running the Application

### Start the App

```bash
# 1. Activate virtual environment
# Windows:
cbtmcq\Scripts\activate

# Mac/Linux:
source cbtmcq/bin/activate

# 2. Run Streamlit
streamlit run app.py
```

### Expected Output

```
You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### Application Startup Issues

#### Port Already in Use

**Error Message:**
```
OSError: [Errno 48] Address already in use
```

**Solution:**
```bash
# Use different port
streamlit run app.py --server.port 8502

# Or kill process on port 8501
# Windows:
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# Mac/Linux:
lsof -ti:8501 | xargs kill -9
```

#### Browser Doesn't Open

**Solution:**
1. Manually open browser
2. Navigate to `http://localhost:8501`
3. Or use:
   ```bash
   streamlit run app.py --server.headless false
   ```

## Gemini API Setup

### Getting API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click **"Create API Key"**
4. Copy the key (format: `AIza...`)

### API Key Issues

#### Invalid API Key

**Error Message:**
```
Invalid API key
```

**Solution:**
- Check for extra spaces
- Verify key format: `AIza...`
- Ensure key is active in Google AI Studio
- Check API quota limits

#### Rate Limiting

**Error Message:**
```
429 Too Many Requests
```

**Solution:**
- Wait a few minutes
- Check quota: https://aistudio.google.com/
- Upgrade to paid tier if needed
- Add delays between requests

#### API Not Enabled

**Error Message:**
```
API not enabled for project
```

**Solution:**
1. Go to Google Cloud Console
2. Enable "Generative Language API"
3. Create new API key
4. Try again

## Performance Optimization

### Slow Question Generation

**Solutions:**
1. Check internet speed
2. Try different times (less API load)
3. Reduce question complexity
4. Cache responses (for development)

### High Memory Usage

**Solutions:**
```bash
# Clear Streamlit cache
streamlit cache clear

# Restart app
# Close other applications
# Increase swap space (Linux)
```

### App Crashes

**Solutions:**
1. Check error logs in terminal
2. Restart the app
3. Clear browser cache
4. Try incognito mode
5. Update dependencies:
   ```bash
   pip install --upgrade -r requirements.txt
   ```

## Development Setup

### Enable Debug Mode

```bash
# Run with detailed logs
streamlit run app.py --logger.level=debug

# Or modify .streamlit/config.toml:
[logger]
level = "debug"
```

### Hot Reload

```bash
# Enable auto-reload on file changes
streamlit run app.py --server.runOnSave true
```

### Testing Gemini API

Create `test_api.py`:
```python
import google.generativeai as genai

# Test API connection
genai.configure(api_key="YOUR_API_KEY")
model = genai.GenerativeModel('gemini-pro')
response = model.generate_content("Hello!")
print(response.text)
```

Run:
```bash
python test_api.py
```

## Deployment Options

### Deploy to Streamlit Cloud

1. Push code to GitHub
2. Go to: https://share.streamlit.io
3. Connect repository
4. Add API key to secrets
5. Deploy!

### Deploy to Heroku

```bash
# Create Procfile
echo "web: streamlit run app.py --server.port $PORT" > Procfile

# Create runtime.txt
echo "python-3.10.0" > runtime.txt

# Deploy
heroku create myapp
git push heroku master
```

### Deploy to Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

Build and run:
```bash
docker build -t adaptive-learning .
docker run -p 8501:8501 adaptive-learning
```

## Updating the App

### Update Dependencies

```bash
# Update all packages
pip install --upgrade -r requirements.txt

# Update specific package
pip install --upgrade streamlit
```

### Pull Latest Changes

```bash
# If using git
git pull origin master

# Reinstall dependencies
pip install -r requirements.txt
```

## Uninstallation

### Remove Virtual Environment

```bash
# Windows
rmdir /s cbtmcq

# Mac/Linux
rm -rf cbtmcq
```

### Clean Installation

```bash
# Remove everything and start fresh
rm -rf cbtmcq
python -m venv cbtmcq
source cbtmcq/bin/activate  # or cbtmcq\Scripts\activate on Windows
pip install -r requirements.txt
```

## Getting Help

### Check Logs

```bash
# Streamlit logs
# Look for errors in terminal output

# System logs (Linux)
tail -f /var/log/syslog

# Windows Event Viewer
eventvwr.msc
```

### Diagnostic Information

Collect this info when reporting issues:
```bash
# Python version
python --version

# Pip version
pip --version

# Installed packages
pip list

# Streamlit version
streamlit --version

# OS information
# Windows: systeminfo
# Mac: system_profiler
# Linux: uname -a
```

### Resources

- **Streamlit Docs**: https://docs.streamlit.io
- **Gemini API Docs**: https://ai.google.dev/docs
- **Python Docs**: https://docs.python.org
- **Stack Overflow**: Tag your questions with `streamlit` and `gemini-api`

## Best Practices

1. **Always use virtual environment**
2. **Keep dependencies updated**
3. **Never commit API keys**
4. **Test before deploying**
5. **Monitor API usage**
6. **Regular backups of data**
7. **Use `.env` for secrets**

---

**Still having issues? Create a GitHub issue with:**
- Error message (full text)
- Steps to reproduce
- System information
- Screenshots if applicable
