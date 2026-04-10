import cv2
import pytesseract
import speech_recognition as sr
import pyttsx3
from gtts import gTTS
from docx import Document
import winsound
import os
import re
import keyboard
import time
import threading
import sys
import random
import pygame

# ─────────────────────────────────────────────
# 🔹 INITIALIZATION & PATHS
# ─────────────────────────────────────────────
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# English Voice Engine
engine = pyttsx3.init()
voices = engine.getProperty('voices')
INSTRUCTION_VOICE = voices[0].id
FEEDBACK_VOICE = voices[1].id if len(voices) > 1 else voices[0].id

# Constants
EXAM_DURATION_MINUTES = 60
PRACTICAL_DOC_NAME = "work draft zeroui.docx"
ENCOURAGEMENT_LINES = [
    "That's correct!", "Spot on!", "Perfect!", "Well done!", "Excellent!",
    "Great job!", "Nicely done!", "You got it!", "Brilliant!", "That's right!"
]

# ─────────────────────────────────────────────
# 🔹 SHARED AUDIO FUNCTIONS
# ─────────────────────────────────────────────

def speak_instruction(text):
    """Clear English voice for instructions."""
    print(f"[Instruction]: {text}")
    engine.setProperty('voice', INSTRUCTION_VOICE)
    engine.setProperty('rate', 155)
    engine.say(text)
    engine.runAndWait()

def speak_feedback(text):
    """Warmer English voice for encouragement."""
    print(f"[Feedback]: {text}")
    engine.setProperty('voice', FEEDBACK_VOICE)
    engine.setProperty('rate', 165)
    engine.say(text)
    engine.runAndWait()

def speak_marathi(text):
    """Marathi voice using gTTS (for theory questions)."""
    if not text.strip(): return
    tts = gTTS(text=text, lang='mr')
    tts.save("output.mp3")
    os.startfile("output.mp3")
    time.sleep(0.5)

def start_ambient_sound(filepath="exam_ambience.mp3"):
    if os.path.exists(filepath):
        pygame.mixer.init()
        pygame.mixer.music.load(filepath)
        pygame.mixer.music.set_volume(0.15)
        pygame.mixer.music.play(loops=-1)

def stop_ambient_sound():
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()

def play_beep(type_name):
    if type_name == "success": winsound.Beep(1000, 200)
    elif type_name == "error": winsound.Beep(400, 500)

# ─────────────────────────────────────────────
# 🔹 THEORY EXAM: OCR & ANALYSIS
# ─────────────────────────────────────────────

def analyze_difficulty(question_text):
    words = question_text.strip().split()
    word_count = len(words)
    if word_count < 13: return "short", "Short question."
    elif word_count <= 24: return "medium", "Medium length question."
    else: return "long", "Long question ahead. Listen carefully."

def extract_clean_exam_content(raw_text):
    lines = raw_text.split('\n')
    final_lines = []
    found_start = False
    question_pattern = re.compile(r'(Q\s*\.?\s*\d+[\)\.]|\d+[\)\.])')
    for line in lines:
        line = line.strip()
        if not line: continue
        if not found_start:
            if question_pattern.search(line) or '?' in line:
                found_start = True
                final_lines.append(line)
        elif found_start:
            option_markers = ['अ]', 'ब]', 'क]', 'ड]', 'अ)', 'ब)', 'क)', 'ड)']
            if any(m in line for m in option_markers) or len(line) > 10:
                final_lines.append(line)
            if len(final_lines) >= 6: break
    return " . ".join(final_lines)

def split_question_options(text):
    parts = text.split(" . ")
    return parts[0] if len(parts) > 0 else "", parts[1:] if len(parts) > 1 else []

def timer_alert(total_minutes, exam_done_event):
    alert_minutes = [30, 15, 10, 5, 1]
    alerted = set()
    start_time = time.time()
    while not exam_done_event.is_set():
        remaining_min = (total_minutes * 60 - (time.time() - start_time)) / 60
        if remaining_min <= 0:
            speak_marathi("वेळ संपली आहे.") # Time is up
            break
        for threshold in alert_minutes:
            if threshold not in alerted and remaining_min <= threshold:
                speak_marathi(f"{threshold} मिनिटे उरली आहेत.")
                alerted.add(threshold)
        exam_done_event.wait(timeout=10)

# ─────────────────────────────────────────────
# 🔹 PRACTICAL EXAM: VOICE INTERACTION
# ─────────────────────────────────────────────

def listen_live():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=5)
            return r.recognize_google(audio).lower()
        except: return "silence"

