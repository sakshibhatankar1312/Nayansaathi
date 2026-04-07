import keyboard

def register_hotkey(key, func):
    keyboard.add_hotkey(key, func)

def listen():
    keyboard.wait()