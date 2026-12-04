"""ESPKey - tray app. Controls Chrome volume + media keys from an ESP8266 macro pad."""
import os
import sys
import time
import ctypes
import threading
import winreg

import comtypes
import serial
import serial.tools.list_ports
import pyautogui
import pystray
from PIL import Image, ImageDraw
from pycaw.pycaw import AudioUtilities

pyautogui.FAILSAFE = False

APP_NAME = "ESPKey"
BROWSERS = {"chrome.exe"}      # add "msedge.exe", "firefox.exe" if needed
STEP = 0.05
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

# ---------- single instance ----------
_mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "ESPKey_single_instance")
if ctypes.windll.kernel32.GetLastError() == 183:
    sys.exit(0)

# ---------- actions ----------
def browser_volumes():
    for s in AudioUtilities.GetAllSessions():
        if s.Process and s.Process.name().lower() in BROWSERS:
            yield s.SimpleAudioVolume

def change_volume(delta):
    for v in browser_volumes():
        v.SetMasterVolume(max(0.0, min(1.0, v.GetMasterVolume() + delta)), None)

def toggle_mute():
    for v in browser_volumes():
        v.SetMute(not v.GetMute(), None)

ACTIONS = {
    "VOL_UP":     lambda: change_volume(+STEP),
    "VOL_DOWN":   lambda: change_volume(-STEP),
    "MUTE":       toggle_mute,
    "NEXT":       lambda: pyautogui.press("nexttrack"),
    "PLAY_PAUSE": lambda: pyautogui.press("playpause"),
    "PREV":       lambda: pyautogui.press("prevtrack"),
}

# ---------- state ----------
stop = threading.Event()
paused = threading.Event()
status = {"text": "Searching for board...", "connected": False}
icon = None

def make_icon(connected):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((4, 4, 60, 60), radius=10, fill=(40, 40, 40, 255))
    color = (60, 200, 90, 255) if connected else (150, 150, 150, 255)
    for r in range(2):
        for c in range(3):
            x, y = 12 + c * 14, 18 + r * 16
            d.rectangle((x, y, x + 10, y + 10), fill=color)
    return img

def set_status(text, connected):
    status["text"] = text
    if status["connected"] != connected:
        status["connected"] = connected
        if icon:
            icon.icon = make_icon(connected)
    if icon:
        icon.update_menu()

def find_port():
    for p in serial.tools.list_ports.comports():
        if any(k in p.description for k in ("CH340", "CP210", "USB Serial", "USB-SERIAL")):
            return p.device
    return None

# ---------- worker ----------
def worker():
    comtypes.CoInitialize()
    while not stop.is_set():
        if paused.is_set():
            set_status("Paused (port released)", False)
            stop.wait(0.5)
            continue
        port = find_port()
        if not port:
            set_status("Board not found - plug it in", False)
            stop.wait(2)
            continue
        try:
            with serial.Serial(port, 115200, timeout=1) as ser:
                time.sleep(2)
                ser.reset_input_buffer()
                set_status(f"Connected on {port}", True)
                while not stop.is_set() and not paused.is_set():
                    line = ser.readline().decode(errors="ignore").strip()
                    if line in ACTIONS:
                        try:
                            ACTIONS[line]()
                        except Exception:
                            pass
        except (serial.SerialException, OSError):
            pass
        set_status("Reconnecting...", False)
        stop.wait(2)

# ---------- autostart ----------
def exe_command():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return f'"{pyw}" "{os.path.abspath(__file__)}"'

def autostart_enabled():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, APP_NAME)
            return True
    except OSError:
        return False

def set_autostart(on):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
        if on:
            winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, exe_command())
        else:
            try:
                winreg.DeleteValue(k, APP_NAME)
            except OSError:
                pass

def first_run_setup():
    flag = os.path.join(os.environ.get("APPDATA", "."), APP_NAME, "configured")
    if not os.path.exists(flag):
        os.makedirs(os.path.dirname(flag), exist_ok=True)
        set_autostart(True)
        open(flag, "w").close()

# ---------- tray menu ----------
def on_toggle_pause(icon_, item):
    if paused.is_set():
        paused.clear()
    else:
        paused.set()

def on_toggle_autostart(icon_, item):
    set_autostart(not autostart_enabled())

def on_quit(icon_, item):
    stop.set()
    icon_.stop()

def main():
    global icon
    first_run_setup()
    menu = pystray.Menu(
        pystray.MenuItem(lambda item: status["text"], None, enabled=False),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Pause (release port for Arduino IDE)", on_toggle_pause,
                         checked=lambda item: paused.is_set()),
        pystray.MenuItem("Start with Windows", on_toggle_autostart,
                         checked=lambda item: autostart_enabled()),
        pystray.MenuItem("Quit", on_quit),
    )
    icon = pystray.Icon(APP_NAME, make_icon(False), APP_NAME, menu)
    threading.Thread(target=worker, daemon=True).start()
    icon.run()

if __name__ == "__main__":
    main()
