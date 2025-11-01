# 🎓 AI-Powered Adaptive Math Learning App

An intelligent, adaptive learning application for children aged 5-10 to practice and improve their math skills. The app uses Google's Gemini AI to generate age-appropriate questions and adapts difficulty based on student performance.

## ✨ Features

### 🎯 Adaptive Learning System
- **4 Difficulty Levels**: Easy → Medium → Hard → Expert
- **10 Sub-levels per Level**: Progressive difficulty within each level
- **Rule-Based Scoring**: Automatic progression based on performance
- **Golden Question Challenge**: Ultimate test after mastering Expert level

### 📚 Comprehensive Math Topics
- **Addition**: From simple sums to complex calculations
- **Subtraction**: Including borrowing and decimal numbers
- **Multiplication**: Tables and multi-digit multiplication
- **Division**: Simple to complex division problems
- **Word Problems**: Real-life scenarios combining multiple operations

### 🤖 AI-Powered Question Generation
- Uses Google Gemini AI to generate unique questions
- Age-appropriate language and scenarios
- JSON-formatted responses for reliable parsing
- Questions tailored to current skill level

### 📊 Advanced Analytics
- Real-time progress tracking
- Performance visualization by difficulty level
- Time analysis per question
- Detailed question review with solutions
- PDF report generation

