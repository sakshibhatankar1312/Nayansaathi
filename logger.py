from datetime import datetime

def log_action(text):
    with open("log.txt", "a") as f:
        f.write(f"{datetime.now()} - {text}\n")