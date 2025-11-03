# 🎓 AI-Powered Adaptive Math Learning App

An **intelligent, adaptive learning application** for children aged 5-10 to practice and master math skills. The app uses **Google's Gemini AI** to generate unique, age-appropriate questions and dynamically adapts difficulty based on real-time student performance and speed.
Demo Link: https://math-learner.streamlit.app/

## ✨ Key Features

### 🎯 Advanced Adaptive Learning System
- **4 Difficulty Levels**: Easy → Medium → Hard → Expert + Golden Question
- **10 Dynamic Sub-levels per Level**: Questions adapt based on speed and accuracy
- **Smart Scoring System**: 70% correctness + 30% speed-based evaluation
- **Early Advancement**: Skip ahead after 8 questions with ≥85 average score
- **Pass Requirement**: Average score ≥65/100 to progress to next level
- **Speed-Based Adaptation**: Answer quickly? Get harder sub-levels. Struggling? Questions become easier.

### 📚 Comprehensive Math Topics
- **Addition**: Simple to complex, with/without carry
- **Subtraction**: Including borrowing and negative numbers
- **Multiplication**: Tables, multi-digit, and decimals
- **Division**: Simple to complex with decimals
- **Negative Numbers** (Ages 8-10): Operations with negative values
- **Decimal Numbers** (Ages 8-10): Calculations with decimal precision
- **Complex Expressions** (Ages 8-10): Multi-step problems following order of operations
- **Word Problems**: Age-appropriate real-life scenarios

### 🔢 Age-Differentiated Content

#### For Ages 5-7:
- **Easy**: Direct arithmetic (e.g., "5 + 3 = ?", "27 - 18 = ?")
- **Medium**: Decimals and basic operations (e.g., "12.5 + 7.5 = ?", "7 × 8 = ?")
- **Hard**: Single-operation word problems
- **Expert**: Multi-step word problems (2-3 operations)

#### For Ages 8-10 (Advanced):
- **Easy**: Direct arithmetic (same as ages 5-7)
- **Medium**: Negative numbers, decimals, expressions (e.g., "(-5.5) + 8 = ?", "20.5 - 8 ÷ 2 + 3.5 = ?")
- **Hard**: Complex expressions with negatives and decimals (e.g., "(-4.5) × 3 + 18 ÷ 6 - 2 = ?")
- **Expert**: Very complex expressions (e.g., "(-15.5) ÷ 2.5 + 6 × 2 - 4 = ?")
- All expressions follow **PEMDAS/BODMAS** order of operations

### 🤖 AI-Powered Question Generation
- **Google Gemini 2.5 Flash** for intelligent question generation
- **Unique Questions**: Smart duplicate detection (detects both direct and equivalent problems)
- **Age-Appropriate Language**: Tailored to child's comprehension level
- **Retry Logic**: 3 automatic attempts with 1-second delays for API stability
- **Validation**: Automatic rejection of inappropriate question formats
- **JSON Parsing**: Reliable structured response handling

### 📊 Advanced Analytics & Scoring
- **Time-Based Scoring**: Expected time thresholds per level (Easy=15s, Medium=25s, Hard=35s, Expert=45s, Golden=60s)
- **Weighted Scores**: 70% accuracy + 30% speed efficiency
- **Real-Time Performance Tracking**: Live accuracy and speed metrics
- **Performance Visualization**: Charts by difficulty level
- **Detailed Time Analysis**: Per-question timing with color coding
- **Comprehensive Question Review**: All answers with solutions
- **PDF Report Generation**: Downloadable full test report

### 🎨 User-Friendly Interface
- **Collapsible Sidebar**: Clean configuration panel
- **Interactive MCQ Interface**: Visual selection feedback
- **Clickable Question Grid**: Navigate to any completed question
- **Color-Coded Progress**: Grey (unanswered) / Green (correct) / Red (incorrect)
- **Progress Indicators**: Real-time level progress and scoring
- **Loading Messages**: User-friendly status updates
- **Intuitive Navigation**: Previous/Confirm/Next buttons with smart disabling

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

### Smart Scoring & Progression System

