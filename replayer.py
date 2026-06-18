import pynput
import time
import math
import os
import threading
import ctypes

user32 = ctypes.windll.user32
playing = False
stop_event = threading.Event()
kb = pynput.keyboard.Controller()
ms = pynput.mouse.Controller()

def resolve_key(name):
    k_obj = getattr(pynput.keyboard.Key, name, None)
    if k_obj: return k_obj
    if len(name) == 1:
        layout = user32.GetKeyboardLayout(0)
        vk_state = user32.VkKeyScanExW(ord(name), layout)
        if vk_state == -1:
            return pynput.keyboard.KeyCode.from_vk(ord(name.upper()))
        vk = vk_state & 0xFFFF
        return pynput.keyboard.KeyCode.from_vk(vk)
    return name

def move_mouse_smooth(x, y, duration):
    start_x, start_y = ms.position
    dx = x - start_x
    dy = y - start_y
    distance = math.hypot(dx, dy)
    if distance == 0: return
    steps = max(int(distance), 1)
    step_delay = duration / steps
    if step_delay > 0:
        for i in range(1, steps + 1):
            if stop_event.is_set(): return
            ratio = i / steps
            ms.position = (int(start_x + dx * ratio), int(start_y + dy * ratio))
            time.sleep(step_delay)
    ms.position = (x, y)

def play(on_finish):
    global playing
    if playing:
        stop_event.set()
        print("Воспроизведение остановлено.")
        on_finish()
        return
    if not os.path.exists("action_record.txt"):
        print("❌ Файл action_record.txt не найден.")
        on_finish()
        return

    playing = True
    stop_event.clear()
    print("Воспроизведение запущено...")

    with open("action_record.txt", "r", encoding="utf-8") as f:
        lines = f.readlines()

    loop_mode = False
    if lines and lines[0].strip().startswith('loop'):
        loop_mode = True
        print("🔄 Бесконечный цикл активирован. Для остановки нажмите кнопку остановки.")
        lines = lines[1:] if len(lines) > 1 else []

    def execute_actions():
        i = 0
        while i < len(lines):
            if stop_event.is_set():
                return False
            line = lines[i].strip()
            i += 1
            if not line or line.startswith('#'):
                continue

            parts = line.split()
            if len(parts) < 2:
                continue

            delay = float(parts[0])

            action = parts[1]
            params = parts[2:]
            if action.startswith('move'):
                tx, ty = int(params[0]), int(params[1])
                move_mouse_smooth(tx, ty, delay)

            elif action.startswith('click_'):
                btn_char = action.split('_')[1]
                tx, ty = int(params[0]), int(params[1])
                move_mouse_smooth(tx, ty, delay)
                btn_obj = pynput.mouse.Button.left if btn_char == 'l' else pynput.mouse.Button.right
                time.sleep(0.001)
                ms.press(btn_obj)
                time.sleep(0.001)
                ms.release(btn_obj)

            elif action == 'key':
                k = resolve_key(params[0])
                kb.press(k)
                time.sleep(0.001)
                kb.release(k)

            elif action.startswith('mouse_'):
                _, btn_char, act = action.split('_')
                tx, ty = int(params[0]), int(params[1])
                move_mouse_smooth(tx, ty, delay)
                btn_obj = pynput.mouse.Button.left if btn_char == 'l' else pynput.mouse.Button.right
                if act == 'down':
                    ms.press(btn_obj)
                elif act == 'up':
                    ms.release(btn_obj)

            elif action.startswith('key_'):
                act = action.split('_')[1]
                k = resolve_key(params[0])
                if act == 'down':
                    kb.press(k)
                elif act == 'up':
                    kb.release(k)
        return True

    iteration = 0
    while True:
        if stop_event.is_set():
            break

        if loop_mode:
            iteration += 1
            if iteration == 1:
                print(f"🔄 Начало бесконечного цикла...")
            else:
                print(f"🔄 Перезапуск цикла #{iteration}...")

        success = execute_actions()

        if not success:
            break

        if not loop_mode:
            break

        if loop_mode:
            time.sleep(0.1)

            if stop_event.is_set():
                break

    playing = False
    print("Воспроизведение завершено." if not stop_event.is_set() else "Воспроизведение остановлено пользователем.")
    on_finish()
