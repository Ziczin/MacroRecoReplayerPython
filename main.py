import pynput
import time
import sys
import signal
import recorder

def handle_exit(signum, frame):
    raise KeyboardInterrupt

if __name__ == "__main__":
    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)

    print("Скрипт запущен.")
    print("Управление:")
    print("Alt + P         → Запустить воспроизведение")
    print("Alt + Shift + P → Остановить воспроизведение")
    print("Alt + R         → Начать запись")
    print("Alt + Shift + R → Остановить запись")
    print("Ctrl+C          → Выход")

    m_listener = pynput.mouse.Listener(on_click=recorder.on_click)
    k_listener = pynput.keyboard.Listener(on_press=recorder.on_press, on_release=recorder.on_release)
    m_listener.start()
    k_listener.start()

    try:
        while True:
            time.sleep(0.0001)
    except KeyboardInterrupt:
        print("\n👋 Выход.")
        recorder.cleanup()
        m_listener.stop()
        k_listener.stop()
        time.sleep(0.3)
        sys.exit(0)