#### Weighted Scoring Formula
```
Final Score = (Correctness × 70%) + (Speed Efficiency × 30%)

Speed Efficiency:
- ≤ Expected Time: 100 points
- ≤ 1.5× Expected Time: 70 points
- ≤ 2× Expected Time: 40 points
- > 2× Expected Time: 20 points
```

#### Progression Rules
1. **12 Questions per Level**: Complete all to finish a level
2. **Pass Requirement**: Average score ≥65/100 to advance
3. **Early Advancement**: After 8 questions with avg ≥85 and 7+ correct
4. **Fail Condition**: Average score <65 after 12 questions ends the test
5. **Sub-level Adaptation**: 
   - Very fast (< 50% expected time): +2 sub-levels
   - Fast (< 75% expected time): +1 sub-level
   - Slow (> 150% expected time): -1 sub-level

### Difficulty Progression by Age

#### Easy Level (Sub-levels 1-10) - All Ages
- **Focus**: Direct Addition and Subtraction
- **Sub 1-2**: Simple addition without carry (1-9)
- **Sub 3-4**: Simple subtraction without borrow (1-9)
- **Sub 5-6**: Addition with carry (10-50)
- **Sub 7-8**: Subtraction with borrow (10-50)
- **Sub 9-10**: Harder operations with carry/borrow (50-99)
- **Format**: Direct expressions (e.g., "5 + 3 = ?", "45 - 28 = ?")

#### Medium Level (Sub-levels 1-10)

**For Ages 5-7:**
- **Sub 1-2**: Decimal addition (e.g., "12.5 + 7.5 = ?")
- **Sub 3-4**: Decimal subtraction (e.g., "25.8 - 13.4 = ?")
- **Sub 5-6**: Simple multiplication tables (e.g., "7 × 8 = ?")
- **Sub 7-8**: Harder multiplication (e.g., "24 × 6 = ?")
- **Sub 9-10**: Division (e.g., "144 ÷ 12 = ?")

**For Ages 8-10 (Advanced):**
- **Sub 1-2**: Addition with negatives/decimals (e.g., "(-5.5) + 8 = ?", "7.5 + 4 - 3.2 = ?")
- **Sub 3-4**: Subtraction with negatives/decimals (e.g., "12.5 - (-3) = ?")
- **Sub 5-6**: Multiplication with negatives/decimals (e.g., "(-6) × 2.5 = ?", "3.5 × 5 + 2 = ?")
- **Sub 7-8**: Division with negatives/decimals (e.g., "(-24) ÷ 4 = ?", "18.6 ÷ 3 + 2.5 = ?")
- **Sub 9-10**: Complex expressions (e.g., "20.5 - 8 ÷ 2 + 3.5 = ?", "(-5.5) × 2 + 15 ÷ 3 = ?")

#### Hard Level (Sub-levels 1-10)

**For Ages 5-7:**
- **Sub 1-2**: Addition word problems
- **Sub 3-4**: Subtraction word problems
- **Sub 5-7**: Multiplication word problems
- **Sub 8-10**: Division word problems
- **Format**: Short, age-appropriate scenarios

**For Ages 8-10 (Advanced):**
- **Sub 1-3**: Simple expressions with negatives/decimals (e.g., "8.5 + 5 - 3.2 = ?", "(-3.5) + (-5.2) = ?")
- **Sub 4-10**: Complex expressions (e.g., "(-4.5) × 3 + 18 ÷ 6 - 2 = ?", "30 ÷ (-5) + 8.5 × 2 = ?")
- **Format**: Direct mathematical expressions, no word problems

#### Expert Level (Sub-levels 1-10)

**For Ages 5-7:**
- **Multi-operation word problems**:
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

**For Ages 8-10 (Advanced):**
- **Complex expressions with negatives and decimals**:
  - Sub 1: `"(-8.5) + 15 - 4.2 = ?"`
  - Sub 2-3: Operations with multiplication/division
  - Sub 4-6: Mixed operations with negatives and decimals
  - Sub 7-10: Very complex multi-step expressions (e.g., `"(-15.5) ÷ 2.5 + 6 × 2 - 4 = ?"`)
