import threading
import time
from tts_engine import speak

def start_timer(total_minutes=60):
    def run():
        remaining = total_minutes
        checkpoints = [30, 15, 10, 5, 1]

        while remaining > 0:
            time.sleep(60)
            remaining -= 1

            if remaining in checkpoints:
                speak(f"{remaining} minutes remaining")

    thread = threading.Thread(target=run, daemon=True)
    thread.start()