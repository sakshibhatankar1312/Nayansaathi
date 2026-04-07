from screen_capture import capture_region
from ocr_engine import extract_text
from tts_engine import speak, set_speed
from hotkeys import register_hotkey, listen
from state_manager import load_state, save_state
from timer import start_timer
from logger import log_action
import config

state = load_state()
current_question = state["current_question"]

last_question = ""
last_options = []

# ===== FUNCTIONS =====

def read_question():
    global last_question

    img = capture_region(config.REGIONS["question"])
    text = extract_text(img)

    last_question = text
    speak(f"Question {current_question}. {text}")

def read_options():
    global last_options

    options = []
    for key in ["option_a", "option_b", "option_c", "option_d"]:
        img = capture_region(config.REGIONS[key])
        text = extract_text(img)
        options.append(text)

    last_options = options

    for i, opt in enumerate(options):
        speak(f"Option {chr(65+i)}. {opt}")

def repeat_question():
    speak(last_question)

def repeat_options():
    for i, opt in enumerate(last_options):
        speak(f"Option {chr(65+i)}. {opt}")

def next_question():
    global current_question
    current_question += 1
    save_state({"current_question": current_question, "flagged": []})
    speak(f"Moving to question {current_question}")

def select_answer():
    log_action(f"Question {current_question} answered")
    speak("Answer recorded")

# ===== HOTKEYS =====

register_hotkey("q", read_question)
register_hotkey("o", read_options)
register_hotkey("r", repeat_question)
register_hotkey("t", repeat_options)
register_hotkey("n", next_question)
register_hotkey("s", select_answer)
register_hotkey("+", lambda: set_speed(220))
register_hotkey("-", lambda: set_speed(140))

# ===== START =====

speak(f"Resuming from question {current_question}")
start_timer(60)

listen()