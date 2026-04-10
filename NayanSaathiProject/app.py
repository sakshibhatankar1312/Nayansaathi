"""
Nayan Saathi - Accessibility Platform for Visually Impaired Students
Professional Grade Application with Advanced Features for Test Conduction
"""

from flask import Flask, render_template, request, jsonify, session
from flask_session import Session
from functools import wraps
import speech_recognition as sr
from gtts import gTTS
import pyttsx3
import cv2
import pytesseract
from docx import Document
import os
import re
import json
import time
import threading
import random
import logging
from datetime import datetime, timedelta
from pathlib import Path
import mss
import numpy as np
from PIL import Image
import io
import base64
from models import db, Student, ExamSession, ExamAnswer, PracticalProgress, ExamResult

# =================================================================
# INITIALIZATION & CONFIGURATION
# =================================================================

app = Flask(__name__)
app.config['SECRET_KEY'] = 'nayan_saathi_secure_key_2024'
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///nayan_saathi.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

Session(app)
db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('nayan_saathi.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Tesseract Configuration
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Session & File Paths
UPLOAD_FOLDER = Path('uploads')
AUDIO_FOLDER = Path('audio_output')
SCREENSHOTS_FOLDER = Path('screenshots')
EXAM_RESULTS_FOLDER = Path('exam_results')

for folder in [UPLOAD_FOLDER, AUDIO_FOLDER, SCREENSHOTS_FOLDER, EXAM_RESULTS_FOLDER]:
    folder.mkdir(exist_ok=True)

app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER)

# ═══════════════════════════════════════════════════════════════════════════
# CONSTANTS & CONFIGURATIONS
# ═══════════════════════════════════════════════════════════════════════════

EXAM_DURATION_MINUTES = 60
PRACTICAL_DOC_NAME = "exam_document.docx"
LANGUAGE_OPTIONS = {'english': 'en', 'marathi': 'mr', 'hindi': 'hi'}
DEFAULT_LANGUAGE = 'english'

ENCOURAGEMENT_LINES = {
    'english': [
        "That's correct!", "Spot on!", "Perfect!", "Well done!", "Excellent!",
        "Great job!", "Nicely done!", "You got it!", "Brilliant!", "That's right!"
    ],
    'marathi': [
        "बरोबर आहे!", "छान!", "परिपूर्ण!", "चांगले केले!", "उत्कृष्ट!",
        "मुबारक!", "अतिशय चांगले!", "तुम्ही करू शकता!", "शानदार!", "संपूर्ण!"
    ],
    'hindi': [
        "बिलकुल सही!", "शानदार!", "बहुत अच्छा!", "उत्तम!", "शाबाश!",
        "वाह!", "सुंदर!", "बेहतरीन!", "ठीक है!", "परफेक्ट!"
    ]
}