- **Format**: Pure mathematical expressions following order of operations

#### Golden Question
- **For Ages 5-7**: Word problem with all four operations and tricky language
- **For Ages 8-10**: Complex expression with multiplication + addition + subtraction + division, negatives, and decimals
- **Format**: Ultimate challenge tailored to age group
- Test ends after completing this question

## 🎮 User Guide

### Starting a Test

1. **Enter Gemini API Key** in the sidebar ([Get your key here](https://makersuite.google.com/app/apikey))
2. **Select Child's Age** (5-10) - determines question complexity
3. **Choose Starting Difficulty** (Easy/Medium/Hard)
4. **Click "Start Test"** to begin

### During the Test

1. **Read the Question** carefully
2. **Select an Answer** - button highlights when selected
3. **Click "Confirm"** - locks answer and shows solution
4. **Review Solution** - detailed explanation provided
5. **Click "Next"** - moves to next question (or "Finish Test" for Golden question)
6. **Use "Previous"** - review any completed question

### Understanding the Interface

#### Progress Display
- **Level Badge**: Shows current level and question count (e.g., "Easy Level - Question 5/12")
- **Performance Metrics**: Displays accuracy percentage and average score
- **Score Breakdown**: Shows correctness and speed bonus
- **Progress Bar**: Visual indicator of level completion

#### Question Grid (Right Panel)
- **⏺️ Grey**: Unanswered question
- **✅ Green**: Answered correctly
- **❌ Red**: Answered incorrectly  
- **👉 Blue**: Current question
- **Click any tile** to review that question
- Future questions hidden until reached

#### Scoring Indicators
- **Average Score**: Your weighted performance (70% accuracy + 30% speed)
- **Target**: Need ≥65/100 average to pass level
- **Time Taken**: Displayed after confirming each answer

### Level Transitions

You'll see success/info messages for:
- ✅ **Level Complete**: Passed with avg ≥65
- 🌟 **Early Advancement**: Skipped ahead with avg ≥85 after 8 questions
- 📈 **Progress Update**: Current status after each question
- ❌ **Test Failed**: Didn't meet pass requirement

### Test Completion

**Automatic End Conditions:**
- Golden Question answered
- Failed to pass a difficulty level (avg score <65)

**Results Page Shows:**
- Overall statistics (total questions, correct answers, accuracy)
- Highest level reached
- Performance by difficulty level (bar chart)
- Time analysis per question (color-coded)
- Detailed question review with solutions

**PDF Export:**
- Click "Download PDF Report" 
- Includes all questions, answers, solutions, and statistics
- Timestamped filename for record-keeping

## 🛠️ Technical Details

### Technology Stack

- **Frontend**: Streamlit (>=1.28.0)
- **AI Engine**: Google Gemini 2.5 Flash via `google-genai` SDK (>=1.0.0)
- **Data Visualization**: Plotly (>=5.17.0)
- **PDF Generation**: ReportLab (>=4.0.0)
- **Data Processing**: Pandas (>=2.0.0)
- **Python Version**: 3.8+

### Project Structure

```
AI-Powered Adaptive Learning Prototype/
├── app.py                      # Main application (1700+ lines)
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── QUICKSTART.md              # Quick setup guide
├── COMPLETION_SUMMARY.md      # Development summary
├── cbtmcq/                    # Virtual environment
├── .git/                      # Git repository
└── .gitignore                 # Git ignore rules
```

### Key Components & Architecture

#### 1. **GeminiQuestionGenerator** (AI Integration)
- **Purpose**: Generate unique, age-appropriate math questions
- **Features**:
  - Retry logic (3 attempts with 1s delays)
  - Duplicate detection via mathematical signatures
  - Age-based prompt customization
  - Response validation and parsing
  - Negative number and decimal support
- **Methods**:
  - `create_prompt()`: Dynamic prompt generation per level/age
  - `generate_question()`: Main generation with error handling
  - `_extract_math_signature()`: Duplicate detection
  - `_is_duplicate_question()`: Signature comparison

#### 2. **AdaptiveLearningSystem** (Scoring Engine)
- **Purpose**: Manage scoring, progression, and adaptive difficulty
- **Features**:
  - Weighted scoring (70% correctness + 30% speed)
  - Time-based performance evaluation
  - Dynamic sub-level adjustment
  - Early advancement detection
  - Pass/fail determination
- **Key Data**:
  - `TIME_THRESHOLDS`: Expected times per level
- **Methods**:
  - `calculate_question_score()`: Weighted score calculation
  - `update_score()`: Progress evaluation and level transitions
  - `get_next_level()`: Level advancement logic
  - `calculate_final_score()`: Overall performance metrics

#### 3. **Session State Management**
- **Purpose**: Track all user progress and state
- **Key States**:
  - `questions`: All generated questions
  - `answers`: User responses with timing
  - `current_question_idx`: Navigation position
  - `level_question_count`: Questions per level
  - `level_correct_count`: Correct answers per level
  - `question_signatures`: Duplicate prevention set
  - `show_solution`: Solution visibility toggle
  - `selected_option`: Current answer selection

#### 4. **UI Components** (Display Functions)
- `display_question()`: MCQ interface with selection feedback
- `display_solution()`: Solution and explanation display
- `display_question_grid()`: Clickable progress grid
- `display_level_progress()`: Real-time metrics and progress bar
- `display_results()`: Comprehensive analytics page

#### 5. **Navigation & Control**
- `handle_confirm_answer()`: Answer submission and scoring
- `handle_next_question()`: Forward navigation with validation
- `handle_prev_question()`: Backward navigation with state restoration
- `generate_next_question()`: Dynamic question creation with adaptation

#### 6. **Analytics & Reporting**
- **Real-time Metrics**: Accuracy, speed, score tracking
- **Visualizations**: Plotly bar charts and time analysis
- **PDF Generation**: ReportLab-based comprehensive reports

### Intelligent Features

#### Duplicate Detection Algorithm
```python
# Extracts mathematical signature from questions
# Example: "(-5.5) + 8 = ?" → signature: "5.5+8+-"
# Detects both direct duplicates and equivalent problems
# Stored in session_state.question_signatures set
```

#### Speed-Based Adaptation
```python
if avg_time < expected_time * 0.5:
    sub_level = min(base_sub_level + 2, 10)  # Very fast: +2 levels
elif avg_time < expected_time * 0.75:
    sub_level = min(base_sub_level + 1, 10)  # Fast: +1 level
elif avg_time > expected_time * 1.5:
    sub_level = max(base_sub_level - 1, 1)   # Slow: -1 level
```

#### Question Validation System
- **Easy/Medium (Age <8)**: Rejects word problems, requires "=" and "?"
- **Medium/Hard/Expert (Age ≥8)**: Rejects word problems, allows expressions
- **Word Problem Detection**: 20+ keyword indicators
- **Format Validation**: Ensures required fields present
- **Option Validation**: Ensures non-null, non-empty string values

## 🎨 Customization Guide

### Modifying Difficulty Levels

**File**: `app.py` → `GeminiQuestionGenerator.create_prompt()`

```python
# Adjust number ranges for Easy level
if sub_level <= 2:
    difficulty_desc = "single digit addition without carry (numbers 1-9)"
    example = "3 + 5"  # Change these examples

# Modify age-based content
if age >= 8:  # Change age threshold
    use_advanced = True  # Enable negative numbers and expressions
```

**Customization Options**:
- Number ranges per sub-level
- Operation types and progression
- Word problem complexity
- Language and vocabulary level
- Negative number introduction age
- Decimal number difficulty

### Adjusting Scoring Rules

**File**: `app.py` → `AdaptiveLearningSystem`

```python
# Modify scoring weights
correctness_score = 100 if is_correct else 0
final_score = (correctness_score * 0.7) + (speed_score * 0.3)
# Change 0.7 and 0.3 to adjust weights

# Adjust pass requirements
required_avg_score = 65  # Change pass threshold
early_advancement_threshold = 85  # Change early skip threshold

# Modify time thresholds
TIME_THRESHOLDS = {
    "Easy": 15,      # Change expected times
    "Medium": 25,
    "Hard": 35,
    "Expert": 45,
    "Golden": 60
}

# Adjust sub-level adaptation
if avg_time < expected_time * 0.5:  # Change multipliers
    sub_level = min(base_sub_level + 2, 10)  # Change boost amount
```

### UI Customization

**File**: `app.py` → CSS Section (lines 30-90)

```python
st.markdown("""
<style>
    .level-badge {
        padding: 0.5rem 1rem;        # Adjust padding
        border-radius: 20px;          # Change roundness
        font-weight: bold;            # Modify text style
    }
    .easy { 
        background-color: #90EE90;    # Change colors
        color: #000; 
    }
    # Modify other level colors similarly
</style>
""")
```

**Customization Options**:
- Color schemes for levels
- Button styles and sizes
- Typography and fonts
- Layout spacing
- Progress bar appearance
- Question tile dimensions

### Adding New Features

**New Difficulty Level**:
1. Add to level list in `AdaptiveLearningSystem.get_next_level()`
2. Create prompt in `GeminiQuestionGenerator.create_prompt()`
3. Update `TIME_THRESHOLDS` dictionary
4. Add CSS styling for the new level

**New Question Type**:
1. Extend `create_prompt()` with new operation combinations
2. Update validation logic if needed
3. Modify duplicate detection if special handling required

**New Metric/Visualization**:
1. Add calculation in `display_results()`
2. Create Plotly chart with your data
3. Update PDF generation to include new metric

## 🔒 Privacy & Security

- API keys are not stored permanently
- All processing happens in your local environment
- No data is sent to external servers (except Gemini API)
- Session data is cleared on test reset

## 🐛 Troubleshooting

### Common Issues & Solutions

#### Installation Issues

**Problem**: `ModuleNotFoundError` for packages
```bash
# Solution: Install/reinstall dependencies
pip install -r requirements.txt

# If issues persist, upgrade pip first
python -m pip install --upgrade pip
pip install -r requirements.txt --upgrade
```

**Problem**: SSL Certificate errors during pip install
```bash
# Solution: Use trusted hosts
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

#### API Issues

**Problem**: "Invalid API Key" or authentication errors
- **Check**: Verify API key is correct at [Google AI Studio](https://makersuite.google.com/app/apikey)
- **Check**: No extra spaces before/after the key
- **Solution**: Generate a new API key if needed

**Problem**: "Cannot generate next question" errors
- **Cause**: API rate limiting or network issues
- **Solution**: Built-in retry logic attempts 3 times
- **Workaround**: Click "Previous" then "Next" to retry manually
- **Check**: Internet connection stability

**Problem**: API quota exceeded
- **Check**: Visit [Google AI Studio](https://aistudio.google.com/) to check quota
- **Solution**: Wait for quota reset or upgrade plan

#### Question Generation Issues

**Problem**: Questions are word problems when they should be direct arithmetic (Easy/Medium)
- **Cause**: AI model not following instructions
- **Solution**: Validation automatically rejects and regenerates (up to 3 attempts)
- **Check**: Age setting (ages 8-10 get different question types)

**Problem**: Duplicate questions appearing
- **Cause**: Extremely rare due to duplicate detection
- **Solution**: System automatically detects and rejects duplicates
- **Debug**: Check `st.session_state.question_signatures` set

**Problem**: "TypeError: bad argument type for built-in operation"
- **Cause**: Invalid option values from API
- **Solution**: Validation rejects questions with None/empty options
- **Fixed**: Automatic string conversion as safety net

#### Performance Issues

**Problem**: Slow question generation
- **Cause**: API latency or network speed
- **Normal**: 1-3 seconds per question
- **Slow**: 5+ seconds indicates network issues
- **Solution**: Check internet connection

**Problem**: App crashes or freezes
- **Check**: Browser console for JavaScript errors
- **Solution**: Refresh page (progress saved in session)
- **Restart**: Use "Reset Test" button to clear state

#### Display Issues

**Problem**: Questions not appearing after clicking "Next"
- **Cause**: Race condition in state management
- **Solution**: Click "Previous" then "Next" again
- **Fixed**: Loading spinners indicate generation in progress

**Problem**: Progress grid shows wrong status
- **Cause**: Session state synchronization
- **Solution**: Navigation automatically refreshes grid
- **Check**: `st.session_state.answers` dictionary

#### Scoring Issues

**Problem**: Score seems incorrect
- **Understanding**: Score = (70% correctness + 30% speed)
- **Check**: Review time taken vs. expected time threshold
- **Example**: Correct answer but slow = lower score (e.g., 76/100)

**Problem**: Didn't pass level despite 7+ correct
- **Understanding**: New system requires average score ≥65/100, not just 7/12 correct
- **Includes**: Time performance in final score
- **Check**: Review average score display during test

### Debug Mode

Enable detailed logging by running:
```bash
streamlit run app.py --logger.level=debug
```

### Getting Help

**Before Reporting Issues**:
1. ✅ Check Python version: `python --version` (need 3.8+)
2. ✅ Verify all dependencies installed: `pip list`
3. ✅ Test internet connection
4. ✅ Confirm API key validity
5. ✅ Review error messages in terminal/browser console

**Support Channels**:
- 📝 Create GitHub issue with error details
- 💬 Include error message, Python version, OS
- 📸 Screenshots help diagnose UI issues
- 🔍 Check existing issues for solutions

### Known Limitations

- **API Dependency**: Requires internet connection for question generation
- **Rate Limits**: Google Gemini API has usage quotas
- **Browser Compatibility**: Best with Chrome/Firefox/Edge (latest versions)
- **Session Storage**: Progress lost on browser refresh (by design)
- **Language**: Currently English only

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

## � Performance & Optimization

### System Requirements

**Minimum**:
- Python 3.8+
- 4GB RAM
- Internet connection (for AI API)
- Modern web browser

**Recommended**:
- Python 3.10+
- 8GB RAM
- Stable broadband connection
- Chrome/Firefox/Edge (latest)

### Response Times

- **Question Generation**: 1-3 seconds (with 3-retry logic)
- **Answer Submission**: <100ms (instant)
- **Navigation**: <50ms (instant)
- **Results Page**: <500ms
- **PDF Generation**: 2-5 seconds (depends on question count)

### Scalability

- **Session Storage**: Efficient in-memory state management
- **API Calls**: Optimized with retry and caching logic
- **Duplicate Detection**: O(1) lookup using set-based signatures
- **No Database**: Reduces complexity, suitable for single-user sessions

## �🔄 Version History

### Version 2.0.0 (Current - November 2025)
**Major Features**:
- ⚖️ Smart weighted scoring system (70% accuracy + 30% speed)
- 🚀 Early advancement after 8 questions with high performance
- 📈 Dynamic sub-level adaptation based on speed
- 🔢 Negative numbers and decimals for ages 8-10
- 📐 Complex expressions following order of operations
- 🔍 Duplicate detection system (direct & equivalent)
- ⏱️ Time-based performance evaluation
- 🎯 Pass requirement: average score ≥65/100
- 🔄 API retry logic (3 attempts with delays)
- ✨ Enhanced UI with loading messages and progress metrics

**Technical Updates**:
- Migrated to `google-genai` SDK (v1.0.0+)
- Using Gemini 2.5 Flash model
- 1700+ lines of code with modular architecture
- Comprehensive validation and error handling
- Age-differentiated content system

**Bug Fixes**:
- Fixed button label type errors
- Resolved navigation persistence issues
- Corrected question type generation for Easy/Medium
- Enhanced error messages for API failures
- Improved option value validation

### Version 1.0.0 (Initial Release)
- 4 difficulty levels + Golden Question
- 10 sub-levels per difficulty
- Basic AI-powered question generation
- Simple correct/incorrect scoring
- Pass requirement: 7/12 correct
- Basic analytics and PDF export

## 🎯 Future Enhancements (Roadmap)

### Planned Features
- [ ] Multi-language support (Spanish, French, etc.)
- [ ] User accounts and progress tracking across sessions
- [ ] Leaderboard and achievements system
- [ ] Custom difficulty settings
- [ ] Parent/teacher dashboard
- [ ] Question bank expansion
- [ ] Offline mode with pre-generated questions
- [ ] Mobile app version
- [ ] Voice-to-text for answers
- [ ] Accessibility features (screen reader support)

### Under Consideration
- Integration with educational platforms (Canvas, Google Classroom)
- Multiplayer mode for competitive learning
- Curriculum alignment options (Common Core, etc.)
- More subject areas (Science, Language Arts)
- Gamification elements (badges, levels, rewards)

## 📊 Project Statistics

- **Total Lines of Code**: ~1,700
- **Main Application**: app.py (1,700+ lines)
- **Dependencies**: 6 major packages
- **Supported Ages**: 5-10 years
- **Question Types**: 15+ variations
- **Difficulty Levels**: 5 (Easy, Medium, Hard, Expert, Golden)
- **Sub-levels per Level**: 10 (dynamically adaptive)
- **Total Possible Questions**: 49 (starting from Easy)
- **Development Time**: Multiple iterations with user feedback

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### Ways to Contribute
1. 🐛 **Report Bugs**: Create detailed issue reports
2. 💡 **Suggest Features**: Share your ideas
3. 📝 **Improve Documentation**: Fix typos, add examples
4. 🎨 **UI/UX Enhancements**: Design improvements
5. 🧪 **Testing**: Test with different ages/levels
6. 🔧 **Code Contributions**: Submit pull requests

### Development Setup
```bash
# Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/AI-Powered-Adaptive-Learning.git
cd "AI-Powered Adaptive Learning Prototype"

# Create and activate virtual environment
python -m venv cbtmcq
cbtmcq\Scripts\activate  # Windows
source cbtmcq/bin/activate  # Mac/Linux

# Install in development mode
pip install -r requirements.txt

# Run with auto-reload
streamlit run app.py --server.runOnSave true

# Run tests (if implemented)
pytest tests/
```

### Code Style Guidelines
- Follow PEP 8 for Python code
- Use type hints where applicable
- Add docstrings to all functions
- Comment complex logic
- Keep functions focused and modular
- Test thoroughly before submitting PR

### Pull Request Process
1. Create a feature branch (`git checkout -b feature/AmazingFeature`)
2. Commit your changes (`git commit -m 'Add AmazingFeature'`)
3. Push to branch (`git push origin feature/AmazingFeature`)
4. Open a Pull Request with detailed description
5. Wait for review and address feedback

## 📄 License

This project is provided as-is for **educational purposes**. 

**Usage Terms**:
- ✅ Free to use for personal/educational purposes
- ✅ Modify and customize for your needs
- ✅ Share with proper attribution
- ❌ Not for commercial use without permission
- ❌ No warranty provided

## 🙏 Acknowledgments

**Technologies**:
- **Google Gemini AI** - Intelligent question generation
- **Streamlit** - Rapid web app development
- **Plotly** - Interactive data visualizations
- **ReportLab** - Professional PDF generation
- **Pandas** - Efficient data manipulation

**Inspiration**:
- Educational psychology research on adaptive learning
- Feedback from parents and educators
- Child cognitive development studies
- Modern assessment best practices

**Special Thanks**:
- Open-source community for amazing tools
- Early testers for valuable feedback
- Google for providing Gemini API access

## 📞 Contact & Support

**Documentation**:
- 📘 README.md (this file)
- 📗 QUICKSTART.md (quick setup guide)
- 📙 COMPLETION_SUMMARY.md (development notes)

**Resources**:
- 🌐 Streamlit Docs: https://docs.streamlit.io
- 🤖 Gemini API: https://ai.google.dev
- 📊 Plotly Docs: https://plotly.com/python

**Community**:
- 💬 GitHub Issues: Bug reports and feature requests
- ⭐ Star the repo if you find it useful!
- 🍴 Fork and create your own version

---

## 📌 Quick Links

- [Installation](#-getting-started)
- [How It Works](#-how-it-works)
- [User Guide](#-user-guide)
- [Technical Details](#️-technical-details)
- [Customization](#-customization-guide)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)

---

**Built with ❤️ for young learners everywhere**

*"Education is the most powerful weapon which you can use to change the world." - Nelson Mandela*
