import win32gui
import win32process
import psutil
import os
import time
import threading
import pystray
from PIL import Image, ImageDraw

def get_outlook_window_count():
    count = 0
    def enum_windows_proc(hwnd, lparam):
        nonlocal count
        # Only count visible windows
        if win32gui.IsWindowVisible(hwnd):
            text = win32gui.GetWindowText(hwnd)
            classname = win32gui.GetClassName(hwnd)
            
            # Check if the window belongs to OUTLOOK.EXE
            try:
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                proc = psutil.Process(pid)
                if proc.name().upper() == "OUTLOOK.EXE":
                    # Outlook uses 'rctrl_renw_32' for its main mail/calendar windows
                    if "Outlook" in text or classname == "rctrl_renw_32":
                        count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
                
    win32gui.EnumWindows(enum_windows_proc, None)
    return count

def monitor_windows():
    print("Shield Active: Monitoring Outlook Window Count...")
    while True:
        win_count = get_outlook_window_count()
        if win_count > 0:
            print(f"Current Outlook Windows: {win_count}")
        
        if win_count > 1:
            print(f"⚠️ {win_count} windows detected! NUKING OUTLOOK...")
            os.system('taskkill /F /IM OUTLOOK.EXE /T')
            time.sleep(2) # Wait for cleanup
            
        time.sleep(60)

# --- Tray Icon Logic ---
def create_image():
    image = Image.new('RGB', (64, 64), color=(0, 120, 212))
    d = ImageDraw.Draw(image)
    d.rectangle((16, 16, 48, 48), fill=(255, 255, 255))
    return image

icon = pystray.Icon("OutlookGuard", create_image(), "Outlook Window Guard")
icon.menu = pystray.Menu(pystray.MenuItem("Quit", lambda i, item: i.stop()))

threading.Thread(target=monitor_windows, daemon=True).start()
icon.run()
