import pynput
import time
import os
import sys
import threading

pressed = set()
lock = threading.Lock()

def normalize(key):
    c = getattr(key, 'char', None)
    if c: return c.lower()
    n = getattr(key, 'name', '')
    if n: return n.lower().replace('_l', '').replace('_r', '')
    return str(key).lower()

def on_press(key):
    with lock:
        pressed.add(normalize(key))

def on_release(key):
    with lock:
        pressed.discard(normalize(key))

if __name__ == "__main__":
    with pynput.keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        try:
            while True:
                with lock:
                    current = sorted(pressed)
                os.system('cls' if os.name == 'nt' else 'clear')
                print("{" + " ".join(current) + "}")
                time.sleep(0.05)
        except KeyboardInterrupt:
            sys.exit(0)
