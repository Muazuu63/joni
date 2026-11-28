import os
import io
import base64
import requests
import tempfile
import subprocess
from pathlib import Path
from jarvis.config import Config

class ScreenAnalyzer:
    """Uses Gemini Multimodal Vision to analyze live desktop charts (Quotex, TradingView, MT5)"""

    def __init__(self):
        self.session = requests.Session()

    def capture_screenshot(self) -> bytes:
        """Captures the current desktop screen, resizes, and returns compressed JPEG bytes"""
        try:
            from PIL import ImageGrab, Image
            im = ImageGrab.grab()
            # Resize to 960x540 for instant upload and vision processing
            im.thumbnail((960, 540), Image.Resampling.BILINEAR)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=65)
            return buf.getvalue()
        except Exception:
            pass

        # Method 2: Fast PowerShell GDI Screen Grab
        try:
            temp_img = Path(tempfile.gettempdir()) / "joni_chart_capture.jpg"
            path_str = str(temp_img).replace("\\", "/")
            ps_script = f"""
            Add-Type -AssemblyName System.Windows.Forms
            Add-Type -AssemblyName System.Drawing
            $screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
            $bmp = New-Object System.Drawing.Bitmap $screen.Width, $screen.Height
            $graphics = [System.Drawing.Graphics]::FromImage($bmp)
            $graphics.CopyFromScreen($screen.Location, [System.Drawing.Point]::Empty, $screen.Size)
            $bmp.Save('{path_str}', [System.Drawing.Imaging.ImageFormat]::Jpeg)
            $graphics.Dispose()
            $bmp.Dispose()
            """
            subprocess.run(["powershell", "-Command", ps_script], capture_output=True, timeout=2.5)
            if temp_img.exists():
                data = temp_img.read_bytes()
                try:
                    temp_img.unlink()
                except:
                    pass
                return data
        except Exception:
            pass

        return b""

    def analyze_live_chart(self, target_platform: str = "Quotex") -> str:
        """Captures screen, feeds image to Gemini Vision, and returns trade signal analysis"""
        img_bytes = self.capture_screenshot()
        if not img_bytes:
            return (
                "বস, আপনার স্ক্রিনের লাইভ চার্ট দেখার চেষ্টা করেছি। "
                "দয়া করে কোওটেক্স (Quotex) বা ট্রেডিং চার্ট উইন্ডোটি স্ক্রিনের সামনে (Active Window) রাখুন, "
                "যাতে আমি ক্যান্ডেলস্টিকগুলো স্পষ্ট দেখতে পারি।"
            )

        img_b64 = base64.b64encode(img_bytes).decode("utf-8")

        prompt = (
            f"You are JONI, an expert technical algorithmic and price action analyst. "
            f"Analyze this live desktop screenshot focusing on the {target_platform} or trading chart visible.\n"
            f"TASKS:\n"
            f"1. Identify visible asset/currency pair, candle timeframe (e.g. 1M, 5M, 15S), and current price action.\n"
            f"2. Check Support & Resistance levels, Moving Averages/Bollinger Bands/RSI if visible, and trend direction.\n"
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
                "temperature": 0.3,
                "maxOutputTokens": 350
            }
        }

        try:
            res = self.session.post(url, json=body, timeout=7)
            if res.status_code == 200:
                data = res.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts and "text" in parts[0]:
                        return parts[0]["text"].strip()
            return f"বস, চার্টটি সম্পূর্ণ লোড হয়নি। দয়া করে কোওটেক্স ট্যাবটি স্ক্রিনে ফুলস্ক্রিন করে আবার ক্লিক করুন।"
        except Exception as e:
            return f"বস, চার্ট স্ক্যান করতে সাময়িক সমস্যা হয়েছে: {str(e)[:80]}"
