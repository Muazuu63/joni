import os
import io
import base64
import requests
import tempfile
import subprocess
import ctypes
from pathlib import Path
from jarvis.config import Config

class ScreenAnalyzer:
    """Uses Gemini Multimodal Vision to analyze live desktop charts (Quotex, TradingView, MT5)"""

    def __init__(self):
        self.session = requests.Session()

    def _attach_user_desktop(self):
        """Attaches current thread to the interactive user 'Default' desktop to prevent black screenshots"""
        try:
            user32 = ctypes.windll.user32
            hdesk = user32.OpenDesktopW("Default", 0, False, 0x10000000)
            if hdesk:
                user32.SetThreadDesktop(hdesk)
        except Exception:
            pass

    def capture_screenshot(self, target_keywords=None) -> bytes:
        """Captures the live user desktop or specific trading window, and returns compressed JPEG bytes"""
        self._attach_user_desktop()

        if target_keywords is None:
            target_keywords = ["quotex", "tradingview", "mt5", "metatrader", "trade"]

        try:
            from PIL import ImageGrab, Image
            import win32gui

            target_hwnd = None
            def enum_cb(hwnd, _):
                nonlocal target_hwnd
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd).lower()
                    if any(k in title for k in target_keywords):
                        target_hwnd = hwnd

            try:
                win32gui.EnumWindows(enum_cb, None)
            except Exception:
                pass

            # If specific trading window found, grab its bounding box
            im = None
            if target_hwnd:
                try:
                    rect = win32gui.GetWindowRect(target_hwnd)
                    # Ensure valid positive dimensions
                    if rect[2] > rect[0] and rect[3] > rect[1]:
                        im = ImageGrab.grab(bbox=rect)
                except Exception:
                    im = None

            # Fallback to full screen grab
            if not im:
                im = ImageGrab.grab()

            # Resize to optimal 1280x720 for fast vision upload and high clarity
            im.thumbnail((1280, 720), Image.Resampling.BILINEAR)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=75)
            data = buf.getvalue()
            if len(data) > 1000:
                return data
        except Exception:
            pass

        # Method 2: Fallback to mss
        try:
            import mss
            from PIL import Image
            with mss.MSS() as sct:
                monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
                sct_img = sct.grab(monitor)
                im = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                im.thumbnail((1280, 720), Image.Resampling.BILINEAR)
                buf = io.BytesIO()
                im.save(buf, format="JPEG", quality=75)
                return buf.getvalue()
        except Exception:
            pass

        return b""

    def analyze_live_chart(self, target_platform: str = "Quotex") -> str:
        """Captures screen, feeds image to Gemini Vision, and returns trade signal analysis"""
        img_bytes = self.capture_screenshot()
        if not img_bytes:
            return (
                "বস, আপনার স্ক্রিনের লাইভ চার্ট রিড করতে পারছি না। "
                "দয়া করে কোওটেক্স (Quotex) বা ট্রেডিং চার্ট উইন্ডোটি স্ক্রিনে অ্যাক্টিভ রাখুন।"
            )

        img_b64 = base64.b64encode(img_bytes).decode("utf-8")

        prompt = (
            f"You are JONI, an expert technical algorithmic and price action analyst. "
            f"Analyze this live desktop screenshot focusing on the {target_platform} or visible trading chart.\n"
            f"TASKS:\n"
            f"1. Identify visible asset/currency pair, candle timeframe (e.g. 1M, 5M, 15S), and current price action.\n"
            f"2. Check Support & Resistance levels, Moving Averages/Bollinger Bands/RSI/indicators, and trend direction.\n"
            f"3. Give a clear actionable binary trade signal: Direction (CALL / PUT / WAIT), estimated win probability (%), and concise reason.\n"
            f"4. Format in natural, fluent, elegant Bengali (প্রমিত ও স্পষ্ট বাংলা) with direct advice for the user."
        )

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent?key={Config.GEMINI_API_KEY}"
        body = {
            "contents": [{
                "role": "user",
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/jpeg", "data": img_b64}}
                ]
            }],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 450
            }
        }

        try:
            res = self.session.post(url, json=body, timeout=10)
            if res.status_code == 200:
                data = res.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts and "text" in parts[0]:
                        return parts[0]["text"].strip()
            return f"বস, চার্টটি সম্পূর্ণ লোড হয়নি। দয়া করে কোওটেক্স পেজটি স্ক্রিনে রেখে আবার চেষ্টা করুন।"
        except Exception as e:
            return f"বস, চার্ট স্ক্যান করতে সাময়িক সমস্যা হয়েছে: {str(e)[:80]}"