INSTRUCTIONS = {
    'english': {
        'welcome': "Welcome to Nayan Saathi. A comprehensive examination platform for students with visual impairments.",
        'name_prompt': "Please enter your full name.",
        'mode_selection': "Press T for Theory Exam or P for Practical Exam.",
        'language_selection': "Select language: Press E for English, M for Marathi, or H for Hindi.",
        'exam_starting': "The examination will now begin. Please focus carefully.",
        'theory_instruction': "For theory questions, listen carefully and select your answer using number keys 1, 2, 3, or 4.",
        'practical_instruction': "For practical tasks, follow the voice instructions and respond using voice commands.",
        'question_repeat': "Press Q to repeat the question, O to repeat options, or L to repeat the last spoken content.",
        'time_warning': "Your time is running out. minutes remaining.",
        'exam_completed': "Your examination has been completed successfully.",
        'help_available': "Press H for help or assistance."
    },
    'marathi': {
        'welcome': "नयन साथीला स्वागत आहे. दृष्टिहीन विद्यार्थ्यांसाठी एक व्यापक परीक्षा मंच.",
        'name_prompt': "कृपया आपले पूर्ण नाव प्रविष्ट करा.",
        'mode_selection': "सिद्धांत परीक्षेसाठी T दाबा किंवा व्यावहारिक परीक्षेसाठी P दाबा.",
        'language_selection': "भाषा निवडा: इंग्रजीसाठी E, मराठीसाठी M, किंवा हिंदीसाठी H दाबा.",
        'exam_starting': "परीक्षा आता सुरू होईल. कृपया लक्षपूर्वक ऐका.",
        'theory_instruction': "सिद्धांत प्रश्नांसाठी, काळजीपूर्वक ऐका आणि 1, 2, 3 किंवा 4 संख्या वापरून आपले उत्तर निवडा.",
        'practical_instruction': "व्यावहारिक कार्यांसाठी, व्हॉईस सूचनांचे पालन करा आणि व्हॉईस आदेश वापरून प्रतिक्रिया द्या.",
        'question_repeat': "प्रश्न पुनरावृत्ती करण्यासाठी Q दाबा, पर्याय पुनरावृत्ती करण्यासाठी O दाबा किंवा शेवटचे बोलणे पुनरावृत्ती करण्यासाठी L दाबा.",
        'time_warning': "आपला वेळ संपत आहे. मिनिटे उरली आहेत.",
        'exam_completed': "आपली परीक्षा यशस्वीरित्या पूर्ण झाली.",
        'help_available': "मदतीसाठी H दाबा."
    },
    'hindi': {
        'welcome': "नयन साथी में आपका स्वागत है। दृष्टिबाधित छात्रों के लिए एक व्यापक परीक्षा मंच।",
        'name_prompt': "कृपया अपना पूरा नाम दर्ज करें।",
        'mode_selection': "सिद्धांत परीक्षा के लिए T दबाएं या व्यावहारिक परीक्षा के लिए P दबाएं।",
        'language_selection': "भाषा चुनें: अंग्रेजी के लिए E, हिंदी के लिए H, या मराठी के लिए M दबाएं।",
        'exam_starting': "परीक्षा अब शुरू होगी। कृपया ध्यान से सुनें।",
        'theory_instruction': "सिद्धांत प्रश्नों के लिए, सावधानीपूर्वक सुनें और संख्या कुंजी 1, 2, 3, या 4 का उपयोग करके अपना उत्तर चुनें।",
        'practical_instruction': "व्यावहारिक कार्यों के लिए, वॉयस निर्देशों का पालन करें और वॉयस कमांड का उपयोग करके प्रतिक्रिया दें।",
        'question_repeat': "प्रश्न दोहराने के लिए Q दबाएं, विकल्पों को दोहराने के लिए O दबाएं, या अंतिम बोली गई सामग्री को दोहराने के लिए L दबाएं।",
        'time_warning': "आपका समय समाप्त हो रहा है। मिनट बचे हैं।",
        'exam_completed': "आपकी परीक्षा सफलतापूर्वक पूर्ण हुई।",
        'help_available': "सहायता के लिए H दबाएं।"
    }
}

# ═══════════════════════════════════════════════════════════════════════════
# AUDIO SYNTHESIS & TEXT-TO-SPEECH ENGINE
# ═══════════════════════════════════════════════════════════════════════════

class AudioEngine:
    """Professional Audio Engine with Indian Accent Support"""
    
    def __init__(self):
        self.engine = pyttsx3.init()
        self.setup_voices()
    
    def setup_voices(self):
        """Configure voices for clear speech"""
        voices = self.engine.getProperty('voices')
        self.engine.setProperty('rate', 165)  # Slow, clear speech
        self.engine.setProperty('volume', 1.0)
    
    def speak_instruction(self, text, language='english'):
        """Instruction voice - calm and clear"""
        logger.info(f"[Instruction] {language}: {text}")
        self.engine.setProperty('rate', 155)
        if language == 'english':
            self.engine.say(text)
        else:
            self.tts_with_gtts(text, language)
        self.engine.runAndWait()
    
    def speak_feedback(self, text, language='english'):
        """Feedback voice - warm and encouraging"""
        logger.info(f"[Feedback] {language}: {text}")
        self.engine.setProperty('rate', 165)
        if language == 'english':
            self.engine.say(text)
        else:
            self.tts_with_gtts(text, language)
        self.engine.runAndWait()
    
    def tts_with_gtts(self, text, language_code):
        """Generate speech using Google Text-to-Speech (Indian Accent)"""
        try:
            tts = gTTS(text=text, lang=LANGUAGE_OPTIONS.get(language_code, 'en'), slow=False)
            audio_path = AUDIO_FOLDER / f"gtts_{int(time.time())}.mp3"
            tts.save(str(audio_path))
            logger.info(f"Audio saved: {audio_path}")
            return str(audio_path)
        except Exception as e:
            logger.error(f"gTTS Error: {e}")
            return None
    
    def save_audio_file(self, text, filename, language='english'):
        """Save speech to file for playback"""
        try:
            if language != 'english':
                path = self.tts_with_gtts(text, language)
            else:
                path = AUDIO_FOLDER / filename
                self.engine.save_to_file(text, str(path))
                self.engine.runAndWait()
            return str(path)
        except Exception as e:
            logger.error(f"Audio save error: {e}")
            return None

audio_engine = AudioEngine()

# ═══════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

