# 🚀 Quick Start Guide

## Prerequisites
- Python 3.8+ installed
- Internet connection
- Google Gemini API key

## Installation (5 minutes)

### Option 1: Using Setup Script (Recommended)

**Windows:**
```bash
# Double-click setup.bat or run:
setup.bat
```

**Mac/Linux:**
```bash
# Make script executable and run:
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Installation

1. **Activate virtual environment:**
   ```bash
   # Windows
   cbtmcq\Scripts\activate
   
   # Mac/Linux
   source cbtmcq/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the App (2 minutes)

1. **Activate virtual environment** (if not already active):
   ```bash
   # Windows
   cbtmcq\Scripts\activate
   
   # Mac/Linux
   source cbtmcq/bin/activate
   ```

2. **Start the app:**
   ```bash
   streamlit run app.py
   ```

3. **Open browser** to: `http://localhost:8501`

## First Time Setup

1. **Get Gemini API Key:**
   - Visit: https://makersuite.google.com/app/apikey
   - Sign in with Google account
   - Click "Create API Key"
   - Copy the key

2. **Configure App:**
   - Open the app in browser
   - Enter API key in sidebar
   - Select child's age (5-10)
   - Choose starting difficulty
   - Click "Start Test"

## Using the App

### Taking a Test

1. **Read Question** → Click on an answer option
2. **Click "Confirm"** → See if answer is correct
3. **Review Solution** → Learn from explanation
4. **Click "Next"** → Move to next question
5. **Repeat** → Continue until test completion

### Features to Try

- ✅ **Previous Button** - Review past questions
- 📊 **Question Grid** - See progress (right panel)
- 📈 **Progress Bar** - Track sub-level advancement
- 🎯 **Adaptive Difficulty** - Automatic level progression
- 📄 **PDF Export** - Download test report

## Understanding Difficulty Levels

| Level | Focus | Example |
|-------|-------|---------|
| **Easy** | Basic addition/subtraction | 5 + 3 = ? |
| **Medium** | Multiplication/division | 7 × 8 = ? |
| **Hard** | Single-operation word problems | "Sarah has 15 apples..." |
| **Expert** | Multi-operation word problems | "Tom has 24 marbles. He buys 12 more..." |
| **Golden** | Ultimate challenge | All operations combined |

## Tips for Best Results

### For Children:
- 📖 Read questions carefully
- 🤔 Think before selecting an answer
- 📚 Learn from solutions even when correct
- 🎯 Don't rush - accuracy matters more than speed

### For Parents/Teachers:
- 👀 Monitor progress through the question grid
- 📊 Review analytics to identify weak areas
- 📄 Use PDF reports for progress tracking
- 🔄 Repeat tests to track improvement over time

## Troubleshooting

### App Won't Start
```bash
# Check Python version
python --version  # Should be 3.8+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### API Key Issues
- Verify key is correct (no extra spaces)
- Check internet connection
- Ensure Gemini API is enabled
- Check API quota limits

### Performance Issues
- Close other browser tabs
- Check internet speed
- Try generating a new question

## Video Walkthrough

*(Placeholder for demo video link)*

## Next Steps

- ✅ Complete your first test
- 📊 Review analytics
- 📄 Download PDF report
- 🔄 Try different starting levels
- 📈 Track improvement over multiple sessions

## Need Help?

- 📖 Read full README.md
- 🐛 Check troubleshooting section
- 💬 Create an issue on GitHub
- 📧 Contact support

---

**Ready to learn? Let's go! 🚀**
