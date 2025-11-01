"""
AI-Powered Adaptive Learning App for Math Skills (Ages 5-10)
Features:
- Adaptive difficulty levels: Easy, Medium, Hard, Expert
- Sub-levels (1-10) within each difficulty level
- Rule-based scoring system
- Gemini AI for question generation
- Age-appropriate word problems
- Comprehensive analytics and PDF export
"""

import streamlit as st
import google.generativeai as genai
import json
import time
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.units import inch

# Page configuration
st.set_page_config(
    page_title="Adaptive Math Learning",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .level-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        margin: 0.5rem;
    }
    .easy { background-color: #90EE90; color: #000; }
    .medium { background-color: #FFD700; color: #000; }
    .hard { background-color: #FFA500; color: #000; }
    .expert { background-color: #FF4500; color: #fff; }
    .golden { background-color: #FFD700; color: #000; border: 3px solid #FF4500; }
    
    .question-tile {
        padding: 1rem;
        margin: 0.5rem;
        border-radius: 10px;
        text-align: center;
        cursor: pointer;
        transition: transform 0.2s;
    }
    .question-tile:hover {
        transform: scale(1.05);
    }
    .tile-unanswered { background-color: #D3D3D3; color: #000; }
    .tile-correct { background-color: #90EE90; color: #000; }
    .tile-incorrect { background-color: #FFB6C1; color: #000; }
    
    .option-button {
        width: 100%;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 8px;
        border: 2px solid #ddd;
        background-color: white;
        text-align: left;
        cursor: pointer;
        transition: all 0.3s;
    }
    .option-button:hover {
        background-color: #f0f0f0;
        border-color: #1f77b4;
    }
    .option-correct {
        background-color: #90EE90 !important;
        border-color: #28a745 !important;
    }
    .option-incorrect {
        background-color: #FFB6C1 !important;
        border-color: #dc3545 !important;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
def init_session_state():
    """Initialize all session state variables"""
    if 'initialized' not in st.session_state:
        st.session_state.initialized = True
        st.session_state.api_key = ""
        st.session_state.age = 5
        st.session_state.difficulty = "Easy"
        st.session_state.current_level = "Easy"
        st.session_state.sub_level = {
            "Easy": 1, "Medium": 1, "Hard": 1, "Expert": 1
        }
        st.session_state.questions = []
        st.session_state.current_question_idx = 0
        st.session_state.answers = {}
        st.session_state.time_tracker = {}
        st.session_state.test_active = False
        st.session_state.test_complete = False
        st.session_state.show_solution = False
        st.session_state.selected_option = None
        st.session_state.config_submitted = False
        st.session_state.golden_question_reached = False


init_session_state()


# Gemini AI Integration
class GeminiQuestionGenerator:
    """Generate questions using Google Gemini AI"""
    
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def create_prompt(self, level, sub_level, age, topic=None):
        """Create detailed prompt for question generation"""
        
        base_context = f"""
You are an expert math educator creating questions for a {age}-year-old child.
Current Difficulty Level: {level}
Sub-level: {sub_level}/10 (1 is easiest, 10 is hardest within this level)

CRITICAL: Respond ONLY with valid JSON. No additional text before or after.

Topics to cover: Addition, Subtraction, Multiplication, Division
"""
        
        if level == "Easy":
            prompt = base_context + f"""
For EASY Level (Sub-level {sub_level}/10):
- Focus on: Addition and Subtraction
- Sub-level 1-3: Simple problems without carry/borrow (numbers 1-20)
- Sub-level 4-6: Problems with carry/borrow (numbers 1-50)
- Sub-level 7-10: Larger numbers with carry/borrow (numbers 1-100)

Example for sub-level 1: "5 + 3 = ?"
Example for sub-level 5: "27 + 18 = ?"
Example for sub-level 9: "67 + 48 = ?"

Generate ONE multiple-choice question with:
- 4 options (A, B, C, D)
- Only ONE correct answer
- Question difficulty matching sub-level {sub_level}
- Age-appropriate language for {age}-year-old

Return JSON format:
{{
    "question": "The question text",
    "options": {{
        "A": "option 1",
        "B": "option 2",
        "C": "option 3",
        "D": "option 4"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Step-by-step explanation"
}}
"""
        
        elif level == "Medium":
            prompt = base_context + f"""
For MEDIUM Level (Sub-level {sub_level}/10):
- Sub-level 1-4: Addition/Subtraction with decimals (1-100)
- Sub-level 5-7: Simple multiplication (tables 1-10)
- Sub-level 8-10: Simple division or harder multiplication

Example for sub-level 2: "12.5 + 7.5 = ?"
Example for sub-level 6: "7 × 8 = ?"
Example for sub-level 9: "72 ÷ 8 = ?"

Generate ONE multiple-choice question matching sub-level {sub_level}.

Return JSON format:
{{
    "question": "The question text",
    "options": {{
        "A": "option 1",
        "B": "option 2",
        "C": "option 3",
        "D": "option 4"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Step-by-step explanation"
}}
"""
        
        elif level == "Hard":
            prompt = base_context + f"""
For HARD Level (Sub-level {sub_level}/10):
- All questions are WORD PROBLEMS with real-life scenarios
- Use age-appropriate language for {age}-year-old
- Sub-level 1-3: Addition word problems
- Sub-level 4-5: Subtraction word problems
- Sub-level 6-8: Multiplication word problems
- Sub-level 9-10: Division word problems

Example for sub-level 3: "Sarah has 15 apples. Her friend gives her 8 more apples. How many apples does Sarah have now?"
Example for sub-level 7: "A box contains 6 rows of candies. Each row has 9 candies. How many candies are in the box?"

Generate ONE word problem matching sub-level {sub_level}.

Return JSON format:
{{
    "question": "The word problem",
    "options": {{
        "A": "option 1",
        "B": "option 2",
        "C": "option 3",
        "D": "option 4"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Step-by-step explanation with reasoning"
}}
"""
        
        elif level == "Expert":
            operations_map = {
                1: "addition + subtraction",
                2: "subtraction + multiplication",
                3: "multiplication + division",
                4: "addition + division",
                5: "subtraction + division",
                6: "addition + multiplication",
                7: "addition + subtraction + multiplication",
                8: "subtraction + multiplication + division",
                9: "addition + multiplication + division",
                10: "addition + subtraction + division"
            }
            
            operations = operations_map.get(sub_level, "mixed operations")
            
            prompt = base_context + f"""
For EXPERT Level (Sub-level {sub_level}/10):
- Complex WORD PROBLEMS combining multiple operations: {operations}
- Age-appropriate but challenging scenarios for {age}-year-old
- Requires multi-step thinking

Example: "Tom has 24 marbles. He buys 12 more marbles and then divides all his marbles equally among 3 friends. How many marbles does each friend get?"

Generate ONE complex word problem using {operations}.

Return JSON format:
{{
    "question": "The complex word problem",
    "options": {{
        "A": "option 1",
        "B": "option 2",
        "C": "option 3",
        "D": "option 4"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Detailed step-by-step explanation"
}}
"""
        
        else:  # Golden Question
            prompt = base_context + """
For GOLDEN QUESTION (Ultimate Challenge):
- Most complex word problem combining ALL four operations: addition, subtraction, multiplication, division
- Confusing or tricky language appropriate for age
- Requires careful reading and multi-step problem solving
- Must be solvable by a smart child of this age

Example: "A bakery makes 48 cupcakes in the morning. They sell 15 cupcakes. Then they make 3 batches of 8 cupcakes each. If they pack all remaining cupcakes equally into 5 boxes, how many cupcakes are in each box?"

Generate ONE ultimate challenge word problem.

Return JSON format:
{{
    "question": "The ultimate word problem",
    "options": {{
        "A": "option 1",
        "B": "option 2",
        "C": "option 3",
        "D": "option 4"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Comprehensive step-by-step explanation"
}}
"""
        
        return prompt
    
    def generate_question(self, level, sub_level, age):
        """Generate a question using Gemini AI"""
        try:
            prompt = self.create_prompt(level, sub_level, age)
            response = self.model.generate_content(prompt)
            
            # Parse JSON response
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.startswith('```'):
                response_text = response_text[3:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            response_text = response_text.strip()
            
            question_data = json.loads(response_text)
            
            # Add metadata
            question_data['level'] = level
            question_data['sub_level'] = sub_level
            question_data['timestamp'] = time.time()
            
            return question_data
            
        except json.JSONDecodeError as e:
            st.error(f"Failed to parse AI response: {e}\nResponse: {response_text}")
            return None
        except Exception as e:
            st.error(f"Error generating question: {e}")
            return None


# Adaptive Learning Rule System
class AdaptiveLearningSystem:
    """Manage scoring, level progression, and adaptive difficulty"""
    
    @staticmethod
    def update_score(level, sub_level, is_correct):
        """Update sub-level based on answer correctness"""
        if is_correct:
            # Move to next sub-level or level
            if sub_level < 10:
                return level, sub_level + 1
            else:
                # Progress to next difficulty level
                next_level = AdaptiveLearningSystem.get_next_level(level)
                return next_level, 1
        else:
            # Stay at current sub-level (can implement regression if needed)
            return level, sub_level
    
    @staticmethod
    def get_next_level(current_level):
        """Get next difficulty level"""
        levels = ["Easy", "Medium", "Hard", "Expert"]
        try:
            current_idx = levels.index(current_level)
            if current_idx < len(levels) - 1:
                return levels[current_idx + 1]
            else:
                return "Golden"  # Final challenge
        except ValueError:
            return current_level
    
    @staticmethod
    def should_end_test(level, sub_level, golden_reached):
        """Determine if test should end"""
        if golden_reached:
            return True
        return False
    
    @staticmethod
    def calculate_final_score(answers):
        """Calculate overall performance metrics"""
        if not answers:
            return 0, 0, 0
        
        total = len(answers)
        correct = sum(1 for ans in answers.values() if ans.get('is_correct', False))
        accuracy = (correct / total) * 100 if total > 0 else 0
        
        return total, correct, accuracy


# Question Navigation and Display
def display_question(question, idx):
    """Display current question with options"""
    st.markdown(f"### Question {idx + 1}")
    st.markdown(f"**{question['question']}**")
    
    st.write("")  # Spacing
    
    # Display options
    options = question['options']
    
    for key, value in options.items():
        option_key = f"option_{idx}_{key}"
        
        # Determine button style
        button_class = "option-button"
        if st.session_state.show_solution and idx == st.session_state.current_question_idx:
            if key == question['correct_option']:
                button_class += " option-correct"
            elif key == st.session_state.selected_option:
                button_class += " option-incorrect"
        
        # Create button
        col1, col2 = st.columns([0.05, 0.95])
        with col1:
            st.write(f"**{key}.**")
        with col2:
            if st.button(value, key=option_key, use_container_width=True):
                if not st.session_state.show_solution:
                    st.session_state.selected_option = key
                    st.rerun()


def display_solution(question):
    """Display solution after answer is confirmed"""
    if st.session_state.show_solution and st.session_state.selected_option:
        st.markdown("---")
        
        is_correct = st.session_state.selected_option == question['correct_option']
        
        if is_correct:
            st.success("✅ Correct Answer!")
        else:
            st.error(f"❌ Incorrect. The correct answer is: **{question['correct_option']}**")
        
        st.markdown("### Solution")
        st.info(question['solution'])


def display_question_grid():
    """Display question grid on the right side"""
    st.markdown("### Question Progress")
    
    # Group questions by level
    levels = {}
    for i, q in enumerate(st.session_state.questions):
        level = q.get('level', 'Unknown')
        if level not in levels:
            levels[level] = []
        levels[level].append((i, q))
    
    # Display by level
    for level in ["Easy", "Medium", "Hard", "Expert", "Golden"]:
        if level in levels:
            st.markdown(f"**{level} Level**")
            
            # Create grid
            cols = st.columns(5)
            for idx, (q_idx, q) in enumerate(levels[level]):
                col = cols[idx % 5]
                
                # Determine tile class
                if q_idx in st.session_state.answers:
                    ans = st.session_state.answers[q_idx]
                    tile_class = "tile-correct" if ans.get('is_correct') else "tile-incorrect"
                elif q_idx <= st.session_state.current_question_idx:
                    tile_class = "tile-unanswered"
                else:
                    # Future questions - don't show
                    continue
                
                with col:
                    st.markdown(f'<div class="question-tile {tile_class}">Q{q_idx + 1}</div>', 
                              unsafe_allow_html=True)
            
            st.write("")  # Spacing


def display_level_progress():
    """Display current level and sub-level with progress bar"""
    level = st.session_state.current_level
    sub_level = st.session_state.sub_level.get(level, 1)
    
    # Level badge
    level_class = level.lower()
    st.markdown(f'<div class="level-badge {level_class}">{level} Level - Sub-level {sub_level}/10</div>', 
                unsafe_allow_html=True)
    
    # Progress bar
    progress = sub_level / 10
    st.progress(progress)


def generate_next_question():
    """Generate the next question based on current level and sub-level"""
    if not st.session_state.config_submitted:
        st.warning("Please configure settings first!")
        return None
    
    level = st.session_state.current_level
    sub_level = st.session_state.sub_level.get(level, 1)
    age = st.session_state.age
    
    # Check if golden question should be generated
    if level == "Expert" and sub_level > 10:
        level = "Golden"
        st.session_state.golden_question_reached = True
    
    generator = GeminiQuestionGenerator(st.session_state.api_key)
    
    with st.spinner("Generating next question..."):
        question = generator.generate_question(level, sub_level, age)
    
    if question:
        st.session_state.questions.append(question)
        return question
    else:
        st.error("Failed to generate question. Please try again.")
        return None


def handle_confirm_answer():
    """Handle answer confirmation"""
    if st.session_state.selected_option is None:
        st.warning("Please select an option first!")
        return
    
    if st.session_state.show_solution:
        st.warning("Answer already confirmed!")
        return
    
    idx = st.session_state.current_question_idx
    question = st.session_state.questions[idx]
    
    # Record answer
    is_correct = st.session_state.selected_option == question['correct_option']
    
    st.session_state.answers[idx] = {
        'question': question['question'],
        'selected': st.session_state.selected_option,
        'correct': question['correct_option'],
        'is_correct': is_correct,
        'level': question['level'],
        'sub_level': question['sub_level'],
        'time': time.time() - question['timestamp']
    }
    
    # Update score and level
    new_level, new_sub_level = AdaptiveLearningSystem.update_score(
        question['level'],
        question['sub_level'],
        is_correct
    )
    
    st.session_state.current_level = new_level
    st.session_state.sub_level[new_level] = new_sub_level
    
    # Show solution
    st.session_state.show_solution = True
    st.rerun()


def handle_next_question():
    """Handle moving to next question"""
    if not st.session_state.show_solution:
        st.warning("Please confirm your answer first!")
        return
    
    # Check if test should end
    if st.session_state.golden_question_reached and st.session_state.show_solution:
        st.session_state.test_complete = True
        st.rerun()
        return
    
    # Move to next question
    st.session_state.current_question_idx += 1
    st.session_state.show_solution = False
    st.session_state.selected_option = None
    
    # Check if need to generate new question
    if st.session_state.current_question_idx >= len(st.session_state.questions):
        generate_next_question()
    
    st.rerun()


def handle_prev_question():
    """Handle moving to previous question"""
    if st.session_state.current_question_idx > 0:
        st.session_state.current_question_idx -= 1
        
        # Load previous answer
        idx = st.session_state.current_question_idx
        if idx in st.session_state.answers:
            st.session_state.show_solution = True
            st.session_state.selected_option = st.session_state.answers[idx]['selected']
        else:
            st.session_state.show_solution = False
            st.session_state.selected_option = None
        
        st.rerun()


# Results and Analytics
def display_results():
    """Display comprehensive test results"""
    st.markdown('<div class="main-header">🎉 Test Complete! 🎉</div>', unsafe_allow_html=True)
    
    # Calculate metrics
    total, correct, accuracy = AdaptiveLearningSystem.calculate_final_score(st.session_state.answers)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Questions", total)
    with col2:
        st.metric("Correct Answers", correct)
    with col3:
        st.metric("Accuracy", f"{accuracy:.1f}%")
    with col4:
        highest_level = st.session_state.current_level
        st.metric("Highest Level", highest_level)
    
    # Performance by level
    st.markdown("### Performance by Difficulty Level")
    
    level_stats = {}
    for ans in st.session_state.answers.values():
        level = ans['level']
        if level not in level_stats:
            level_stats[level] = {'correct': 0, 'total': 0}
        level_stats[level]['total'] += 1
        if ans['is_correct']:
            level_stats[level]['correct'] += 1
    
    # Create bar chart
    levels = list(level_stats.keys())
    accuracies = [(level_stats[l]['correct'] / level_stats[l]['total'] * 100) 
                  for l in levels]
    
    fig = go.Figure(data=[
        go.Bar(x=levels, y=accuracies, marker_color=['#90EE90', '#FFD700', '#FFA500', '#FF4500'])
    ])
    fig.update_layout(
        title="Accuracy by Difficulty Level",
        xaxis_title="Difficulty Level",
        yaxis_title="Accuracy (%)",
        yaxis_range=[0, 100]
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Time analysis
    st.markdown("### Time Analysis")
    
    times = [ans['time'] for ans in st.session_state.answers.values()]
    questions = [f"Q{i+1}" for i in range(len(times))]
    correctness = [ans['is_correct'] for ans in st.session_state.answers.values()]
    colors = ['green' if c else 'red' for c in correctness]
    
    fig2 = go.Figure(data=[
        go.Bar(x=questions, y=times, marker_color=colors)
    ])
    fig2.update_layout(
        title="Time Taken per Question (Green = Correct, Red = Incorrect)",
        xaxis_title="Question",
        yaxis_title="Time (seconds)"
    )
    st.plotly_chart(fig2, use_container_width=True)
    
    # Detailed question review
    st.markdown("### Detailed Question Review")
    
    for idx, ans in st.session_state.answers.items():
        with st.expander(f"Question {idx + 1} - {'✅ Correct' if ans['is_correct'] else '❌ Incorrect'}"):
            question = st.session_state.questions[idx]
            st.markdown(f"**Question:** {ans['question']}")
            st.markdown(f"**Your Answer:** {ans['selected']}")
            st.markdown(f"**Correct Answer:** {ans['correct']}")
            st.markdown(f"**Level:** {ans['level']} (Sub-level {ans['sub_level']})")
            st.markdown(f"**Time:** {ans['time']:.1f} seconds")
            st.markdown(f"**Solution:** {question['solution']}")


def generate_pdf_report():
    """Generate PDF report of all questions and answers"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='blue',
        spaceAfter=30,
        alignment=1  # Center
    )
    story.append(Paragraph("Adaptive Math Learning - Test Report", title_style))
    story.append(Spacer(1, 0.5*inch))
    
    # Summary
    total, correct, accuracy = AdaptiveLearningSystem.calculate_final_score(st.session_state.answers)
    summary_text = f"""
    <b>Test Summary</b><br/>
    Total Questions: {total}<br/>
    Correct Answers: {correct}<br/>
    Accuracy: {accuracy:.1f}%<br/>
    Highest Level Reached: {st.session_state.current_level}<br/>
    Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    """
    story.append(Paragraph(summary_text, styles['Normal']))
    story.append(Spacer(1, 0.5*inch))
    
    # Questions and answers
    for idx, ans in st.session_state.answers.items():
        question = st.session_state.questions[idx]
        
        # Question header
        q_header = f"<b>Question {idx + 1}</b> [{ans['level']} - Sub-level {ans['sub_level']}]"
        story.append(Paragraph(q_header, styles['Heading2']))
        
        # Question text
        story.append(Paragraph(f"<b>Q:</b> {question['question']}", styles['Normal']))
        story.append(Spacer(1, 0.1*inch))
        
        # Options
        for key, value in question['options'].items():
            marker = "✓" if key == question['correct_option'] else ""
            user_marker = "→" if key == ans['selected'] else ""
            option_text = f"{user_marker} {marker} <b>{key}.</b> {value}"
            story.append(Paragraph(option_text, styles['Normal']))
        
        story.append(Spacer(1, 0.1*inch))
        
        # Result
        result = "✅ Correct" if ans['is_correct'] else f"❌ Incorrect (Correct: {ans['correct']})"
        story.append(Paragraph(f"<b>Result:</b> {result}", styles['Normal']))
        
        # Solution
        story.append(Paragraph(f"<b>Solution:</b> {question['solution']}", styles['Normal']))
        
        story.append(Spacer(1, 0.3*inch))
        story.append(PageBreak())
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


# Main Application
def main():
    """Main application logic"""
    
    st.markdown('<div class="main-header">🎓 AI-Powered Adaptive Math Learning</div>', 
                unsafe_allow_html=True)
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        if not st.session_state.config_submitted:
            api_key = st.text_input("Gemini API Key", type="password", 
                                    value=st.session_state.api_key)
            age = st.slider("Child's Age", 5, 10, st.session_state.age)
            difficulty = st.selectbox("Starting Difficulty", 
                                     ["Easy", "Medium", "Hard"],
                                     index=0)
            
            if st.button("Start Test", type="primary", use_container_width=True):
                if not api_key:
                    st.error("Please enter your Gemini API key!")
                else:
                    st.session_state.api_key = api_key
                    st.session_state.age = age
                    st.session_state.difficulty = difficulty
                    st.session_state.current_level = difficulty
                    st.session_state.config_submitted = True
                    st.session_state.test_active = True
                    
                    # Generate first question
                    generate_next_question()
                    st.rerun()
        else:
            st.success("✅ Configuration Locked")
            st.markdown(f"**Age:** {st.session_state.age}")
            st.markdown(f"**Starting Level:** {st.session_state.difficulty}")
            
            if st.button("Reset Test", use_container_width=True):
                # Reset all state
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()
        
        st.markdown("---")
        st.markdown("""
        ### About
        This adaptive learning app uses AI to:
        - Generate age-appropriate math questions
        - Adapt difficulty based on performance
        - Track progress across 4 difficulty levels
        - Provide detailed analytics
        """)
    
    # Main content area
    if not st.session_state.config_submitted:
        # Welcome screen
        st.info("👈 Please configure the settings in the sidebar to begin!")
        
        st.markdown("""
        ### Features:
        - 🎯 **Adaptive Difficulty**: Questions adjust based on your performance
        - 📊 **4 Levels + Golden Question**: Easy → Medium → Hard → Expert → Golden
        - 🔢 **10 Sub-levels**: Each difficulty level has 10 progressive sub-levels
        - 🧮 **Comprehensive Topics**: Addition, Subtraction, Multiplication, Division
        - 📈 **Real-time Progress Tracking**: See your improvement as you go
        - 📄 **PDF Export**: Download complete test report
        
        ### How it works:
        1. Configure your settings (age, starting difficulty)
        2. Answer questions one at a time
        3. Get instant feedback and solutions
        4. Progress automatically to harder levels
        5. Review comprehensive results at the end
        """)
    
    elif st.session_state.test_complete:
        # Show results
        display_results()
        
        # PDF download button
        if st.button("📄 Download PDF Report", type="primary", use_container_width=True):
            pdf_buffer = generate_pdf_report()
            st.download_button(
                label="💾 Download PDF",
                data=pdf_buffer,
                file_name=f"math_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    
    else:
        # Active test
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Main question area
            if st.session_state.questions:
                # Level progress
                display_level_progress()
                st.markdown("---")
                
                # Current question
                idx = st.session_state.current_question_idx
                if idx < len(st.session_state.questions):
                    question = st.session_state.questions[idx]
                    
                    display_question(question, idx)
                    
                    # Action buttons
                    st.markdown("---")
                    btn_col1, btn_col2, btn_col3 = st.columns([1, 1, 1])
                    
                    with btn_col1:
                        if st.button("⬅️ Previous", disabled=(idx == 0), 
                                   use_container_width=True):
                            handle_prev_question()
                    
                    with btn_col2:
                        if not st.session_state.show_solution:
                            if st.button("✅ Confirm", type="primary", 
                                       use_container_width=True):
                                handle_confirm_answer()
                    
                    with btn_col3:
                        button_text = "🏁 Submit" if (st.session_state.golden_question_reached 
                                                      and st.session_state.show_solution) else "Next ➡️"
                        
                        if st.button(button_text, type="primary", 
                                   disabled=not st.session_state.show_solution,
                                   use_container_width=True):
                            handle_next_question()
                    
                    # Display solution if confirmed
                    display_solution(question)
        
        with col2:
            # Question grid
            display_question_grid()


if __name__ == "__main__":
    main()
