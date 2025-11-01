# 📋 Project Overview & Architecture

## Project Information

**Project Name:** AI-Powered Adaptive Math Learning App  
**Version:** 1.0.0  
**Target Audience:** Children aged 5-10 years  
**Technology:** Python, Streamlit, Google Gemini AI  
**Repository:** Git initialized  
**Virtual Environment:** cbtmcq

## Project Structure

```
AI-Powered Adaptive Learning Prototype/
│
├── 📄 app.py                      # Main application (850+ lines)
├── 📄 requirements.txt            # Python dependencies
├── 📄 README.md                   # Comprehensive documentation
├── 📄 QUICKSTART.md              # Quick start guide
├── 📄 INSTALLATION.md            # Installation & troubleshooting
├── 📄 PROJECT_OVERVIEW.md        # This file
│
├── 📁 cbtmcq/                    # Virtual environment
│   ├── Scripts/                  # Executables (Windows)
│   ├── Lib/                      # Python packages
│   └── ...
│
├── 📁 .streamlit/                # Streamlit configuration
│   └── config.toml               # Theme & settings
│
├── 📁 .git/                      # Git repository
│
├── 📄 .gitignore                 # Git ignore rules
├── 📄 .env.example               # Environment variables template
├── 📄 setup.bat                  # Windows setup script
├── 📄 setup.sh                   # Unix/Mac setup script
└── 📄 Adaptive_Learning_Assignment.pdf  # Requirements document
```

## Core Features

### 1. Adaptive Learning System ✅
- **4 Main Difficulty Levels**: Easy, Medium, Hard, Expert
- **10 Sub-levels per Level**: Progressive difficulty (1-10)
- **Rule-Based Progression**: Automatic advancement on correct answers
- **Golden Question**: Ultimate challenge after Expert level
- **Performance Tracking**: Real-time score and level monitoring

### 2. AI-Powered Question Generation ✅
- **Gemini Pro Integration**: Uses Google's latest AI model
- **JSON Response Format**: Structured question data
- **Age-Appropriate Language**: Tailored to user's age (5-10)
- **Dynamic Difficulty**: Questions match current sub-level
- **Multiple Topics**: Addition, Subtraction, Multiplication, Division

### 3. User Interface ✅
- **Collapsible Sidebar**: Configuration panel
- **Main Question Area**: Clean MCQ interface
- **Question Grid**: Visual progress tracker
- **Progress Bar**: Current level and sub-level display
- **Navigation Buttons**: Previous, Confirm, Next/Submit
- **Color Coding**: Grey (unanswered), Green (correct), Red (incorrect)

### 4. Analytics & Reporting ✅
- **Performance Metrics**: Total questions, accuracy, correct answers
- **Level-wise Analysis**: Accuracy breakdown by difficulty
- **Time Tracking**: Time taken per question
- **Visual Charts**: Interactive Plotly visualizations
- **PDF Export**: Comprehensive test report with solutions

## Technical Architecture

### Application Layers

```
┌─────────────────────────────────────────────────┐
│          User Interface (Streamlit)             │
│  - Sidebar Configuration                        │
│  - Main Question Display                        │
│  - Question Grid                                │
│  - Results Dashboard                            │
└─────────────────────────────────────────────────┘
                      ↕
┌─────────────────────────────────────────────────┐
│         Business Logic Layer                    │
│  - Session State Management                     │
│  - Question Navigation                          │
│  - Answer Validation                            │
│  - Score Calculation                            │
└─────────────────────────────────────────────────┘
                      ↕
┌─────────────────────────────────────────────────┐
│         Core Components                         │
│  ┌─────────────────────────────────────────┐  │
│  │ GeminiQuestionGenerator                  │  │
│  │  - AI prompt creation                    │  │
│  │  - Question generation                   │  │
│  │  - JSON parsing                          │  │
│  └─────────────────────────────────────────┘  │
│                                                 │
│  ┌─────────────────────────────────────────┐  │
│  │ AdaptiveLearningSystem                   │  │
│  │  - Score tracking                        │  │
│  │  - Level progression                     │  │
│  │  - Performance analysis                  │  │
│  └─────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
                      ↕
┌─────────────────────────────────────────────────┐
│         External Services                       │
│  - Google Gemini API                            │
│  - ReportLab PDF Generator                      │
│  - Plotly Visualization                         │
└─────────────────────────────────────────────────┘
```

### Data Flow

```
1. User Configuration
   ↓
2. API Key → Gemini Configuration
   ↓
3. Generate Question → Gemini API
   ↓
4. Parse JSON Response
   ↓
5. Display Question → User
   ↓
6. User Selects Answer
   ↓
7. Validate & Store Answer
   ↓
8. Update Score & Level
   ↓
9. Repeat 3-8 or Show Results
   ↓
10. Generate Analytics & PDF
```

### Key Classes & Functions

#### 1. GeminiQuestionGenerator
```python
- __init__(api_key)              # Initialize Gemini AI
- create_prompt(...)             # Create level-specific prompt
- generate_question(...)         # Generate and parse question
```

#### 2. AdaptiveLearningSystem
```python
- update_score(...)              # Update level based on answer
- get_next_level(...)            # Determine next difficulty level
- should_end_test(...)           # Check test completion criteria
- calculate_final_score(...)     # Compute overall performance
```

#### 3. UI Functions
```python
- init_session_state()           # Initialize all state variables
- display_question(...)          # Render question with options
- display_solution(...)          # Show answer explanation
- display_question_grid()        # Show progress grid
- display_level_progress()       # Show level & progress bar
- display_results()              # Show final analytics
```

#### 4. Navigation Functions
```python
- generate_next_question()       # Create new question
- handle_confirm_answer()        # Process answer confirmation
- handle_next_question()         # Move to next question
- handle_prev_question()         # Navigate to previous question
```

