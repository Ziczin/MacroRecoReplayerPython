import pynput
import time
import threading
import replayer

FILE = "action_record.txt"
raw_events = []
recording = False
pending_start = False
active_keys = set()
lock = threading.Lock()

kb = pynput.keyboard.Controller()

ALL_KEYS_TO_RELEASE = [
    pynput.keyboard.Key.alt_l, pynput.keyboard.Key.alt_r,
    pynput.keyboard.Key.shift_l, pynput.keyboard.Key.shift_r,
    pynput.keyboard.Key.ctrl_l, pynput.keyboard.Key.ctrl_r,
    pynput.keyboard.Key.cmd_l, pynput.keyboard.Key.cmd_r,
    pynput.keyboard.Key.space, pynput.keyboard.Key.tab,
    pynput.keyboard.Key.enter, pynput.keyboard.Key.backspace,
    pynput.keyboard.Key.delete, pynput.keyboard.Key.esc,
    pynput.keyboard.Key.insert, pynput.keyboard.Key.home,
    pynput.keyboard.Key.end, pynput.keyboard.Key.page_up,
    pynput.keyboard.Key.page_down, pynput.keyboard.Key.up,
    pynput.keyboard.Key.down, pynput.keyboard.Key.left,
    pynput.keyboard.Key.right, pynput.keyboard.Key.caps_lock,
    pynput.keyboard.Key.num_lock, pynput.keyboard.Key.scroll_lock,
    pynput.keyboard.Key.f1, pynput.keyboard.Key.f2, pynput.keyboard.Key.f3,
    pynput.keyboard.Key.f4, pynput.keyboard.Key.f5, pynput.keyboard.Key.f6,
    pynput.keyboard.Key.f7, pynput.keyboard.Key.f8, pynput.keyboard.Key.f9,
    pynput.keyboard.Key.f10, pynput.keyboard.Key.f11, pynput.keyboard.Key.f12
]
CHAR_KEYS = "abcdefghijklmnopqrstuvwxyz0123456789`-=[]\\;',./~!@#$%^&*()_+{}|:\"<>?"

def normalize(key):
    c = getattr(key, 'char', None)
    if c: return c.lower()
    n = getattr(key, 'name', '')
    if n: return n.lower().replace('_l', '').replace('_r', '')
    return str(key).lower()

def release_all_keys():
    for k in ALL_KEYS_TO_RELEASE: kb.release(k)
    for c in CHAR_KEYS: kb.release(c)

def start_rec_delayed():
    global recording, raw_events, pending_start
    time.sleep(0.5)
    with lock:
        if pending_start:
            pending_start = False
            raw_events.clear()
            recording = True
            print("▶ Запись начата.")

def start_rec_trigger():
    global pending_start
    with lock:
        if not recording:
            pending_start = True
            threading.Thread(target=start_rec_delayed, daemon=True).start()
            print("⏳ Ожидание 0.5с до начала записи...")

def stop_rec():
    global recording
    with lock:
        recording = False
        pending_start = False
        events = list(raw_events)
    release_all_keys()

    lines = []
    last_ts = 0.0
    i = 0
    is_first = True
    while i < len(events):
        t, typ, name, x, y = events[i]
        delay = t - last_ts
        if is_first:
            delay = 0.5
            is_first = False
        last_ts = t
        i += 1

        if typ == 'mouse_down' and i < len(events):
            nt, ntyp, nname, nx, ny = events[i]
            if ntyp == 'mouse_up' and nname == name:
                dur = nt - t
                if dur < 0.2:
                    lines.append(f"{delay:.2f} click_{name} {x} {y}")
                    last_ts = nt
                    i += 1
                    continue

        if typ == 'key_down' and i < len(events):
            nt, ntyp, nname, nx, ny = events[i]
            if ntyp == 'key_up' and nname == name:
                dur = nt - t
                if dur < 0.2:
                    lines.append(f"{delay:.2f} key {name}")
                    last_ts = nt
                    i += 1
                    continue

        if typ.startswith('mouse_'):
            act = typ.split('_')[1]
            lines.append(f"{delay:.2f} mouse_{name}_{act} {x} {y}")
        else:
            lines.append(f"{delay:.2f} {typ} {name}")

    with open(FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("⏹ Запись завершена. Файл сохранен.")

def on_press(key):
    global recording
    name = normalize(key)
    with lock:
        active_keys.add(name)
        if recording:
            raw_events.append((time.monotonic(), 'key_down', name, 0, 0))

    # ✅ Читаем состояние клавиш под защитой lock
    with lock:
        is_alt = 'alt' in active_keys
        is_shift = 'shift' in active_keys

    if is_alt:
        target = None
        if hasattr(key, 'char') and key.char:
            target = key.char.lower()
        elif hasattr(key, 'vk'):
            if key.vk == 82: target = 'r'
            elif key.vk == 80: target = 'p'
        elif name in ('r', 'p'):
            target = name

        if target == 'r':
            if is_shift: stop_rec()
            else: start_rec_trigger()
            return

        elif target == 'p':
            if is_shift:
                # ✅ Alt + Shift + P → Остановить воспроизведение
                if replayer.playing:
                    replayer.stop_event.set()
                    print("⏹ Воспроизведение остановлено.")
                else:
                    print("⏸ Воспроизведение не запущено.")
            else:
                # ✅ Alt + P → Запустить воспроизведение
                if not replayer.playing:
                    threading.Thread(target=replayer.play, args=(release_all_keys,), daemon=True).start()
                else:
                    print("⚠️ Воспроизведение уже активно.")
            return

def on_release(key):
    global recording
    name = normalize(key)
    with lock:
        active_keys.discard(name)
        if recording:
            raw_events.append((time.monotonic(), 'key_up', name, 0, 0))

def on_click(x, y, button, pressed_state):
    if not recording: return
    btn = "l" if button == pynput.mouse.Button.left else "r"
    typ = f"mouse_{'down' if pressed_state else 'up'}"
    with lock:
        raw_events.append((time.monotonic(), typ, btn, x, y))

def cleanup():
    release_all_keys()
