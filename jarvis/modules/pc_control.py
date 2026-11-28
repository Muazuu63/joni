import os
import subprocess
import psutil
import datetime
from pathlib import Path

class PCController:
    """Controls the local Windows PC (Apps, Volume, Mouse/Keyboard, System Info)"""

    def __init__(self):
        pass

    def open_application(self, app_name: str) -> str:
        """Opens common Windows apps or websites"""
        app = app_name.lower().strip()
        common_apps = {
            "chrome": "start chrome",
            "browser": "start chrome",
            "notepad": "notepad",
            "calculator": "calc",
            "calc": "calc",
            "explorer": "explorer",
            "settings": "start ms-settings:",
            "task manager": "taskmgr",
            "youtube": "start https://www.youtube.com",
            "facebook": "start https://www.facebook.com",
            "quotex": "start https://quotex.com",
            "tradingview": "start https://www.tradingview.com",
        }

        for key, cmd in common_apps.items():
            if key in app:
                subprocess.Popen(cmd, shell=True)
                return f"[PC] Successfully opened {key}."

        # Fallback to direct shell execution
        try:
            subprocess.Popen(f"start {app_name}", shell=True)
            return f"[PC] Launched {app_name} via Windows Shell."
        except Exception as e:
            return f"[PC Error] Failed to open {app_name}: {str(e)}"

    def close_application(self, process_name: str) -> str:
        """Kills/closes a running process"""
        p_name = process_name.lower()
        if not p_name.endswith(".exe"):
            p_name += ".exe"
        try:
            res = subprocess.run(["taskkill", "/F", "/IM", p_name], capture_output=True, text=True)
            if res.returncode == 0:
                return f"[PC] Process {p_name} terminated."
            return f"[PC] Could not find or close {p_name}."
        except Exception as e:
            return f"[PC Error] Error killing {process_name}: {str(e)}"

    def get_system_status(self) -> dict:
        """Returns CPU, RAM, and Battery details"""
        cpu_percent = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()
        battery = psutil.sensors_battery()
        
        return {
            "cpu_usage": f"{cpu_percent}%",
            "ram_usage": f"{ram.percent}% (Used: {round(ram.used / (1024**3), 2)}GB / {round(ram.total / (1024**3), 2)}GB)",
            "battery": f"{battery.percent}% {'(Charging)' if battery and battery.power_plugged else ''}" if battery else "Desktop (No Battery)",
            "time": datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
        }

    def take_screenshot(self, save_path: str = None) -> str:
        """Takes a full screen screenshot"""
        try:
            import ctypes
            try:
                user32 = ctypes.windll.user32
                hdesk = user32.OpenDesktopW("Default", 0, False, 0x10000000)
                if hdesk:
                    user32.SetThreadDesktop(hdesk)
            except Exception:
                pass

            import pyautogui
            if not save_path:
                docs = Path.home() / "Pictures"
                docs.mkdir(parents=True, exist_ok=True)
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                save_path = str(docs / f"jarvis_screenshot_{timestamp}.png")
            pyautogui.screenshot(save_path)
            return f"[PC] Screenshot saved at: {save_path}"
        except Exception as e:
            return f"[PC Error] Could not take screenshot: {str(e)}"

    def execute_terminal_command(self, cmd: str) -> str:
        """Runs a safe shell command on the PC"""
        try:
            res = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
            output = res.stdout if res.stdout else res.stderr
            return output[:1000] if output else "[PC] Command completed with no output."
        except Exception as e:
            return f"[PC Error] Command execution failed: {str(e)}"
