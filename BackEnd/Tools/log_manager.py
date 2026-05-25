import os
import threading
import time

os.makedirs("logs", exist_ok = True)

messages = []

def log_error(file_name: str, line_number: int, message: str) -> None:
    formatted_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    messages.append(f"{formatted_time} - Error in {file_name} at line {line_number}: {message}")

def thread_function() -> None:
    while True:
        if messages:
            with open("logs/error.log", "a") as f:
                f.write(messages.pop(0) + "\n")
        else:
            time.sleep(1)

threading.Thread(target = thread_function, daemon = False).start()