class DifficultyAnalyzer:
    """Analyzes text difficulty based on word count and complexity"""
    
    @staticmethod
    def analyze(question_text):
        """Analyze question difficulty"""
        words = question_text.strip().split()
        word_count = len(words)
        
        if word_count < 15:
            return {
                'level': 'short',
                'message_english': f"Short question with {word_count} words.",
                'message_marathi': f"{word_count} शब्दांचा लहान प्रश्न.",
                'message_hindi': f"{word_count} शब्दों का छोटा प्रश्न।"
            }
        elif word_count <= 30:
            return {
                'level': 'medium',
                'message_english': f"Medium length question with {word_count} words.",
                'message_marathi': f"{word_count} शब्दांचा मध्यम प्रश्न.",
                'message_hindi': f"{word_count} शब्दों का मध्यम प्रश्न।"
            }
        else:
            return {
                'level': 'long',
                'message_english': f"Long question with {word_count} words. Please listen carefully.",
                'message_marathi': f"{word_count} शब्दांचा लांब प्रश्न. कृपया काळजीपूर्वक ऐका.",
                'message_hindi': f"{word_count} शब्दों का लंबा प्रश्न। कृपया ध्यान से सुनें।"
            }

class ScreenCaptureEngine:
    """Captures screen for documentation and debugging"""
    
    @staticmethod
    def capture_screen(filename=None):
        """Capture full screen"""
        try:
            with mss.mss() as sct:
                monitor = sct.monitors[1]  # Primary monitor
                screenshot = sct.grab(monitor)
                
                img = Image.frombytes(
                    'RGB',
                    (screenshot.width, screenshot.height),
                    screenshot.rgb
                )
                
                if not filename:
                    filename = f"screenshot_{int(time.time())}.png"
                
                filepath = SCREENSHOTS_FOLDER / filename
                img.save(str(filepath))
                logger.info(f"Screenshot saved: {filepath}")
                return str(filepath)
        except Exception as e:
            logger.error(f"Screen capture error: {e}")
            return None
    
    @staticmethod
    def capture_to_base64():
        """Capture and return as base64"""
        try:
            with mss.mss() as sct:
                monitor = sct.monitors[1]
                screenshot = sct.grab(monitor)
                img = Image.frombytes(
                    'RGB',
                    (screenshot.width, screenshot.height),
                    screenshot.rgb
                )
                
                buffered = io.BytesIO()
                img.save(buffered, format="PNG")
                return base64.b64encode(buffered.getvalue()).decode()
        except Exception as e:
            logger.error(f"Base64 capture error: {e}")
            return None

class OCRProcessor:
    """Optical Character Recognition for image-based questions"""
    
    @staticmethod
    def extract_text(image_path, language='eng'):
        """Extract text from image"""
        try:
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError("Image not readable")
            
            config = '--psm 6'
            text = pytesseract.image_to_string(img, lang=language, config=config)
            logger.info(f"OCR extracted {len(text)} characters")
            return text
        except Exception as e:
            logger.error(f"OCR Error: {e}")
            return ""
    
    @staticmethod
    def clean_exam_content(raw_text):
        """Clean and structure OCR output"""
        lines = raw_text.split('\n')
        final_lines = []
        found_start = False
        question_pattern = re.compile(r'(Q\s*\.?\s*\d+[\)\.]|\d+[\)\.])')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if not found_start:
                if question_pattern.search(line) or '?' in line:
                    found_start = True
                    final_lines.append(line)
            elif found_start:
                final_lines.append(line)
                if len(final_lines) >= 8:
                    break
        
        return " . ".join(final_lines)

class VoiceRecognizer:
    """Advanced speech recognition with error handling"""
    
    @staticmethod
    def listen(timeout=5):
        """Listen to microphone input"""
        try:
            r = sr.Recognizer()
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=0.5)
                logger.info("Listening...")
                audio = r.listen(source, timeout=timeout)
                
                try:
                    text = r.recognize_google(audio).lower()
                    logger.info(f"Recognized: {text}")
                    return text
                except sr.UnknownValueError:
                    logger.warning("Could not understand audio")
                    return "silence"
                except sr.RequestError as e:
                    logger.error(f"API Error: {e}")
                    return "error"
        except Exception as e:
            logger.error(f"Voice recognition error: {e}")
            return "error"

# ═══════════════════════════════════════════════════════════════════════════
# EXAM SESSION MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class ExamSession:
    """Manages exam state and progress"""
    
    def __init__(self, student_name, exam_mode, language):
        self.student_name = student_name
        self.exam_mode = exam_mode  # 'theory' or 'practical'
        self.language = language
        self.start_time = datetime.now()
        self.answers = {}
        self.current_question = 0
        self.exam_completed = False
        self.elapsed_time = 0
        self.help_requests = []
        self.errors = []
        
    def log_answer(self, q_idx, answer):
        """Record student answer"""
        self.answers[q_idx] = {
            'answer': answer,
            'timestamp': datetime.now().isoformat()
        }
        logger.info(f"Answer logged: Q{q_idx} = {answer}")
    
    def log_error(self, error_msg):
        """Track errors during exam"""
        self.errors.append({
            'message': error_msg,
            'timestamp': datetime.now().isoformat()
        })
        logger.warning(f"Error logged: {error_msg}")
    
    def log_help_request(self, help_type):
        """Track help requests"""
        self.help_requests.append({
            'type': help_type,
            'timestamp': datetime.now().isoformat()
        })
    
    def save_result(self):
        """Save exam result to file"""
        try:
            result_data = {
                'student_name': self.student_name,
                'exam_mode': self.exam_mode,
                'language': self.language,
                'start_time': self.start_time.isoformat(),
                'end_time': datetime.now().isoformat(),
                'total_duration_minutes': (datetime.now() - self.start_time).total_seconds() / 60,
                'answers': self.answers,
                'errors': self.errors,
                'help_requests': self.help_requests
            }
            
            filename = f"{self.student_name}_{int(time.time())}.json"
            filepath = EXAM_RESULTS_FOLDER / filename
            
            with open(filepath, 'w') as f:
                json.dump(result_data, f, indent=2)
            
            logger.info(f"Result saved: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Result save error: {e}")
            return None