#### 5. Utility Functions
```python
- generate_pdf_report()          # Create PDF download
- main()                         # Application entry point
```

## State Management

### Session State Variables

```python
{
    'initialized': bool,                    # App initialization flag
    'api_key': str,                        # Gemini API key
    'age': int,                            # User age (5-10)
    'difficulty': str,                     # Starting difficulty
    'current_level': str,                  # Current difficulty level
    'sub_level': dict,                     # Sub-level for each difficulty
    'questions': list,                     # All generated questions
    'current_question_idx': int,           # Current question index
    'answers': dict,                       # User answers and metadata
    'time_tracker': dict,                  # Time tracking data
    'test_active': bool,                   # Test in progress flag
    'test_complete': bool,                 # Test completed flag
    'show_solution': bool,                 # Solution visibility flag
    'selected_option': str,                # Currently selected option
    'config_submitted': bool,              # Configuration locked flag
    'golden_question_reached': bool        # Golden question flag
}
```

## Question Generation Logic

### Difficulty Specifications

#### Easy Level
- **Operations**: Addition, Subtraction
- **Sub-level Progression**:
  - 1-3: Numbers 1-20, no carry/borrow
  - 4-6: Numbers 1-50, with carry/borrow
  - 7-10: Numbers 1-100, with carry/borrow

#### Medium Level
- **Operations**: All four operations
- **Sub-level Progression**:
  - 1-4: Decimals with addition/subtraction
  - 5-7: Simple multiplication (tables)
  - 8-10: Division and complex multiplication

#### Hard Level
- **Format**: Word problems only
- **Sub-level Progression**:
  - 1-3: Addition scenarios
  - 4-5: Subtraction scenarios
  - 6-8: Multiplication scenarios
  - 9-10: Division scenarios

#### Expert Level
- **Format**: Complex word problems
- **Sub-level Progression**: Each level combines different operations
  - Progressive complexity from 2 to 4 operations

#### Golden Question
- **Format**: Ultimate challenge
- **Operations**: All four operations combined
- **Language**: Most challenging but age-appropriate

## Performance Considerations

### Optimization Strategies

1. **Caching**: Session state caching for questions
2. **Lazy Loading**: Questions generated on-demand
3. **Efficient Rendering**: Minimal re-renders with st.rerun()
4. **API Rate Limiting**: One question at a time
5. **Memory Management**: Clean state on reset

### Scalability

- **Current**: Single-user local deployment
- **Potential**: Multi-user with database backend
- **API Limits**: Depends on Gemini quota
- **Storage**: Questions stored in session only

## Security Considerations

### Current Implementation
- ✅ API key input field (not stored)
- ✅ No user authentication required
- ✅ No persistent data storage
- ✅ Session-based state management
- ⚠️ API key visible in session state (local only)

### Production Recommendations
- Use Streamlit secrets management
- Implement user authentication
- Store API keys server-side
- Add rate limiting per user
- Implement HTTPS

## Testing Strategy

### Manual Testing Checklist
- ✅ Configuration submission
- ✅ Question generation for all levels
- ✅ Answer selection and confirmation
- ✅ Navigation (previous/next)
- ✅ Level progression
- ✅ Golden question trigger
- ✅ Results display
- ✅ PDF generation
- ✅ State persistence
- ✅ Error handling

### Edge Cases Handled
- ✅ Invalid API key
- ✅ Network errors
- ✅ JSON parsing errors
- ✅ Empty responses
- ✅ Browser refresh (state lost - expected)
- ✅ Multiple answer confirmations (prevented)

## Future Enhancements

### Planned Features
- [ ] User authentication system
- [ ] Progress persistence (database)
- [ ] Multiple test sessions
- [ ] Custom topic selection
- [ ] Parent/teacher dashboard
- [ ] Historical performance tracking
- [ ] Multiplayer mode
- [ ] Gamification elements
- [ ] Audio questions for younger kids
- [ ] Multi-language support

### Technical Improvements
- [ ] Unit tests
- [ ] Integration tests
- [ ] CI/CD pipeline
- [ ] Docker containerization
- [ ] Cloud deployment
- [ ] API response caching
- [ ] Offline mode
- [ ] Mobile app version

## Dependencies

### Core Dependencies
```
streamlit>=1.28.0          # Web framework
google-generativeai>=0.3.0 # AI integration
pandas>=2.0.0              # Data manipulation
plotly>=5.17.0             # Visualizations
reportlab>=4.0.0           # PDF generation
python-dateutil>=2.8.2     # Date utilities
```

### System Requirements
- Python 3.8+
- 4GB RAM (minimum)
- Internet connection
- Modern web browser

## Deployment Options

### Local Development
```bash
streamlit run app.py
```

### Streamlit Cloud
- Push to GitHub
- Connect in Streamlit Cloud
- Add secrets (API key)
- Deploy

### Docker
```bash
docker build -t adaptive-learning .
docker run -p 8501:8501 adaptive-learning
```

### Heroku
```bash
git push heroku master
```

## License & Credits

### License
This project is provided for educational purposes.

### Credits
- **AI Provider**: Google Gemini
- **Framework**: Streamlit
- **Visualization**: Plotly
- **PDF Generation**: ReportLab

## Contact & Support

### Resources
- 📖 **Documentation**: README.md
- 🚀 **Quick Start**: QUICKSTART.md
- 🔧 **Installation**: INSTALLATION.md
- 📁 **Repository**: Local Git

### Contributing
Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

**Project Status**: ✅ Complete and Ready for Use

**Last Updated**: November 2, 2025

**Maintainer**: Developed as per assignment requirements
