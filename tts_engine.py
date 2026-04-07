import pyttsx3
import config

engine = pyttsx3.init()
engine.setProperty('rate', config.DEFAULT_RATE)

def speak(text):
    print("🔊:", text)
    engine.say(text)
    engine.runAndWait()

def set_speed(rate):
    engine.setProperty('rate', rate)