# ═══════════════════════════════════════════════════════════════════════════
# FLASK ROUTES & ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    """Landing page"""
    return render_template('home.html')

@app.route('/start_exam', methods=['POST'])
def start_exam():
    """Initialize exam session"""
    try:
        data = request.json
        student_name = data.get('name', 'Student')
        exam_mode = data.get('mode', 'theory')  # 'theory' or 'practical'
        language = data.get('language', 'english')
        
        # Create session
        exam_session = ExamSession(student_name, exam_mode, language)
        session['exam_session'] = {
            'student_name': student_name,
            'exam_mode': exam_mode,
            'language': language,
            'start_time': exam_session.start_time.isoformat(),
            'current_question': 0
        }
        
        logger.info(f"Exam started: {student_name} - {exam_mode} - {language}")
        
        welcome_msg = INSTRUCTIONS[language]['exam_starting']
        audio_engine.speak_instruction(welcome_msg, language)
        
        return jsonify({
            'status': 'success',
            'exam_mode': exam_mode,
            'language': language,
            'message': welcome_msg
        })
    except Exception as e:
        logger.error(f"Exam start error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/theory_exam')
def theory_exam():
    """Theory exam interface"""
    return render_template('theory_exam.html')

@app.route('/practical_exam')
def practical_exam():
    """Practical exam interface"""
    return render_template('practical_exam.html')

@app.route('/exam')
def exam():
    """Professional MSCIT-style exam interface"""
    return render_template('exam.html')

@app.route('/listen', methods=['POST'])
def listen():
    """Voice input processing"""
    try:
        data = request.json or {}
        exam_mode = data.get('mode', 'practical')
        current_step = data.get('step', 1)
        language = session.get('exam_session', {}).get('language', 'english')
        
        # Captured voice input
        voice_input = VoiceRecognizer.listen(timeout=5)
        
        if voice_input == "silence":
            response = {
                'status': 'retry',
                'transcript': 'No input detected',
                'feedback': INSTRUCTIONS[language].get('help_available', 'Please try again.')
            }
        elif voice_input == "error":
            response = {
                'status': 'error',
                'transcript': 'Recognition error',
                'feedback': 'There was an error with voice recognition. Please try again.'
            }
        else:
            # Process based on exam mode
            if exam_mode == 'practical':
                response = process_practical_voice(voice_input, current_step, language)
            else:
                response = process_theory_voice(voice_input, language)
        
        return jsonify(response)
    except Exception as e:
        logger.error(f"Listen error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400

def process_practical_voice(voice_input, step, language):
    """Process practical exam voice commands"""
    step_responses = {
        1: {  # Opening View menu
            'keywords': ['view', 'menu'],
            'success_msg_en': "Excellent! View menu recognized. Now select line two.",
            'success_msg_mr': "उत्तम! व्ह्यू मेनू ओळखला गेला. आता लाइन दोन निवडा.",
            'success_msg_hi': "शाबाश! व्यू मेनू पहचाना गया। अब लाइन दो चुनें।",
            'error_msg_en': "That's not correct. Please try opening the View menu again.",
            'error_msg_mr': "ते योग्य नाही. कृपया व्ह्यू मेनू खोलण्याचा प्रयत्न पुन्हा करा.",
            'error_msg_hi': "वह सही नहीं है। कृपया व्यू मेनू खोलने का प्रयास दोबारा करें।",
            'next_step': 2
        },
        2: {  # Selecting line two
            'keywords': ['2', 'two', 'second', 'line two'],
            'success_msg_en': "Perfect! Line two is selected. Now apply bold formatting.",
            'success_msg_mr': "परिपूर्ण! लाइन दोन निवडला गेला. आता बोल्ड फॉर्मेटिंग लागू करा.",
            'success_msg_hi': "बेहतरीन! लाइन दो का चयन किया गया। अब बोल्ड फॉर्मेटिंग लागू करें।",
            'error_msg_en': "Incorrect. Please specify which line to select.",
            'error_msg_mr': "चुकीचे. कृपया कोणती ओळ निवडायची ते निर्दिष्ट करा.",
            'error_msg_hi': "गलत। कृपया बताएं कि कौन सी लाइन चुननी है।",
            'next_step': 3
        },
        3: {  # Applying bold
            'keywords': ['bold', 'b', 'bold formatting'],
            'success_msg_en': "Success! You have completed the task. Exam finished.",
            'success_msg_mr': "यश! तुम्ही कार्य पूर्ण केले. परीक्षा संपली.",
            'success_msg_hi': "सफलता! आपने कार्य पूरा किया। परीक्षा समाप्त।",
            'error_msg_en': "Incorrect. Please apply bold formatting.",
            'error_msg_mr': "चुकीचे. कृपया बोल्ड फॉर्मेटिंग लागू करा.",
            'error_msg_hi': "गलत। कृपया बोल्ड फॉर्मेटिंग लागू करें।",
            'next_step': None
        }
    }
    
    step_config = step_responses.get(step, {})
    keywords = step_config.get('keywords', [])
    
    if any(kw in voice_input for kw in keywords):
        lang_abbr = {'english': 'en', 'marathi': 'mr', 'hindi': 'hi'}[language]
        msg = step_config.get(f"success_msg_{lang_abbr}")
        
        return {
            'status': 'success',
            'transcript': voice_input,
            'feedback': msg,
            'next_step': step_config.get('next_step'),
            'step_complete': step_config.get('next_step') is None
        }
    else:
        lang_abbr = {'english': 'en', 'marathi': 'mr', 'hindi': 'hi'}[language]
        msg = step_config.get(f"error_msg_{lang_abbr}")
        
        return {
            'status': 'retry',
            'transcript': voice_input,
            'feedback': msg,
            'step': step
        }

def process_theory_voice(voice_input, language):
    """Process theory exam voice commands"""
    # Option selection logic
    if voice_input in ['1', 'one', 'option a', 'first']:
        return {
            'status': 'answer_recorded',
            'transcript': voice_input,
            'answer': 'A',
            'feedback': random.choice(ENCOURAGEMENT_LINES.get(language, ENCOURAGEMENT_LINES['english']))
        }
    elif voice_input in ['2', 'two', 'option b', 'second']:
        return {
            'status': 'answer_recorded',
            'transcript': voice_input,
            'answer': 'B',
            'feedback': random.choice(ENCOURAGEMENT_LINES.get(language, ENCOURAGEMENT_LINES['english']))
        }
    elif voice_input in ['3', 'three', 'option c', 'third']:
        return {
            'status': 'answer_recorded',
            'transcript': voice_input,
            'answer': 'C',
            'feedback': random.choice(ENCOURAGEMENT_LINES.get(language, ENCOURAGEMENT_LINES['english']))
        }
    elif voice_input in ['4', 'four', 'option d', 'fourth']:
        return {
            'status': 'answer_recorded',
            'transcript': voice_input,
            'answer': 'D',
            'feedback': random.choice(ENCOURAGEMENT_LINES.get(language, ENCOURAGEMENT_LINES['english']))
        }
    else:
        return {
            'status': 'retry',
            'transcript': voice_input,
            'feedback': INSTRUCTIONS[language].get('question_repeat', 'Please select an option 1, 2, 3, or 4.')
        }

@app.route('/difficulty_analysis', methods=['POST'])
def difficulty_analysis():
    """Analyze question difficulty"""
    try:
        data = request.json
        question_text = data.get('question', '')
        language = data.get('language', 'english')
        
        analysis = DifficultyAnalyzer.analyze(question_text)
        
        msg_key = f"message_{language}"
        message = analysis.get(msg_key, analysis.get('message_english'))
        
        return jsonify({
            'status': 'success',
            'difficulty_level': analysis['level'],
            'message': message,
            'word_count': len(question_text.split())
        })
    except Exception as e:
        logger.error(f"Difficulty analysis error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/capture_screen', methods=['POST'])
def capture_screen():
    """Capture screen for documentation"""
    try:
        filepath = ScreenCaptureEngine.capture_screen()
        return jsonify({'status': 'success', 'filepath': filepath})
    except Exception as e:
        logger.error(f"Capture screen error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/ocr_process', methods=['POST'])
def ocr_process():
    """Process image with OCR"""
    try:
        if 'image' not in request.files:
            return jsonify({'status': 'error', 'message': 'No image provided'}), 400
        
        file = request.files['image']
        language = request.form.get('language', 'eng')
        
        # Save uploaded file
        filepath = UPLOAD_FOLDER / file.filename
        file.save(str(filepath))
        
        # Extract text
        text = OCRProcessor.extract_text(str(filepath), language)
        clean_text = OCRProcessor.clean_exam_content(text)
        
        return jsonify({
            'status': 'success',
            'raw_text': text,
            'cleaned_text': clean_text
        })
    except Exception as e:
        logger.error(f"OCR process error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/end_exam', methods=['POST'])
def end_exam():
    """End exam session and save results"""
    try:
        data = request.json
        answers = data.get('answers', {})
        
        sess = session.get('exam_session', {})
        student_name = sess.get('student_name', 'Unknown')
        exam_mode = sess.get('exam_mode', 'theory')
        language = sess.get('language', 'english')
        
        # Create and save result
        exam_session = ExamSession(student_name, exam_mode, language)
        exam_session.answers = answers
        result_filepath = exam_session.save_result()
        
        language_code = LANGUAGE_OPTIONS.get(language, 'en')
        completion_msg = INSTRUCTIONS[language]['exam_completed']
        
        # Capture final screen
        screenshot = ScreenCaptureEngine.capture_screen(f"exam_end_{student_name}.png")
        
        logger.info(f"Exam ended for {student_name}")
        
        return jsonify({
            'status': 'success',
            'message': completion_msg,
            'result_file': result_filepath,
            'screenshot': screenshot
        })
    except Exception as e:
        logger.error(f"End exam error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/get_instructions/<language>', methods=['GET'])
def get_instructions(language):
    """Get localized instructions"""
    return jsonify(INSTRUCTIONS.get(language, INSTRUCTIONS['english']))

@app.route('/help', methods=['POST'])
def help_request():
    """Process help request during exam"""
    try:
        data = request.json
        help_type = data.get('help_type', 'general')
        language = data.get('language', 'english')
        current_question = data.get('question_number', 0)
        
        help_messages = {
            'english': {
                'general': 'To navigate the exam, use: Q for question, O for options, L for last content, 1-4 to answer.',
                'repeat': 'Press Q to repeat the question. Press O to repeat the options.',
                'next': 'Press N for next question. Press B for previous question.',
                'timer': 'Press T to hear remaining time. The exam has a 60-minute limit.',
                'language': 'You are currently using English. Press M for Marathi or H for Hindi.'
            },
            'marathi': {
                'general': 'परीक्षा नेव्हिगेट करण्यासाठी: Q साठी प्रश्न, O साठी पर्याय, L साठी शेवटचे सामग्री, 1-4 उत्तर दिण्यासाठी.',
                'repeat': 'प्रश्न पुनरावृत्ती करण्यासाठी Q दाबा. पर्याय पुनरावृत्ती करण्यासाठी O दाबा.',
                'next': 'पुढील प्रश्नासाठी N दाबा. मागील प्रश्नासाठी B दाबा.',
                'timer': 'उरलेल्या वेळ ऐकण्यासाठी T दाबा. परीक्षा 60 मिनिटांची आहे.',
                'language': 'आप सध्या मराठी वापरत आहात. इंग्रजीसाठी E किंवा हिंदीसाठी H दाबा.'
            },
            'hindi': {
                'general': 'परीक्षा को नेविगेट करने के लिए: प्रश्न के लिए Q, विकल्पों के लिए O, अंतिम सामग्री के लिए L, उत्तर देने के लिए 1-4 का उपयोग करें।',
                'repeat': 'प्रश्न दोहराने के लिए Q दबाएं। विकल्पों को दोहराने के लिए O दबाएं।',
                'next': 'अगले प्रश्न के लिए N दबाएं। पिछले प्रश्न के लिए B दबाएं।',
                'timer': 'शेष समय सुनने के लिए T दबाएं। परीक्षा में 60 मिनट का समय है।',
                'language': 'आप वर्तमान में हिंदी का उपयोग कर रहे हैं। अंग्रेजी के लिए E या मराठी के लिए M दबाएं।'
            }
        }
        
        help_msg = help_messages.get(language, help_messages['english']).get(help_type, 'Help is available.')
        
        # Log help request
        sess = session.get('exam_session', {})
        logger.info(f"Help requested: {help_type} at Q{current_question}")
        
        return jsonify({
            'status': 'success',
            'help_message': help_msg,
            'help_type': help_type
        })
    except Exception as e:
        logger.error(f"Help request error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400

# =================================================================
# EXAM STATE PERSISTENCE ENDPOINTS (Heartbeat System)
# =================================================================

@app.route('/api/create-exam-session', methods=['POST'])
def create_exam_session():
    """Create a new exam session in database"""
    try:
        data = request.json
        student_name = data.get('student_name', 'Anonymous')
        exam_type = data.get('exam_type', 'theory')
        language = data.get('language', 'english')
        total_questions = data.get('total_questions', 15)
        
        # Create student record if doesn't exist
        student = Student.query.filter_by(name=student_name).first()
        if not student:
            student = Student(name=student_name, language=language)
            db.session.add(student)
            db.session.commit()
        
        # Create exam session
        exam_session = ExamSession(
            student_id=student.id,
            exam_type=exam_type,
            total_questions=total_questions,
            status='in_progress'
        )
        db.session.add(exam_session)
        db.session.commit()
        
        # Store in Flask session
        session['exam_session_id'] = exam_session.id
        session['student_id'] = student.id
        
        logger.info(f"Exam session created: ID={exam_session.id}, Student={student_name}, Type={exam_type}")
        
        return jsonify({
            'status': 'success',
            'exam_session_id': exam_session.id,
            'student_id': student.id,
            'message': 'Exam session created successfully'
        }), 201
    except Exception as e:
        logger.error(f"Error creating exam session: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400


@app.route('/api/save-answer', methods=['POST'])
def save_answer():
    """Save individual answer (Heartbeat - fires on every answer submission)"""
    try:
        data = request.json
        exam_session_id = data.get('exam_session_id') or session.get('exam_session_id')
        question_index = data.get('question_index')
        selected_answer = data.get('selected_answer')
        correct_answer = data.get('correct_answer')
        time_taken = data.get('time_taken_seconds', 0)
        
        if not exam_session_id:
            return jsonify({'status': 'error', 'message': 'No active exam session'}), 400
        
        # Check if answer already exists (update instead of create)
        existing_answer = ExamAnswer.query.filter_by(
            exam_session_id=exam_session_id,
            question_index=question_index
        ).first()
        
        if existing_answer:
            # Update existing answer
            existing_answer.selected_answer = selected_answer
            existing_answer.answer_time = datetime.utcnow()
            existing_answer.time_taken_seconds = time_taken
            if correct_answer:
                existing_answer.correct_answer = correct_answer
                existing_answer.is_correct = (selected_answer == correct_answer)
        else:
            # Create new answer record
            exam_answer = ExamAnswer(
                exam_session_id=exam_session_id,
                question_index=question_index,
                selected_answer=selected_answer,
                correct_answer=correct_answer,
                is_correct=(selected_answer == correct_answer) if correct_answer else None,
                time_taken_seconds=time_taken
            )
            db.session.add(exam_answer)
        
        # Update exam session
        exam_session = ExamSession.query.get(exam_session_id)
        if exam_session:
            exam_session.last_activity = datetime.utcnow()
            exam_session.questions_attempted = ExamAnswer.query.filter_by(
                exam_session_id=exam_session_id
            ).count()
        
        db.session.commit()
        
        logger.info(f"Answer saved: Session={exam_session_id}, Q{question_index}={selected_answer}")
        
        return jsonify({
            'status': 'success',
            'message': 'Answer saved successfully',
            'question_index': question_index
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error saving answer: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400


@app.route('/api/save-practical-progress', methods=['POST'])
def save_practical_progress():
    """Save practical task progress"""
    try:
        data = request.json
        exam_session_id = data.get('exam_session_id') or session.get('exam_session_id')
        task_index = data.get('task_index')
        current_step = data.get('current_step', 0)
        status = data.get('status', 'in_progress')
        errors = data.get('errors', [])
        
        if not exam_session_id:
            return jsonify({'status': 'error', 'message': 'No active exam session'}), 400
        
        # Check if progress record exists
        progress = PracticalProgress.query.filter_by(
            exam_session_id=exam_session_id,
            task_index=task_index
        ).first()
        
        if progress:
            progress.current_step = current_step
            progress.status = status
            progress.errors = json.dumps(errors)
            progress.attempts = (progress.attempts or 0) + 1
            if status == 'completed':
                progress.completion_time = datetime.utcnow()
        else:
            progress = PracticalProgress(
                exam_session_id=exam_session_id,
                task_index=task_index,
                current_step=current_step,
                status=status,
                errors=json.dumps(errors),
                attempts=1,
                start_time=datetime.utcnow() if status != 'not_started' else None
            )
            db.session.add(progress)
        
        # Update exam session
        exam_session = ExamSession.query.get(exam_session_id)
        if exam_session:
            exam_session.last_activity = datetime.utcnow()
        
        db.session.commit()
        
        logger.info(f"Practical progress saved: Session={exam_session_id}, Task{task_index}, Step={current_step}, Status={status}")
        
        return jsonify({
            'status': 'success',
            'message': 'Practical progress saved',
            'task_index': task_index
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error saving practical progress: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400


@app.route('/api/resume-exam', methods=['GET'])
def resume_exam():
    """Load previous exam state - for exam recovery"""
    try:
        student_name = request.args.get('student_name')
        exam_session_id = request.args.get('exam_session_id') or session.get('exam_session_id')
        
        if not exam_session_id and not student_name:
            return jsonify({'status': 'error', 'message': 'No session ID or student name provided'}), 400
        
        # Get exam session
        if exam_session_id:
            exam_session = ExamSession.query.get(exam_session_id)
        else:
            student = Student.query.filter_by(name=student_name).first()
            if not student:
                return jsonify({'status': 'error', 'message': 'Student not found'}), 404
            # Get most recent incomplete exam
            exam_session = ExamSession.query.filter_by(
                student_id=student.id,
                status='in_progress'
            ).order_by(ExamSession.start_time.desc()).first()
        
        if not exam_session:
            return jsonify({'status': 'error', 'message': 'No ongoing exam found'}), 404
        
        # Get all answers for this session
        answers = ExamAnswer.query.filter_by(exam_session_id=exam_session.id).all()
        answers_dict = {ans.question_index: ans.to_dict() for ans in answers}
        
        # Get all practical progress
        practical_progress = PracticalProgress.query.filter_by(exam_session_id=exam_session.id).all()
        practical_dict = {prog.task_index: prog.to_dict() for prog in practical_progress}
        
        session['exam_session_id'] = exam_session.id
        session['student_id'] = exam_session.student_id
        
        return jsonify({
            'status': 'success',
            'exam_session': exam_session.to_dict(),
            'answers': answers_dict,
            'practical_progress': practical_dict,
            'can_resume': exam_session.status == 'in_progress'
        }), 200
    except Exception as e:
        logger.error(f"Error resuming exam: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400


@app.route('/api/sync-all-state', methods=['POST'])
def sync_all_state():
    """Full state synchronization (Comprehensive Heartbeat)"""
    try:
        data = request.json
        exam_session_id = data.get('exam_session_id') or session.get('exam_session_id')
        current_question = data.get('current_question_index')
        all_answers = data.get('answers', {})  # { question_index: selected_answer }
        practical_progress_data = data.get('practical_progress', {})
        
        if not exam_session_id:
            return jsonify({'status': 'error', 'message': 'No active exam session'}), 400
        
        exam_session = ExamSession.query.get(exam_session_id)
        if not exam_session:
            return jsonify({'status': 'error', 'message': 'Exam session not found'}), 404
        
        # Update exam session metadata
        exam_session.current_question_index = current_question
        exam_session.last_activity = datetime.utcnow()
        exam_session.questions_attempted = len(all_answers)
        
        # Bulk save all answers
        for q_idx, answer_data in all_answers.items():
            if isinstance(q_idx, str):
                q_idx = int(q_idx)
            
            existing = ExamAnswer.query.filter_by(
                exam_session_id=exam_session_id,
                question_index=q_idx
            ).first()
            
            if existing:
                existing.selected_answer = answer_data.get('selected')
                existing.answer_time = datetime.utcnow()
            else:
                new_answer = ExamAnswer(
                    exam_session_id=exam_session_id,
                    question_index=q_idx,
                    selected_answer=answer_data.get('selected')
                )
                db.session.add(new_answer)
        
        db.session.commit()
        
        logger.info(f"Full state synced: Session={exam_session_id}, Q{current_question}, {len(all_answers)} answers")
        
        return jsonify({
            'status': 'success',
            'message': 'State synchronized successfully',
            'synced_at': datetime.utcnow().isoformat(),
            'questions_saved': len(all_answers)
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error syncing state: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400


@app.route('/api/exam-stats', methods=['GET'])
def exam_stats():
    """Get real-time exam statistics"""
    try:
        exam_session_id = request.args.get('exam_session_id') or session.get('exam_session_id')
        
        if not exam_session_id:
            return jsonify({'status': 'error', 'message': 'No active exam session'}), 400
        
        exam_session = ExamSession.query.get(exam_session_id)
        if not exam_session:
            return jsonify({'status': 'error', 'message': 'Exam not found'}), 404
        
        # Get statistics
        total_answers = ExamAnswer.query.filter_by(exam_session_id=exam_session_id).count()
        correct_answers = ExamAnswer.query.filter_by(
            exam_session_id=exam_session_id,
            is_correct=True
        ).count()
        practical_completed = PracticalProgress.query.filter_by(
            exam_session_id=exam_session_id,
            status='completed'
        ).count()
        
        return jsonify({
            'status': 'success',
            'exam_session_id': exam_session_id,
            'questions_attempted': total_answers,
            'correct_answers': correct_answers,
            'practical_tasks_completed': practical_completed,
            'total_questions': exam_session.total_questions,
            'current_question': exam_session.current_question_index,
            'last_activity': exam_session.last_activity.isoformat(),
            'session_status': exam_session.status
        }), 200
    except Exception as e:
        logger.error(f"Error getting exam stats: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400

# =================================================================
# ERROR HANDLERS
# =================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'status': 'error', 'message': 'Page not found'}), 404

@app.errorhandler(500)
def server_error(error):
    logger.error(f"Server error: {error}")
    return jsonify({'status': 'error', 'message': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info("=" * 80)
    logger.info("Starting Nayan Saathi Examination Platform")
    logger.info("Professional Application for Visually Impaired Students")
    logger.info("=" * 80)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True,
        threaded=True
    )