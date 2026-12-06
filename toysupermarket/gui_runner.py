import FreeSimpleGUI as sg
import subprocess
import sys
from toysupermarket.config import PROJECT_ROOT
from toysupermarket.defs import *
import threading
from toysupermarket.utils import kill_dups

kill_dups('toysupermarket.gui_runner')
pad_x = int(WINDOW_SIZE[0] * 0.25)
pad_y = int(WINDOW_SIZE[1] * 0.25)
layout = [
    [sg.Column(
        [
            [sg.Button('🛒',
                        key='START',
                        font=('Helvetica', 80),
                        size=(10, 10),
                        button_color=('white', "#8000FF"),
                        pad=(pad_x, pad_y))],
            [sg.Button('⏻ Shutdown', key='SHUTDOWN', font=('Helvetica', 32), size=(10, 2), button_color=('white', 'red'), pad=(pad_x, 0))]
        ],
        justification="center",
        vertical_alignment="center",
        expand_x=True,
        expand_y=True
    )]
]

window = sg.Window(
    'Toy Supermarket Launcher',
    layout,
    finalize=True,
    resizable=True,
    element_justification='center',
    keep_on_top=True,
    size=WINDOW_SIZE,
    # location=(100, 100),
    return_keyboard_events=True
)
window.Maximize()


def start_main_app():
    # Accept done_event for signaling
    import time
    def _start(done_event=None):
        subprocess.Popen([sys.executable, '-m', 'toysupermarket'], cwd=PROJECT_ROOT)
        time.sleep(2.5)  # Simulate work, or replace with actual wait logic
        if done_event:
            done_event.set()
    return _start

while True:
    event, _ = window.read()
    if event in (sg.WINDOW_CLOSED, 'Exit', 'q', 'Q') or (isinstance(event, str) and (event.lower().startswith('q') or event == 'q:81' or event == 'Q:81')):
        window.close()
        break
    if event == 'START':
        window.TKroot.attributes('-topmost', True)  # Force on top
        window['START'].update(disabled=True)
        # Threading event for signaling
        done_event = threading.Event()
        # Start main app in a thread
        t = threading.Thread(target=start_main_app(), args=(done_event,), daemon=True)
        t.start()
        # Show popup loading bar
        layout = [
            [sg.Text("Loading Toy Supermarket...", font=("Helvetica", 20))],
            [sg.ProgressBar(100, orientation='h', size=(30, 20), key='-PROG-', bar_color=('green', 'lightgray'))],
            [sg.Button("Exit")]
        ]
        loading_popup = sg.Window("Thread Progress", layout, finalize=True, keep_on_top=True, modal=True, size=(400, 180))
        progress = 0
        while True:
            event_popup, _ = loading_popup.read(timeout=100)
            if event_popup in (sg.WINDOW_CLOSED, "Exit"):
                break
            if not done_event.is_set():
                progress = (progress + 3) % 105
                loading_popup['-PROG-'].update(progress)
            else:
                loading_popup['-PROG-'].update(100)
                break
        loading_popup.close()
        window.TKroot.attributes('-topmost', False)  # Force on top
        window['START'].update(disabled=False)
    if event == 'SHUTDOWN':
        answer = sg.popup_yes_no("Are you sure you want to shutdown the system?", title="Shutdown", keep_on_top=True)
        if answer == 'Yes':
            import platform
            import os
            if platform.system() == 'Windows':
                os.system('shutdown /s /t 1')
            else:
                os.system('shutdown -h now')
            window.close()
            break