### 🎨 User-Friendly Interface
- Collapsible sidebar for configuration
- Clean MCQ interface with visual feedback
- Color-coded question grid (grey/green/red)
- Progress bar showing sub-level advancement
- Intuitive navigation (Previous/Confirm/Next buttons)

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get it here](https://makersuite.google.com/app/apikey))

### Installation

1. **Clone or navigate to the repository:**
   ```bash
   cd "d:\Python311\AI-Powered Adaptive Learning Prototype"
   ```

2. **Activate the virtual environment:**
   ```bash
   # Windows
   cbtmcq\Scripts\activate
   
   # Mac/Linux
   source cbtmcq/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

1. **Start the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

2. **Open your browser** to `http://localhost:8501`

3. **Configure settings** in the sidebar:
   - Enter your Gemini API key
   - Select child's age (5-10)
   - Choose starting difficulty level
   - Click "Start Test"

## 📖 How It Works

### Difficulty Progression

#### Easy Level (Sub-levels 1-10)
- **Focus**: Addition and Subtraction
- **Sub 1-3**: Simple problems without carry/borrow (1-20)
- **Sub 4-6**: Problems with carry/borrow (1-50)
- **Sub 7-10**: Larger numbers with carry/borrow (1-100)

#### Medium Level (Sub-levels 1-10)
- **Sub 1-4**: Addition/Subtraction with decimals
- **Sub 5-7**: Simple multiplication (tables 1-10)
- **Sub 8-10**: Simple division and harder multiplication

#### Hard Level (Sub-levels 1-10)
- **All word problems** with real-life scenarios
- **Sub 1-3**: Addition word problems
- **Sub 4-5**: Subtraction word problems
- **Sub 6-8**: Multiplication word problems
- **Sub 9-10**: Division word problems

#### Expert Level (Sub-levels 1-10)
- **Complex word problems** combining multiple operations:
  - Sub 1: Addition + Subtraction
  - Sub 2: Subtraction + Multiplication
  - Sub 3: Multiplication + Division
  - Sub 4: Addition + Division
  - Sub 5: Subtraction + Division
  - Sub 6: Addition + Multiplication
  - Sub 7: Addition + Subtraction + Multiplication
  - Sub 8: Subtraction + Multiplication + Division
  - Sub 9: Addition + Multiplication + Division
  - Sub 10: Addition + Subtraction + Division

#### Golden Question
- **Ultimate challenge** combining all four operations
- Appears after mastering Expert Level 10
- Test ends after completing this question

### Scoring System

- ✅ **Correct Answer**: Progress to next sub-level (or next difficulty level if at sub-level 10)
- ❌ **Incorrect Answer**: Stay at current sub-level
- System tracks all answers for final analysis

## 🎮 User Guide

### Starting a Test

1. Enter your Gemini API key in the sidebar
2. Select the child's age
3. Choose starting difficulty (Easy/Medium/Hard)
4. Click "Start Test"

### During the Test

1. **Read the question** carefully
2. **Select an answer** from the four options
3. **Click "Confirm"** to check your answer
4. **Review the solution** and explanation
5. **Click "Next"** to move to the next question
6. Use **"Previous"** to review past questions

### Question Grid

- **Grey**: Unanswered (current/past)
- **Green**: Answered correctly
- **Red**: Answered incorrectly
- Future questions are hidden until reached

### Completing the Test

- Test automatically ends when Golden Question is answered
- Comprehensive results page shows:
  - Overall accuracy and statistics
  - Performance by difficulty level
  - Time taken per question
  - Detailed review of all questions
- Download PDF report with all questions and solutions

## 🛠️ Technical Details

### Technology Stack

- **Frontend**: Streamlit
- **AI Engine**: Google Gemini Pro
- **Data Visualization**: Plotly
- **PDF Generation**: ReportLab
- **Data Processing**: Pandas

### Project Structure

```
AI-Powered Adaptive Learning Prototype/
├── app.py                 # Main application file
├── requirements.txt       # Python dependencies
├── cbtmcq/               # Virtual environment
├── .gitignore            # Git ignore file
├── .git/                 # Git repository
└── README.md             # This file
```

### Key Components

1. **GeminiQuestionGenerator**: Handles AI question generation
2. **AdaptiveLearningSystem**: Manages scoring and level progression
3. **Session State Management**: Tracks all user progress
4. **UI Components**: Modular display functions
5. **Analytics Engine**: Performance calculation and visualization
6. **PDF Generator**: Creates downloadable reports

## 🎨 Customization

### Modifying Difficulty Levels

Edit the `create_prompt()` method in `GeminiQuestionGenerator` class to adjust:
- Number ranges
- Operation types
- Word problem complexity
- Language difficulty

### Adjusting Scoring Rules

Modify the `update_score()` method in `AdaptiveLearningSystem` class to:
- Change progression criteria
- Implement score regression
- Adjust sub-level requirements

### UI Customization

Update CSS styles in the `st.markdown()` section at the top of `app.py`:
- Color schemes
- Button styles
- Layout spacing
- Typography

## 🔒 Privacy & Security

- API keys are not stored permanently
- All processing happens in your local environment
- No data is sent to external servers (except Gemini API)
- Session data is cleared on test reset

## 🐛 Troubleshooting

### Common Issues

1. **"Import Error"**: Install dependencies using `pip install -r requirements.txt`
2. **"Invalid API Key"**: Verify your Gemini API key is correct
3. **"JSON Parse Error"**: Gemini response format issue - try generating a new question
4. **Slow Performance**: Adjust timeouts in Gemini API calls

### Getting Help

If you encounter issues:
1. Check that all dependencies are installed
2. Verify Python version (3.8+)
3. Ensure stable internet connection for AI calls
4. Review Gemini API quota and limits

## 📝 Development

### Setting Up Development Environment

```bash
# Create and activate virtual environment
python -m venv cbtmcq
cbtmcq\Scripts\activate  # Windows

# Install in development mode
pip install -r requirements.txt

# Run with debugging
streamlit run app.py --server.runOnSave true
```

### Contributing

To contribute to this project:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is provided as-is for educational purposes.

## 🙏 Acknowledgments

- **Google Gemini AI** for intelligent question generation
- **Streamlit** for the web framework
- **Plotly** for interactive visualizations
- **ReportLab** for PDF generation

## 📞 Support

For questions or support:
- Create an issue in the repository
- Review the troubleshooting section
- Check Streamlit documentation: https://docs.streamlit.io

## 🔄 Version History

### Version 1.0.0 (Current)
- Initial release
- 4 difficulty levels + Golden Question
- 10 sub-levels per difficulty
- AI-powered question generation
- Comprehensive analytics
- PDF export functionality

---

**Built with ❤️ for young learners**
