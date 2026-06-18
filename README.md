# Python Macro Recorder & Replayer

A lightweight Windows utility written in Python for recording and replaying mouse and keyboard macros. It runs in the console and uses global hotkeys for control.

## Features
- **Global Hotkeys:** Control recording and playback from any window.
- **Smart Recording:** Automatically merges fast clicks and key presses (under 0.2 seconds) into single actions to optimize the script.
- **Smooth Playback:** Mouse movements are interpolated for natural-looking transitions.
- **Infinite Loop:** Support for continuous macro execution by adding a `loop` keyword.
- **Safety Release:** Automatically releases all held keyboard keys when playback finishes or is interrupted.

## Hotkeys
- `Alt + R` — Start recording.
- `Alt + Shift + R` — Stop recording and save to file.
- `Alt + P` — Start playback.
- `Alt + Shift + P` — Stop playback.
- `Ctrl + C` — Exit the application.

## Installation & Usage
1. Install the required dependency:
```bash
pip install pynput
```
2. Run the main script:
```bash
python main.py
```

## Script Format (`action_record.txt`)
Recorded macros are saved as a plain text file named `action_record.txt`. Each line represents an action with a delay in seconds:
`delay action [parameters]`

Examples:
- `0.50 click_l 500 300` — Left mouse click at coordinates (500, 300).
- `0.10 key a` — Press and release the 'a' key.
- `1.00 mouse_l_down 100 100` — Press and hold the left mouse button.
- `0.20 key_down shift` — Press and hold the Shift key.

To enable infinite looping, add the word `loop` as the very first line of the `action_record.txt` file.

---

# Python Macro Recorder & Replayer

Легковесная утилита для Windows, написанная на Python, для записи и воспроизведения макросов мыши и клавиатуры. Работает в консоли и использует глобальные хоткеи для управления.

## Возможности
- **Глобальные хоткеи:** Управление записью и воспроизведением из любого окна.
- **Умная запись:** Автоматически объединяет быстрые клики и нажатия клавиш (менее 0.2 секунды) в одиночные действия для оптимизации скрипта.
- **Плавное воспроизведение:** Движения мыши интерполируются для естественных переходов.
- **Бесконечный цикл:** Поддержка непрерывного выполнения макроса с помощью ключевого слова `loop`.
- **Безопасный сброс:** Автоматически отпускает все удерживаемые клавиши при завершении или прерывании воспроизведения.

## Хоткеи
- `Alt + R` — Начать запись.
- `Alt + Shift + R` — Остановить запись и сохранить в файл.
- `Alt + P` — Запустить воспроизведение.
- `Alt + Shift + P` — Остановить воспроизведение.
- `Ctrl + C` — Выйти из приложения.

## Установка и запуск
1. Установите необходимую зависимость
```bash
pip install pynput
```
2. Запустите главный скрипт:
```bash
python main.py
```

## Формат скрипта (`action_record.txt`)
Записанные макросы сохраняются в виде обычного текстового файла с именем `action_record.txt`. Каждая строка представляет собой действие с задержкой в секундах:
`задержка действие [параметры]`

Примеры:
- `0.50 click_l 500 300` — Клик левой кнопкой мыши в координатах (500, 300).
- `0.10 key a` — Нажать и отпустить клавишу 'a'.
- `1.00 mouse_l_down 100 100` — Нажать и удерживать левую кнопку мыши.
- `0.20 key_down shift` — Нажать и удерживать Shift.

Чтобы включить бесконечный цикл, добавьте слово `loop` самой первой строкой в файле `action_record.txt`.