def run_practical_exam():
    filename = PRACTICAL_DOC_NAME
    if not os.path.exists(filename):
        d = Document(); d.add_paragraph("First line."); d.add_paragraph("Second line text."); d.save(filename)

    current_step = 1
    speak_instruction("Attention! The practical examination has now started. Please be ready.")
    time.sleep(0.5)
    speak_instruction("Here is your question.")
    time.sleep(0.3)
    speak_instruction("Open the document named work draft zero u i dot docx. Navigate to the View menu, select line two, and apply bold formatting to it.")
    time.sleep(0.5)
    speak_feedback("You may now begin. Please speak your instructions clearly to complete each step. Good luck!")
    time.sleep(0.5)
    speak_instruction("You can speak your commands at any time.")

    while True:
        voice_input = listen_live()
        
        if current_step == 1: # Step 1: Navigation
            if "view" in voice_input:
                play_beep("success")
                speak_feedback(f"{random.choice(ENCOURAGEMENT_LINES)} You have opened the View menu.")
                current_step = 2
            elif voice_input == "silence":
                speak_instruction("I am still listening. You are at Step 1. Tell me the menu name to open.")

        elif current_step == 2: # Step 2: Selection
            if any(k in voice_input for k in ["2", "two", "second"]):
                play_beep("success")
                speak_feedback(f"{random.choice(ENCOURAGEMENT_LINES)} Line two is selected.")
                current_step = 3
            elif voice_input == "silence":
                speak_instruction("I am still listening. Tell me which line to select.")

        elif current_step == 3: # Step 3: Formatting
            if "bold" in voice_input or "b" in voice_input:
                try:
                    doc = Document(filename)
                    for run in doc.paragraphs[1].runs: run.bold = True
                    doc.save(filename)
                    play_beep("success")
                    stop_ambient_sound()
                    
                    success_msg = "Success! Your Response for this question has been saved successfully. Well done!! "
                    speak_feedback(success_msg)
                    
                    # Save audio to file and play as requested
                    engine.save_to_file(success_msg, "success_output.wav")
                    engine.runAndWait()
                    
                    if os.path.exists("success_output.wav"):
                        pygame.mixer.init()
                        s_sound = pygame.mixer.Sound("success_output.wav")
                        s_sound.play()
                        time.sleep(s_sound.get_length())
                    break
                except:
                    speak_feedback("Error: Please close the Word file first.")

# ─────────────────────────────────────────────
# 🔹 THEORY EXAM: INTERACTIVE KEYBOARD LOOP
# ─────────────────────────────────────────────

def theory_exam_loop(questions):
    current_q = 0; answers = {}; last_spoken = ""
    print("\n🎮 Controls: Q:Repeat Q | O:Repeat Opt | 1-4:Select | N:Next | B:Prev | ESC:Finish")
    
    while True:
        q_text, opts = questions[current_q]
        diff_lvl, diff_msg = analyze_difficulty(q_text)
        print(f"\n📘 Question {current_q + 1}/{len(questions)} [{diff_lvl.upper()}]")
        print(f"Question: {q_text}")
        
        speak_marathi(diff_msg)
        time.sleep(1.2)
        full_content = q_text + " . " + " . ".join(opts)
        speak_marathi(full_content)
        last_spoken = full_content

        navigate = False
        while not navigate:
            key = keyboard.read_key(suppress=True)
            time.sleep(0.05) # Debounce
            
            if key == 'q': speak_marathi(q_text)
            elif key == 'o': speak_marathi(" . ".join(opts))
            elif key == 'l': speak_marathi(last_spoken)
            elif key == '1' and len(opts) > 0:
                answers[current_q] = ('A', opts[0]); speak_marathi("पर्याय ए निवडला") # Option A selected
            elif key == 'n':
                if current_q < len(questions) - 1: current_q += 1; navigate = True
                else: speak_marathi("हा शेवटचा प्रश्न आहे.")
            elif key == 'b':
                if current_q > 0: current_q -= 1; navigate = True
            elif key == 'esc':
                speak_marathi("परीक्षा संपली. धन्यवाद.")
                return answers

# ─────────────────────────────────────────────
# 🔹 SYSTEM ENTRY & STARTUP
# ─────────────────────────────────────────────

def start_system():
    print("🎓 Welcome to Nayan Saathi")
    speak_instruction("Welcome to Nayan Saathi. Please enter your name.")
    name = input("Enter your name: ")
    speak_feedback(f"Hello {name}. Press S for Theory Exam or P for Practical Exam.")
    while True:
        key = keyboard.read_key(suppress=True)
        if key == 's': return name, "theory"
        if key == 'p': return name, "practical"

if __name__ == "__main__":
    # Check for Calibration Mode
    if len(sys.argv) > 1 and sys.argv[1] == "calibrate":
        print("Starting Calibration Mode...")
        # (Your old calibration logic can be placed here)
        sys.exit()

    student_name, mode = start_system()
    start_ambient_sound()

    if mode == "theory":
        img_paths = ['q1.png', 'q2.png']
        questions = []
        for p in img_paths:
            if os.path.exists(p):
                raw = pytesseract.image_to_string(cv2.imread(p), lang='mar+eng', config='--psm 6')
                clean = extract_clean_exam_content(raw)
                if clean: questions.append(split_question_options(clean))
        
        if questions:
            done_event = threading.Event()
            threading.Thread(target=timer_alert, args=(EXAM_DURATION_MINUTES, done_event), daemon=True).start()
            final_ans = theory_exam_loop(questions)
            done_event.set()
            print("\n📝 Final Results:", final_ans)
    else:
        run_practical_exam()

    stop_ambient_sound()
    print("Session Closed.")