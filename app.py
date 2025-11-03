import streamlit as st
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

# Import the NEW Google Gen AI SDK
from google import genai
from google.genai import types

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
        transition: all 0.3s;
        min-width: 60px;
        min-height: 60px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        font-size: 1.1rem;
    }
    .question-tile:hover {
        transform: scale(1.1);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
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
    .option-selected {
        background-color: #E3F2FD !important;
        border-color: #1f77b4 !important;
        border-width: 3px !important;
        font-weight: bold;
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
        # New: Track questions per level (12 per level)
        st.session_state.level_question_count = {
            "Easy": 0, "Medium": 0, "Hard": 0, "Expert": 0
        }
        st.session_state.level_correct_count = {
            "Easy": 0, "Medium": 0, "Hard": 0, "Expert": 0
        }
        st.session_state.max_questions_per_level = 12
        st.session_state.test_failed = False
        st.session_state.question_signatures = set()  # Track question signatures to prevent duplicates


init_session_state()


# Gemini AI Integration
class GeminiQuestionGenerator:
    """Generate questions using Google Gemini AI"""
    
    def __init__(self, api_key: str):
        # Create client with the Google Gen AI SDK
        self.client = genai.Client(api_key=api_key)
        self.model_name = 'gemini-2.5-flash'  # Latest model
    
    def _extract_math_signature(self, question_text):
        """
        Extract mathematical signature from question to detect duplicates.
        Converts question to normalized form to catch equivalent problems.
        Example: "7 + 5 = ?" and "Sarah has 7 apples and gets 5 more" both become "7+5"
        Handles decimals and negatives: "(-5.5) + 8.2 = ?" becomes "5.5+8.2-+"
        """
        import re
        
        # Extract all numbers from the question (including decimals and negatives)
        numbers = re.findall(r'-?\d+\.?\d*', question_text)
        
        # Extract operators (handle both text and symbols)
        operators = []
        question_lower = question_text.lower()
        
        # Map common words/symbols to standardized operators
        if any(op in question_text for op in ['+', 'plus', 'add', 'sum', 'total', 'gets', 'more']):
            operators.append('+')
        if any(op in question_text for op in ['-', 'minus', 'subtract', 'less', 'gives away', 'eats', 'left']):
            operators.append('-')
        if any(op in question_text for op in ['×', '*', 'x', 'multiply', 'times', 'each', 'per', 'rows']):
            operators.append('*')
        if any(op in question_text for op in ['÷', '/', 'divide', 'split', 'share', 'equally']):
            operators.append('/')
        
        # Create signature: sorted numbers + sorted operators
        # This catches both "7+5" and "5+7" as duplicates (if desired)
        # For now, we'll keep order to allow "7-5" and "5-7" as different
        signature = ''.join(numbers) + ''.join(sorted(set(operators)))
        
        return signature
    
    def _is_duplicate_question(self, signature):
        """Check if this question signature already exists"""
        if not hasattr(st.session_state, 'question_signatures'):
            st.session_state.question_signatures = set()
        
        return signature in st.session_state.question_signatures
    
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
            # Determine the exact type of question based on sub-level
            if sub_level <= 2:
                operation = "addition"
                difficulty_desc = "single digit addition without carry (numbers 1-9)"
                example = "3 + 5"
            elif sub_level <= 4:
                operation = "subtraction"
                difficulty_desc = "single digit subtraction without borrow (numbers 1-9)"
                example = "8 - 3"
            elif sub_level <= 6:
                operation = "addition"
                difficulty_desc = "two-digit addition with carry (numbers 10-50)"
                example = "27 + 18"
            elif sub_level <= 8:
                operation = "subtraction"
                difficulty_desc = "two-digit subtraction with borrow (numbers 10-50)"
                example = "45 - 28"
            else:
                operation = "addition or subtraction"
                difficulty_desc = "larger number addition/subtraction with carry/borrow (numbers 50-99)"
                example = "67 + 48"
            
            prompt = base_context + f"""
EASY LEVEL - Sub-level {sub_level}/10

ABSOLUTE REQUIREMENT: Generate ONLY a mathematical expression. NO stories. NO context. NO words.

Format MUST be: "number operator number = ?"
Example: "{example} = ?"

IMPORTANT: Use DIFFERENT numbers than the example. Generate varied, unique numbers.

Current focus: {operation}
Difficulty: {difficulty_desc}

WRONG (DO NOT DO THIS): "Sarah has 5 apples and gets 3 more. How many apples does she have?"
CORRECT: "5 + 3 = ?"

WRONG (DO NOT DO THIS): "If Tom has 8 candies and eats 3, how many are left?"
CORRECT: "8 - 3 = ?"

Generate a {operation} problem: {difficulty_desc}

Your question MUST:
1. Start with a number
2. Have an operator (+ or -)
3. Have another number
4. End with "= ?"
5. Have NO words except numbers and operators

Return ONLY valid JSON:
{{
    "question": "{example} = ?",
    "options": {{
        "A": "number",
        "B": "number",
        "C": "number",
        "D": "number"
    }},
    "correct_option": "A",
    "solution": "Brief calculation"
}}
"""
        
        elif level == "Medium":
            # Check if child is old enough for negative numbers (age 8+)
            use_advanced = age >= 8
            
            # Determine the exact type of question based on sub-level
            if sub_level <= 2:
                if use_advanced:
                    operation = "addition with negative numbers, decimals, or expressions"
                    difficulty_desc = "addition with negative numbers, decimals, or simple expressions like '5.5 + 3 - 2' or '(-5) + 8.2'"
                    example = "(-5.5) + 8" if sub_level == 1 else "7.5 + 4 - 3.2"
                    operator_symbol = "+, -"
                else:
                    operation = "addition"
                    difficulty_desc = "decimal addition (numbers 0-50)"
                    example = "12.5 + 7.5"
                    operator_symbol = "+"
            elif sub_level <= 4:
                if use_advanced:
                    operation = "subtraction with negative numbers, decimals, or expressions"
                    difficulty_desc = "subtraction with negative numbers, decimals, or expressions like '10.5 - 3 + 2' or '12 - (-3.5)'"
                    example = "12.5 - (-3)" if sub_level == 3 else "15.8 - 4.2 + 2"
                    operator_symbol = "+, -"
                else:
                    operation = "subtraction"
                    difficulty_desc = "decimal subtraction (numbers 0-50)"
                    example = "25.8 - 13.4"
                    operator_symbol = "-"
            elif sub_level <= 6:
                if use_advanced:
                    operation = "multiplication with negative numbers, decimals, or simple expressions"
                    difficulty_desc = "multiplication with negative numbers, decimals, or expressions like '4.5 × 3 + 2' or '(-6) × 2.5'"
                    example = "(-6) × 2.5" if sub_level == 5 else "3.5 × 5 + 2"
                    operator_symbol = "×, +, -"
                else:
                    operation = "multiplication"
                    difficulty_desc = "simple multiplication tables (1-12)"
                    example = "7 × 8"
                    operator_symbol = "×"
            elif sub_level <= 8:
                if use_advanced:
                    operation = "division with negative numbers, decimals, or mixed operations"
                    difficulty_desc = "division with negative numbers, decimals, or expressions like '20.5 ÷ 4 + 3' or '(-24) ÷ 2.5'"
                    example = "(-24) ÷ 4" if sub_level == 7 else "18.6 ÷ 3 + 2.5"
                    operator_symbol = "÷, ×, +, -"
                else:
                    operation = "multiplication"
                    difficulty_desc = "harder multiplication (two-digit × single-digit)"
                    example = "24 × 6"
                    operator_symbol = "×"
            else:
                if use_advanced:
                    operation = "complex expressions with all operations, decimals, and negatives"
                    difficulty_desc = "expressions mixing all operations with decimals and negatives: '15.5 + 6 ÷ 3 - 2.5' or '(-5.5) × 2 + 15 ÷ 3'"
                    example = "20.5 - 8 ÷ 2 + 3.5" if sub_level == 9 else "(-5.5) × 2 + 15 ÷ 3"
                    operator_symbol = "÷, ×, +, -"
                else:
                    operation = "division or advanced multiplication"
                    difficulty_desc = "division or complex multiplication"
                    example = "144 ÷ 12"
                    operator_symbol = "÷ or ×"
            
            if use_advanced:
                prompt = base_context + f"""
MEDIUM LEVEL - Sub-level {sub_level}/10 (Advanced for Age {age})

ABSOLUTE REQUIREMENT: Generate ONLY a mathematical expression. NO stories. NO context. NO words.

Format: "expression = ?"
Example: "{example} = ?"

IMPORTANT: Use DIFFERENT numbers than the example. Generate varied, unique numbers.

Current focus: {operation}
Difficulty: {difficulty_desc}

SPECIAL RULES FOR AGE {age}:
- Can use NEGATIVE NUMBERS: (-5), (-12), (-3.5), etc.
- Can use DECIMAL NUMBERS: 5.5, 12.25, 8.75, etc.
- Can combine NEGATIVE and DECIMAL: (-5.5), (-12.25), etc.
- Can use EXPRESSIONS with multiple operations: "5.5 + 3 - 2 = ?", "12 ÷ 4 + 5.5 = ?"
- Follow order of operations (multiplication/division before addition/subtraction)

CORRECT EXAMPLES for sub-level {sub_level}:
- Negative addition: "(-8) + 12 = ?" or "(-5.5) + 8.2 = ?"
- Negative subtraction: "15 - (-6) = ?" or "12.5 - (-3.5) = ?"
- Negative multiplication: "(-4) × 7 = ?" or "(-2.5) × 6 = ?"
- Negative division: "(-20) ÷ 5 = ?" or "(-15.5) ÷ 2.5 = ?"
- Decimal expression: "10.5 + 6.2 - 4 = ?"
- Expression with decimals: "18.6 ÷ 3 + 7.5 = ?"
- Complex with negatives and decimals: "(-5.5) × 2 + 10.5 = ?"

WRONG (DO NOT DO THIS): "Tom has -5 dollars and gets 8 dollars. How much does he have?"
CORRECT: "(-5) + 8 = ?"

Generate a {operation} problem: {difficulty_desc}

Your question MUST:
1. Be a mathematical expression with numbers and operators
2. Can include negative numbers in parentheses: (-5), (-12)
3. Can combine operations: +, -, ×, ÷
4. End with "= ?"
5. Have NO words, NO stories, ONLY numbers and math symbols

Return ONLY valid JSON:
{{
    "question": "{example} = ?",
    "options": {{
        "A": "number",
        "B": "number",
        "C": "number",
        "D": "number"
    }},
    "correct_option": "A",
    "solution": "Step-by-step calculation following order of operations"
}}
"""
            else:
                prompt = base_context + f"""
MEDIUM LEVEL - Sub-level {sub_level}/10

ABSOLUTE REQUIREMENT: Generate ONLY a mathematical expression. NO stories. NO context. NO words.

Format MUST be: "number operator number = ?"
Example: "{example} = ?"

IMPORTANT: Use DIFFERENT numbers than the example. Generate varied, unique numbers.

Current focus: {operation}
Difficulty: {difficulty_desc}

WRONG (DO NOT DO THIS): "A shop has 12.5 kg of apples and receives 7.5 kg more. How much in total?"
CORRECT: "12.5 + 7.5 = ?"

WRONG (DO NOT DO THIS): "If there are 7 boxes with 8 items each, how many items total?"
CORRECT: "7 × 8 = ?"

WRONG (DO NOT DO THIS): "Share 144 candies among 12 children equally. How many each?"
CORRECT: "144 ÷ 12 = ?"

Generate a {operation} problem: {difficulty_desc}

Your question MUST:
1. Start with a number (can include decimals)
2. Have ONLY an operator ({operator_symbol})
3. Have another number
4. End with "= ?"
5. Have NO words, NO stories, ONLY numbers and math symbols

Return ONLY valid JSON:
{{
    "question": "{example} = ?",
    "options": {{
        "A": "number",
        "B": "number",
        "C": "number",
        "D": "number"
    }},
    "correct_option": "A",
    "solution": "Brief calculation"
}}
"""
        
        elif level == "Hard":
            use_advanced = age >= 8
            
            if use_advanced and sub_level <= 3:
                # Sub-levels 1-3: Simple expressions or negative numbers for ages 8-10
                prompt = base_context + f"""
For HARD Level (Sub-level {sub_level}/10) - Age {age} Advanced:
- Generate DIRECT MATHEMATICAL EXPRESSIONS (not word problems)
- Can include NEGATIVE NUMBERS, DECIMAL NUMBERS, and SIMPLE EXPRESSIONS
- Can combine negatives with decimals: (-5.5), (-12.25)
- Use easy-to-understand expressions suitable for age {age}
- IMPORTANT: Create UNIQUE expressions with DIFFERENT numbers. Avoid repetition.

Sub-level 1: Simple expressions with addition and subtraction (with decimals)
  Example: "8.5 + 5 - 3.2 = ?" or "(-2.5) + 7 = ?"

Sub-level 2: Expressions with negative numbers and decimals
  Example: "12.5 - (-4) = ?" or "(-3.5) + (-5.2) = ?"

Sub-level 3: Mixed operations with decimals (addition, subtraction, multiplication)
  Example: "6.5 × 2 + 4 = ?" or "15.5 - 3 × 2 = ?" (follow order of operations)

CRITICAL: 
- Generate ONLY mathematical expressions, NOT word problems
- Use negative numbers in parentheses: (-5), (-8), (-3.5)
- Use decimal numbers: 5.5, 12.25, 8.75
- Can combine negatives and decimals: (-5.5), (-12.25)
- Can combine 2-3 operations
- Must follow order of operations (×,÷ before +,-)
- End with "= ?"

Generate ONE expression matching sub-level {sub_level}.

Return JSON format:
{{
    "question": "Mathematical expression like '8.5 + 5 - 3.2 = ?' or '(-6) × 2.5 + 5 = ?'",
    "options": {{
        "A": "number",
        "B": "number",
        "C": "number",
        "D": "number"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Step-by-step calculation following order of operations"
}}
"""
            elif use_advanced and sub_level >= 4:
                # Sub-levels 4-10: Harder expressions for ages 8-10
                prompt = base_context + f"""
For HARD Level (Sub-level {sub_level}/10) - Age {age} Advanced:
- Generate COMPLEX MATHEMATICAL EXPRESSIONS (not word problems)
- Include NEGATIVE NUMBERS, DECIMAL NUMBERS, and MULTIPLE OPERATIONS
- Can combine negatives with decimals: (-5.5), (-12.25)
- Harder than sub-levels 1-3, but still age-appropriate
- IMPORTANT: Create UNIQUE expressions with DIFFERENT numbers. Avoid repetition.

Sub-level 4-5: Expressions with multiplication and division (with decimals)
  Example: "20.5 ÷ 4 × 3 = ?" or "(-8) × 2.5 + 10 = ?"

Sub-level 6-7: Complex expressions with all four operations and decimals
  Example: "24.5 ÷ 6 + 5 × 2 = ?" or "15.5 - (-3) × 2 = ?"

Sub-level 8-10: Very complex expressions with negative numbers and decimals
  Example: "(-4.5) × 3 + 18 ÷ 6 - 2 = ?" or "30 ÷ (-5) + 8.5 × 2 = ?"

CRITICAL: 
- Generate ONLY mathematical expressions, NOT word problems
- Use negative numbers in parentheses: (-5), (-12), (-3.5)
- Use decimal numbers: 5.5, 12.25, 8.75
- Can combine negatives and decimals: (-5.5), (-12.25)
- Combine 3-4 operations
- Must follow order of operations (×,÷ before +,-)
- Make it challenging but solvable for age {age}
- End with "= ?"

Generate ONE complex expression matching sub-level {sub_level}.

Return JSON format:
{{
    "question": "Complex expression like '20.5 ÷ 4 + 3 × 2 - 1 = ?' or '(-6) × 2.5 + 15 ÷ 3 = ?'",
    "options": {{
        "A": "number",
        "B": "number",
        "C": "number",
        "D": "number"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Detailed step-by-step calculation following order of operations"
}}
"""
            else:
                # Ages 5-7: Regular word problems
                prompt = base_context + f"""
For HARD Level (Sub-level {sub_level}/10):
- All questions are SHORT WORD PROBLEMS with real-life scenarios
- Use simple language that {age}-year-old children can understand
- Each question uses ONLY ONE operation (addition OR subtraction OR multiplication OR division)
- IMPORTANT: Create UNIQUE scenarios with DIFFERENT numbers and contexts. Avoid repetition.
- Progressively change operation type as sub-level increases:

Sub-level 1-2: ADDITION word problems only
  Example: "Sarah has 12 candies. Her friend gives her 8 more candies. How many candies does Sarah have now?"

Sub-level 3-4: SUBTRACTION word problems only
  Example: "Tom has 25 marbles. He gives 9 marbles to his friend. How many marbles does Tom have left?"

Sub-level 5-7: MULTIPLICATION word problems only
  Example: "A box contains 6 rows of cookies. Each row has 8 cookies. How many cookies are in the box?"

Sub-level 8-10: DIVISION word problems only
  Example: "Anna has 36 stickers. She wants to share them equally among 4 friends. How many stickers does each friend get?"

CRITICAL: 
- Use SHORT sentences that kids can easily understand
- Each problem should involve ONLY ONE operation
- Make the scenario relatable to children (toys, candies, games, etc.)

Generate ONE word problem matching sub-level {sub_level}.

Return JSON format:
{{
    "question": "The short word problem",
    "options": {{
        "A": "number",
        "B": "number",
        "C": "number",
        "D": "number"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Step-by-step explanation with reasoning"
}}
"""
        
        elif level == "Expert":
            use_advanced = age >= 8
            
            if use_advanced:
                # For ages 8-10: Use expressions with negative numbers and decimals instead of word problems
                operations_map = {
                    1: ("addition + subtraction with negatives and decimals", "(-8.5) + 15 - 4.2 = ?"),
                    2: ("subtraction + multiplication with negatives and decimals", "20.5 - 3 × 4 = ?" or "(-2.5) × 5 + 8 = ?"),
                    3: ("multiplication + division with negatives and decimals", "(-12.5) ÷ 2.5 × 4 = ?" or "8.5 × 2 ÷ 4 = ?"),
                    4: ("addition + division with negatives and decimals", "18.6 + 6 ÷ 3 = ?" or "(-15.5) ÷ 5 + 10 = ?"),
                    5: ("subtraction + division with negatives and decimals", "24.8 - 12 ÷ 4 = ?" or "30 ÷ (-6) - 2.5 = ?"),
                    6: ("addition + multiplication with negatives and decimals", "(-4.5) × 3 + 15 = ?" or "6.5 + 5 × 2 = ?"),
                    7: ("addition + subtraction + multiplication with decimals", "(-3.5) × 4 + 10.5 - 5 = ?" or "15.5 + 6 - 2 × 3 = ?"),
                    8: ("subtraction + multiplication + division with decimals", "36.5 ÷ 4 - 2 × 3 = ?" or "(-20) ÷ 5 × 2.5 + 8 = ?"),
                    9: ("addition + multiplication + division with decimals", "24.5 ÷ 6 + 5 × 2 - 3 = ?" or "(-8.5) × 2 + 20 ÷ 4 = ?"),
                    10: ("all four operations with negatives and decimals", "(-15.5) ÷ 2.5 + 6 × 2 - 4 = ?" or "18.5 + (-4) × 3 ÷ 2 = ?")
                }
                
                operations, example = operations_map.get(sub_level, ("mixed operations", ""))
                
                prompt = base_context + f"""
For EXPERT Level (Sub-level {sub_level}/10) - Age {age} Advanced:
- Generate COMPLEX MATHEMATICAL EXPRESSIONS with negative numbers and decimals
- NO word problems - only direct mathematical expressions
- Can combine negative numbers with decimals: (-5.5), (-12.25)
- Combine multiple operations: {operations}
- Must follow order of operations (×,÷ before +,-)
- CRITICAL: Create UNIQUE expressions with DIFFERENT numbers. Avoid repetition.

IMPORTANT: Generate an expression that uses EXACTLY these operations: {operations}

Example structure for sub-level {sub_level}: "{example}"

The expression MUST:
1. Combine exactly these operations: {operations}
2. Include negative numbers in parentheses: (-5), (-12), (-3.5)
3. Include decimal numbers: 5.5, 12.25, 8.75
4. Can combine negatives and decimals: (-5.5), (-12.25)
5. Use 3-4 operations total
6. Follow order of operations
7. End with "= ?"
8. Be challenging but solvable for age {age}

CORRECT EXAMPLES:
- "(-6.5) × 3 + 18 ÷ 2 = ?"
- "24.5 - (-4) × 2 + 10 = ?"
- "30 ÷ (-5) + 8.5 × 2 - 3 = ?"
- "(-15.5) ÷ 2.5 + 6 × 2 = ?"

WRONG: Word problems or story contexts
CORRECT: Pure mathematical expressions with negative numbers and decimals

Generate ONE complex expression using {operations}.

Return JSON format:
{{
    "question": "Complex mathematical expression like '(-8.5) × 2 + 20 ÷ 4 - 3 = ?' or '24.5 ÷ 6 + 5 × 2 - 3 = ?'",
    "options": {{
        "A": "number",
        "B": "number",
        "C": "number",
        "D": "number"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Detailed step-by-step showing order of operations: 1) Multiply/Divide first, 2) Then Add/Subtract left to right"
}}
"""
            else:
                # For ages 5-7: Regular word problems
                operations_map = {
                    1: ("addition + subtraction", "Tom has 15 apples. He gets 8 more apples and then gives away 6 apples. How many apples does Tom have now?"),
                    2: ("subtraction + multiplication", "Sarah has 30 candies. She eats 6 candies and then puts the rest into 4 equal groups. How many candies are in each group?"),
                    3: ("multiplication + division", "A baker makes 5 trays with 12 cookies each. He then packs all the cookies equally into 6 boxes. How many cookies are in each box?"),
                    4: ("addition + division", "John has 18 marbles. His friend gives him 12 more marbles. They share all marbles equally between them. How many marbles does each person get?"),
                    5: ("subtraction + division", "Anna has 48 stickers. She gives 12 stickers to her sister and then divides the remaining stickers equally among 4 friends. How many stickers does each friend get?"),
                    6: ("addition + multiplication", "Mike has 8 toy cars. His dad gives him 4 more cars. He then puts all his cars into 3 equal groups. How many cars are in each group? (Wait - this should multiply!) Mike has 8 toy cars. His dad gives him 4 more. If Mike organizes them in 3 rows with equal cars, how many total if we count by 3s? Let me fix: Mike has 8 pencils. He buys 7 more pencils. Then his teacher gives him 2 times that amount. How many pencils does he have?"),
                    7: ("addition + subtraction + multiplication", "Lisa has 10 dolls. She gets 6 more dolls and then gives away 4 dolls. She now wants to buy 2 times more dolls. How many dolls will she have in total?"),
                    8: ("subtraction + multiplication + division", "A store has 50 toys. They sell 14 toys. Then they receive 3 boxes with 8 toys each. If they arrange all remaining toys equally on 4 shelves, how many toys are on each shelf?"),
                    9: ("addition + multiplication + division", "Peter has 12 books. He gets 8 more books. He then receives 2 sets of 5 books each. If he arranges all books equally on 3 shelves, how many books are on each shelf?"),
                    10: ("addition + subtraction + division", "Emma has 25 stickers. She gets 15 more stickers, then gives 10 stickers to her friend. If she shares the remaining stickers equally with 2 other friends (3 people total), how many stickers does each person get?")
                }
                
                operations, example = operations_map.get(sub_level, ("mixed operations", ""))

                prompt = base_context + f"""
For EXPERT Level (Sub-level {sub_level}/10):
- Complex WORD PROBLEMS combining multiple operations: {operations}
- Use simple language that {age}-year-old children can understand
- Requires multi-step thinking (2-3 steps)
- Make scenarios relatable to children
- CRITICAL: Create UNIQUE scenarios with DIFFERENT numbers and contexts. Avoid repeating previous scenarios.

IMPORTANT: Generate a word problem that uses EXACTLY these operations: {operations}

Example structure for sub-level {sub_level}: "{example}"

The problem MUST:
1. Combine exactly these operations: {operations}
2. Use short, clear sentences
3. Involve kid-friendly items (toys, candies, books, stickers, etc.)
4. Require 2-3 calculation steps

Generate ONE complex word problem using {operations}.

Return JSON format:
{{
    "question": "The complex word problem",
    "options": {{
        "A": "number",
        "B": "number",
        "C": "number",
        "D": "number"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Detailed step-by-step explanation showing each operation"
}}
"""
        
        else:  # Golden Question
            prompt = base_context + """
For GOLDEN QUESTION (Ultimate Challenge):
- Most complex word problem combining ALL FOUR operations: multiplication + addition + subtraction + division
- Use slightly confusing or tricky language that requires careful reading
- The language should be appropriate but challenging for the child's age
- Requires careful reading and multi-step problem solving (3-4 steps)
- Must be solvable by a smart child of this age
- CRITICAL: Use UNIQUE numbers and a creative scenario. Make it special and different.

CRITICAL: The problem MUST use ALL FOUR operations in this sequence:
1. First: MULTIPLICATION
2. Then: ADDITION
3. Then: SUBTRACTION  
4. Finally: DIVISION

Example: "A bakery makes 3 batches of 12 cupcakes each. A customer orders 15 more cupcakes which they bake. After baking, they sell 9 cupcakes. If they pack all the remaining cupcakes equally into 6 boxes, how many cupcakes are in each box?"
(Solution: 3×12=36, then 36+15=51, then 51-9=42, finally 42÷6=7)

Make the language a bit tricky but understandable. For example:
- Use phrases like "batches of", "sets of", "groups of" for multiplication
- Mix up the order of information slightly
- Use words like "remaining", "left over", "after that" to make it more complex

Generate ONE ultimate challenge word problem using ALL FOUR operations.

Return JSON format:
{{
    "question": "The ultimate word problem with tricky language",
    "options": {{
        "A": "number",
        "B": "number",
        "C": "number",
        "D": "number"
    }},
    "correct_option": "A/B/C/D",
    "solution": "Comprehensive step-by-step explanation showing all four operations clearly"
}}
"""
        
        return prompt
    
    def generate_question(self, level, sub_level, age):
        """Generate a question using Gemini AI - New SDK with retry logic"""
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                prompt = self.create_prompt(level, sub_level, age)
                
                # Use the new SDK's generate_content method
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
                
                if not response or not response.text:
                    retry_count += 1
                    if retry_count < max_retries:
                        time.sleep(1)  # Wait 1 second before retry
                        continue
                    return None
                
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
                
                # Validate required fields
                required_fields = ['question', 'options', 'correct_option', 'solution']
                missing_fields = [field for field in required_fields if field not in question_data]
                if missing_fields:
                    retry_count += 1
                    if retry_count < max_retries:
                        time.sleep(1)
                        continue
                    return None
                
                # CRITICAL VALIDATION: For Easy level and Medium level (age < 8), reject word problems
                # For ages 8-10 in Medium/Hard/Expert, allow expressions with negatives
                if level == "Easy" or (level == "Medium" and age < 8):
                    question_text = question_data['question'].lower()
                    # Check for common word problem indicators
                    word_problem_indicators = [
                        'has', 'have', 'had', 'gets', 'get', 'gives', 'give',
                        'buys', 'buy', 'sells', 'sell', 'friend', 'children',
                        'apples', 'candies', 'toys', 'books', 'marbles',
                        'if', 'how many', 'how much', 'total', 'altogether',
                        'left', 'remaining', 'each', 'equally', 'share'
                    ]
                    
                    # If the question contains any word problem indicators, reject it
                    if any(indicator in question_text for indicator in word_problem_indicators):
                        retry_count += 1
                        if retry_count < max_retries:
                            time.sleep(1)
                            continue
                        return None
                    
                    # Additionally, check if question is purely mathematical (should contain = ?)
                    if '=' not in question_data['question'] or '?' not in question_data['question']:
                        retry_count += 1
                        if retry_count < max_retries:
                            time.sleep(1)
                            continue
                        return None
                
                # For Medium level (age >= 8) and Hard level (age >= 8), ensure it's an expression not a word problem
                if level == "Medium" and age >= 8:
                    question_text = question_data['question'].lower()
                    word_problem_indicators = [
                        'has', 'have', 'had', 'gets', 'get', 'gives', 'give',
                        'buys', 'buy', 'sells', 'sell', 'friend', 'children',
                        'apples', 'candies', 'toys', 'books', 'marbles',
                        'if', 'how many', 'how much'
                    ]
                    
                    if any(indicator in question_text for indicator in word_problem_indicators):
                        retry_count += 1
                        if retry_count < max_retries:
                            time.sleep(1)
                            continue
                        return None
                
                # For Hard level (age >= 8), validate it's an expression for sub-levels 1-10
                if level == "Hard" and age >= 8:
                    question_text = question_data['question'].lower()
                    word_problem_indicators = [
                        'has', 'have', 'had', 'gets', 'get', 'gives', 'give',
                        'buys', 'buy', 'sells', 'sell', 'friend', 'children',
                        'apples', 'candies', 'toys', 'books', 'marbles'
                    ]
                    
                    if any(indicator in question_text for indicator in word_problem_indicators):
                        retry_count += 1
                        if retry_count < max_retries:
                            time.sleep(1)
                            continue
                        return None
                
                # For Expert level (age >= 8), validate it's an expression not a word problem
                if level == "Expert" and age >= 8:
                    question_text = question_data['question'].lower()
                    word_problem_indicators = [
                        'has', 'have', 'had', 'gets', 'get', 'gives', 'give',
                        'buys', 'buy', 'sells', 'sell', 'friend', 'children',
                        'apples', 'candies', 'toys', 'books', 'marbles'
                    ]
                    
                    if any(indicator in question_text for indicator in word_problem_indicators):
                        retry_count += 1
                        if retry_count < max_retries:
                            time.sleep(1)
                            continue
                        return None
                
                # CHECK FOR DUPLICATE QUESTIONS - both direct and equivalent
                question_signature = self._extract_math_signature(question_data['question'])
                if self._is_duplicate_question(question_signature):
                    retry_count += 1
                    if retry_count < max_retries:
                        time.sleep(1)
                        continue
                    return None
                
                # Store this question signature to prevent future duplicates
                if not hasattr(st.session_state, 'question_signatures'):
                    st.session_state.question_signatures = set()
                st.session_state.question_signatures.add(question_signature)
                
                # Validate options format and ensure all values are strings
                if not isinstance(question_data['options'], dict):
                    retry_count += 1
                    if retry_count < max_retries:
                        time.sleep(1)
                        continue
                    return None
                
                # Ensure all option values are non-empty strings
                validated_options = {}
                for key, value in question_data['options'].items():
                    if value is None or (isinstance(value, str) and not value.strip()):
                        # Invalid option value
                        retry_count += 1
                        if retry_count < max_retries:
                            time.sleep(1)
                            continue
                        return None
                    validated_options[key] = str(value).strip()
                
                question_data['options'] = validated_options
                
                # Add metadata
                question_data['level'] = level
                question_data['sub_level'] = sub_level
                question_data['timestamp'] = time.time()
                
                return question_data
                
            except json.JSONDecodeError as e:
                retry_count += 1
                if retry_count < max_retries:
                    time.sleep(1)
                    continue
                return None
            except Exception as e:
                retry_count += 1
                if retry_count < max_retries:
                    time.sleep(1)
                    continue
                return None
        
        return None


# Adaptive Learning Rule System
class AdaptiveLearningSystem:
    """Manage scoring, level progression, and adaptive difficulty with time-based scoring"""
    
    # Expected time thresholds (in seconds) for each level
    TIME_THRESHOLDS = {
        "Easy": 15,      # 15 seconds for easy questions
        "Medium": 25,    # 25 seconds for medium questions  
        "Hard": 35,      # 35 seconds for hard word problems
        "Expert": 45,    # 45 seconds for expert multi-step problems
        "Golden": 60     # 60 seconds for golden question
    }
    
    @staticmethod
    def calculate_question_score(is_correct, time_taken, level):
        """
        Calculate weighted score: 70% correctness + 30% speed
        Returns: score (0-100)
        """
        # Correctness score (70% weight)
        correctness_score = 100 if is_correct else 0
        
        # Speed score (30% weight) - based on time efficiency
        expected_time = AdaptiveLearningSystem.TIME_THRESHOLDS.get(level, 30)
        
        if time_taken <= expected_time:
            # Fast response: full speed score
            speed_score = 100
        elif time_taken <= expected_time * 1.5:
            # Moderate speed: partial score
            speed_score = 70
        elif time_taken <= expected_time * 2:
            # Slow response: lower score
            speed_score = 40
        else:
            # Very slow: minimal score
            speed_score = 20
        
        # Weighted final score
        final_score = (correctness_score * 0.7) + (speed_score * 0.3)
        
        return final_score
    
    @staticmethod
    def update_score(level, is_correct, time_taken):
        """
        Update level tracking with time-based scoring and adaptive progression
        Returns: (should_continue, next_level, reason)
        """
        # Calculate weighted score for this question
        question_score = AdaptiveLearningSystem.calculate_question_score(is_correct, time_taken, level)
        
        # Update counters
        st.session_state.level_question_count[level] += 1
        if is_correct:
            st.session_state.level_correct_count[level] += 1
        
        # Track cumulative score for this level
        if f'{level}_score' not in st.session_state:
            st.session_state[f'{level}_score'] = 0
        st.session_state[f'{level}_score'] += question_score
        
        questions_answered = st.session_state.level_question_count[level]
        correct_answers = st.session_state.level_correct_count[level]
        cumulative_score = st.session_state[f'{level}_score']
        max_questions = st.session_state.max_questions_per_level
        
        # Calculate average score for this level
        avg_score = cumulative_score / questions_answered
        
        # ADAPTIVE RULE SYSTEM - decide progression based on performance
        
        # Early advancement (after 8 questions if doing exceptionally well)
        if questions_answered >= 8:
            if avg_score >= 85 and correct_answers >= 7:
                # Exceptional performance - advance early
                next_level = AdaptiveLearningSystem.get_next_level(level)
                if next_level == "Golden":
                    return True, "Golden", f"🌟 Outstanding! Early advancement to Golden question! (Avg Score: {avg_score:.1f}/100)"
                else:
                    return True, next_level, f"🌟 Excellent work! Early advancement to {next_level} level! (Avg Score: {avg_score:.1f}/100)"
        
        # Standard check after 12 questions
        if questions_answered >= max_questions:
            # Need average score >= 65 to pass (considering time + correctness)
            required_avg_score = 65
            
            if avg_score >= required_avg_score:
                # PASS: Move to next level
                next_level = AdaptiveLearningSystem.get_next_level(level)
                if next_level == "Golden":
                    return True, "Golden", f"🎉 Congratulations! You passed {level} level! (Avg Score: {avg_score:.1f}/100, {correct_answers}/{max_questions} correct)"
                else:
                    return True, next_level, f"✅ Level Complete! You passed {level} level! (Avg Score: {avg_score:.1f}/100) Moving to {next_level}!"
            else:
                # FAIL: Test ends
                st.session_state.test_failed = True
                return False, level, f"❌ Test Failed. Needed average score of {required_avg_score}/100 but got {avg_score:.1f}/100 in {level} level."
        
        # Still within 12 questions - continue current level
        return True, level, f"Question {questions_answered}/{max_questions} - Current Avg: {avg_score:.1f}/100"
    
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
    def get_total_questions_needed(starting_level):
        """Calculate total questions based on starting level"""
        levels = ["Easy", "Medium", "Hard", "Expert"]
        try:
            start_idx = levels.index(starting_level)
            num_levels = len(levels) - start_idx
            return num_levels * 12 + 1  # +1 for golden question
        except ValueError:
            return 49  # Default: all 4 levels + golden
    
    @staticmethod
    def should_end_test(level, golden_reached, test_failed):
        """Determine if test should end"""
        if golden_reached or test_failed:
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
        
        # Determine button style and type
        button_type = "secondary"
        is_disabled = st.session_state.show_solution
        
        # Create a container for custom styling
        col1, col2 = st.columns([0.05, 0.95])
        with col1:
            st.write(f"**{key}.**")
        with col2:
            # Check if this option is selected
            is_selected = (st.session_state.selected_option == key and idx == st.session_state.current_question_idx)
            
            # Ensure value is a string
            value_str = str(value) if value is not None else ""
            
            # Determine styling based on state
            if st.session_state.show_solution and idx == st.session_state.current_question_idx:
                if key == question['correct_option']:
                    button_label = f"✅ {value_str}"
                    button_type = "primary"
                elif key == st.session_state.selected_option:
                    button_label = f"❌ {value_str}"
                else:
                    button_label = value_str
            elif is_selected:
                button_label = f"👉 {value_str}"
                button_type = "primary"
            else:
                button_label = value_str
            
            if st.button(button_label, key=option_key, use_container_width=True, 
                        type=button_type, disabled=is_disabled):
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
    """Display question grid on the right side - clickable for navigation"""
    st.markdown("### Question Progress")
    st.caption("Click any question to review it")
    
    # Group questions by level
    levels = {}
    for i, q in enumerate(st.session_state.questions):
        level = q.get('level', 'Unknown')
        if level not in levels:
            levels[level] = []
        levels[level].append((i, q))
    
    # Calculate the maximum question index we should display
    # This is the highest index that has been reached (even if we navigate back)
    max_reached_idx = max(
        len(st.session_state.questions) - 1,
        st.session_state.current_question_idx
    )
    
    # Display by level
    for level in ["Easy", "Medium", "Hard", "Expert", "Golden"]:
        if level in levels:
            st.markdown(f"**{level} Level**")
            
            # Create grid
            cols = st.columns(4)  # 4 columns for better square shape
            col_counter = 0
            
            for q_idx, q in levels[level]:
                # Show all questions up to the maximum we've reached
                if q_idx > max_reached_idx:
                    continue
                
                col = cols[col_counter % 4]
                col_counter += 1
                
                # Determine tile class and emoji
                if q_idx in st.session_state.answers:
                    ans = st.session_state.answers[q_idx]
                    if ans.get('is_correct'):
                        button_label = f"✅ {q_idx + 1}"
                        button_type = "secondary"
                    else:
                        button_label = f"❌ {q_idx + 1}"
                        button_type = "secondary"
                else:
                    button_label = f"⏺️ {q_idx + 1}"
                    button_type = "secondary"
                
                # Current question indicator
                if q_idx == st.session_state.current_question_idx:
                    button_label = f"👉 {q_idx + 1}"
                    button_type = "primary"
                
                with col:
                    if st.button(button_label, key=f"nav_q_{q_idx}", 
                               use_container_width=True, type=button_type):
                        # Navigate to this question
                        st.session_state.current_question_idx = q_idx
                        
                        # Load answer state if this question was answered
                        if q_idx in st.session_state.answers:
                            st.session_state.show_solution = True
                            st.session_state.selected_option = st.session_state.answers[q_idx]['selected']
                        else:
                            st.session_state.show_solution = False
                            st.session_state.selected_option = None
                        
                        st.rerun()
            
            st.write("")  # Spacing


def display_level_progress():
    """Display current level and progress with time-based scoring"""
    level = st.session_state.current_level
    
    if level == "Golden":
        st.markdown(f'<div class="level-badge golden">🏆 Golden Question - Ultimate Challenge!</div>', 
                    unsafe_allow_html=True)
    else:
        questions_answered = st.session_state.level_question_count.get(level, 0)
        correct_answers = st.session_state.level_correct_count.get(level, 0)
        max_questions = st.session_state.max_questions_per_level
        
        # Calculate average score if questions have been answered
        avg_score = 0
        if questions_answered > 0 and f'{level}_score' in st.session_state:
            avg_score = st.session_state[f'{level}_score'] / questions_answered
        
        # Level badge
        level_class = level.lower()
        st.markdown(f'<div class="level-badge {level_class}">{level} Level - Question {questions_answered + 1}/{max_questions}</div>', 
                    unsafe_allow_html=True)
        
        # Show current score with time-based weighted scoring
        if questions_answered > 0:
            st.markdown(f"**Performance:** {correct_answers}/{questions_answered} correct | **Average Score:** {avg_score:.1f}/100 (Need 65/100 to pass)")
            
            # Show score breakdown
            col1, col2 = st.columns(2)
            with col1:
                accuracy_pct = (correct_answers / questions_answered * 100) if questions_answered > 0 else 0
                st.metric("Accuracy", f"{accuracy_pct:.0f}%", help="70% weight in final score")
            with col2:
                st.metric("Avg Score", f"{avg_score:.0f}/100", help="Includes time bonus (30% weight)")
        else:
            st.markdown(f"**Target:** Average score of 65/100 to advance (combines accuracy + speed)")
        
        # Progress bar
        progress = questions_answered / max_questions
        st.progress(progress)


def generate_next_question():
    """Generate the next question based on current level with robust error handling"""
    if not st.session_state.config_submitted:
        st.warning("Please configure settings first!")
        return None
    
    try:
        level = st.session_state.current_level
        age = st.session_state.age
        
        # Determine sub-level (1-10) within current level based on question count AND performance
        questions_in_level = st.session_state.level_question_count.get(level, 0)
        
        # Base sub-level on question count (0-11) -> (1-10)
        base_sub_level = min(int((questions_in_level / 12) * 10) + 1, 10)
        
        # ADAPTIVE SUB-LEVEL ADJUSTMENT based on speed performance
        # If user is answering quickly, increase sub-level difficulty
        if questions_in_level > 0 and level in st.session_state.answers:
            # Get recent answers for this level
            recent_times = []
            for ans in st.session_state.answers.values():
                if ans['level'] == level:
                    recent_times.append(ans['time'])
            
            if recent_times:
                avg_time = sum(recent_times) / len(recent_times)
                expected_time = AdaptiveLearningSystem.TIME_THRESHOLDS.get(level, 30)
                
                # If answering very fast (< 50% of expected time), boost sub-level by 2
                if avg_time < expected_time * 0.5:
                    sub_level = min(base_sub_level + 2, 10)
                # If answering fast (< 75% of expected time), boost sub-level by 1
                elif avg_time < expected_time * 0.75:
                    sub_level = min(base_sub_level + 1, 10)
                # If answering slow (> 150% of expected time), reduce sub-level by 1
                elif avg_time > expected_time * 1.5:
                    sub_level = max(base_sub_level - 1, 1)
                else:
                    sub_level = base_sub_level
            else:
                sub_level = base_sub_level
        else:
            sub_level = base_sub_level
        
        generator = GeminiQuestionGenerator(st.session_state.api_key)
        
        # Try to generate question with built-in retry logic
        question = generator.generate_question(level, sub_level, age)
        
        if question:
            st.session_state.questions.append(question)
            return question
        else:
            # If generation failed, show error but don't crash
            st.error("❌ Unable to generate question. This might be due to API rate limits or network issues.")
            st.info("💡 Try clicking 'Next' again, or click 'Previous' and then 'Next' to retry.")
            return None
            
    except Exception as e:
        st.error(f"❌ Error generating question: {str(e)}")
        st.info("💡 Try clicking 'Previous' and then 'Next' to retry.")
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
    time_taken = time.time() - question['timestamp']
    
    st.session_state.answers[idx] = {
        'question': question['question'],
        'selected': st.session_state.selected_option,
        'correct': question['correct_option'],
        'is_correct': is_correct,
        'level': question['level'],
        'sub_level': question['sub_level'],
        'time': time_taken
    }
    
    # Update score and check level progression (with time-based scoring)
    should_continue, new_level, message = AdaptiveLearningSystem.update_score(
        question['level'],
        is_correct,
        time_taken
    )
    
    # Store the message to display
    st.session_state.level_transition_message = message
    
    # Update current level
    st.session_state.current_level = new_level
    
    # Check if test should end
    if not should_continue or new_level == "Golden":
        if new_level == "Golden":
            st.session_state.golden_question_reached = True
        elif not should_continue:
            st.session_state.test_complete = True
    
    # Show solution
    st.session_state.show_solution = True
    st.rerun()


def handle_next_question():
    """Handle moving to next question"""
    if not st.session_state.show_solution:
        st.warning("Please confirm your answer first!")
        return
    
    # Check if test should end
    if st.session_state.test_complete or st.session_state.test_failed:
        st.rerun()
        return
    
    # Check if golden question was just answered
    if st.session_state.golden_question_reached:
        current_q = st.session_state.questions[st.session_state.current_question_idx]
        if current_q.get('level') == 'Golden' and st.session_state.show_solution:
            st.session_state.test_complete = True
            st.rerun()
            return
    
    # Move to next question
    st.session_state.current_question_idx += 1
    st.session_state.show_solution = False
    st.session_state.selected_option = None
    
    # Clear transition message
    if hasattr(st.session_state, 'level_transition_message'):
        delattr(st.session_state, 'level_transition_message')
    
    # Check if need to generate new question
    if st.session_state.current_question_idx >= len(st.session_state.questions):
        # Show loading message before generating
        with st.spinner("📚 Loading next question..."):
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
    if st.session_state.test_failed:
        st.markdown('<div class="main-header">❌ Test Failed</div>', unsafe_allow_html=True)
        st.error("You did not pass the minimum requirement for the current difficulty level.")
    else:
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
    from reportlab.lib.colors import blue
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=blue,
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
        ### 📖 About
        This **AI-Powered Adaptive Learning System** uses Google Gemini AI to:
        
        🤖 **Generate Unique Questions**
        - Age-appropriate math problems (ages 5-10)
        - Automatic duplicate detection
        - 10 progressive sub-levels per difficulty
        
        📊 **Smart Scoring**
        - 70% correctness + 30% speed
        - Time-based performance evaluation
        - Average score ≥65/100 to pass
        
        🎯 **Adaptive Difficulty**
        - Real-time sub-level adjustment based on speed
        - Early advancement for high performers
        - 4 levels + Golden challenge
        
        🔢 **Advanced Content (Ages 8-10)**
        - Negative numbers: (-5.5), (-12)
        - Decimal numbers: 5.5, 12.25
        - Complex expressions with order of operations
        
        📈 **Comprehensive Analytics**
        - Real-time performance tracking
        - Detailed results with charts
        - Exportable PDF reports
        """)
    
    # Main content area
    if not st.session_state.config_submitted:
        # Welcome screen
        st.info("👈 Please configure the settings in the sidebar to begin!")
        
        st.markdown("""
        ### ✨ Features:
        - 🎯 **Adaptive Difficulty**: 4 progressive levels (Easy → Medium → Hard → Expert) + Golden question
        - 📊 **12 Questions per Level**: Master each level to advance
        - ⚖️ **Smart Scoring System**: 70% accuracy + 30% speed-based evaluation
        - 📈 **Dynamic Sub-levels**: Questions adapt (1-10) based on your speed and accuracy
        - 🚀 **Early Advancement**: Excel with 8 questions and avg score ≥85 to skip ahead
        - ✅ **Pass Requirement**: Average score ≥65/100 to advance
        - ❌ **Fail Condition**: Test ends if you don't meet the pass requirement
        - 🧮 **Comprehensive Topics**: Addition, Subtraction, Multiplication, Division
        - � **Age-Appropriate Content**:
          - **Ages 5-7**: Simple arithmetic and word problems
          - **Ages 8-10**: Advanced with negative numbers, decimals, and complex expressions
        - 🎲 **Unique Questions**: Smart duplicate detection ensures every question is unique
        - ⏱️ **Time-Based Scoring**: Faster correct answers earn higher scores
        - 📊 **Real-time Analytics**: Track performance, time, and progress live
        - 📄 **PDF Report Export**: Download comprehensive test report
        
        ### 🎓 How it works:
        1. **Configure**: Set your age (5-10) and starting difficulty level
        2. **Answer**: Solve 12 questions per level with multiple-choice options
        3. **Adaptive Scoring**: Get weighted scores based on correctness (70%) and speed (30%)
        4. **Progress**: Need average score ≥65/100 to advance to next level
        5. **Early Skip**: Score ≥85 average after 8 questions to advance early
        6. **Sub-level Adaptation**: Questions get harder/easier based on your speed
        7. **Golden Question**: Complete all levels to face the ultimate challenge
        8. **Review**: Comprehensive results with detailed analytics and insights
        
        ### 📚 Question Types by Age & Level:
        
        **For Ages 5-7:**
        - **Easy**: Direct arithmetic (e.g., "5 + 3 = ?", "27 - 18 = ?")
        - **Medium**: Decimals and multiplication/division (e.g., "12.5 + 7.5 = ?", "7 × 8 = ?")
        - **Hard**: Single-operation word problems (age-appropriate scenarios)
        - **Expert**: Multi-step word problems combining 2-3 operations
        
        **For Ages 8-10 (Advanced):**
        - **Easy**: Direct arithmetic (same as ages 5-7)
        - **Medium**: Negative numbers, decimals, expressions (e.g., "(-5.5) + 8 = ?", "20.5 - 8 ÷ 2 + 3.5 = ?")
        - **Hard**: Complex expressions with negatives and decimals (e.g., "(-4.5) × 3 + 18 ÷ 6 - 2 = ?")
        - **Expert**: Very complex expressions with all operations (e.g., "(-15.5) ÷ 2.5 + 6 × 2 - 4 = ?")
        
        ### 📊 Total Questions Needed:
        - **Start Easy**: 49 questions (12 Easy + 12 Medium + 12 Hard + 12 Expert + 1 Golden)
        - **Start Medium**: 37 questions (12 Medium + 12 Hard + 12 Expert + 1 Golden)
        - **Start Hard**: 25 questions (12 Hard + 12 Expert + 1 Golden)
        
        ### ⚡ Smart Features:
        - **Duplicate Prevention**: No repeated questions (detects both direct and equivalent problems)
        - **Speed Adaptation**: Answer fast? Get harder sub-levels. Struggling? Get easier ones.
        - **Time Thresholds**: Easy=15s, Medium=25s, Hard=35s, Expert=45s, Golden=60s
        - **Retry Logic**: Automatic API retry (3 attempts) for stability
        - **Order of Operations**: All expressions follow PEMDAS/BODMAS rules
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
            if not st.session_state.questions:
                # No questions generated yet - try to generate first question
                with st.spinner("🎯 Preparing your challenge..."):
                    first_question = generate_next_question()
                    if first_question:
                        st.rerun()
                    else:
                        st.error("❌ Unable to create question. Please verify your API key.")
                        if st.button("🔄 Try Again", type="primary"):
                            st.rerun()
            elif st.session_state.questions:
                # Show level transition message if exists
                if hasattr(st.session_state, 'level_transition_message'):
                    if "passed" in st.session_state.level_transition_message.lower() or "congratulations" in st.session_state.level_transition_message.lower():
                        st.success(st.session_state.level_transition_message)
                    elif "failed" in st.session_state.level_transition_message.lower():
                        st.error(st.session_state.level_transition_message)
                    else:
                        st.info(st.session_state.level_transition_message)
                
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
                        # Determine button text based on state
                        if st.session_state.current_level == "Golden" and st.session_state.show_solution:
                            button_text = "🏁 Finish Test"
                        else:
                            button_text = "Next ➡️"
                        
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
