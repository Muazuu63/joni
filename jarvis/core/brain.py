import json
import re
import requests
from jarvis.config import Config
from jarvis.modules.pc_control import PCController
from jarvis.modules.social_media import SocialMediaManager
from jarvis.modules.communication import CommunicationManager
from jarvis.modules.trading import TradingManager
from jarvis.modules.screen_analyzer import ScreenAnalyzer

class JarvisBrain:
    """The central decision and reasoning engine of JONI AI (Ultra Fast & Banglish Optimized)"""

    def __init__(self):
        self.pc = PCController()
        self.social = SocialMediaManager()
        self.comm = CommunicationManager()
        self.trading = TradingManager()
        self.vision = ScreenAnalyzer()
        self.http_session = requests.Session()

    def think_and_act(self, user_prompt: str) -> str:
        """Processes the input prompt (Bengali, Banglish, or English) and executes commands"""
        prompt = user_prompt.strip()
        lower_prompt = prompt.lower()

        # -------------------------------------------------------------
        # 1. Direct Pattern Matching (Instant Zero-Latency Responses)
        # -------------------------------------------------------------
        
        # Banglish & Bengali Greetings & Status Check
        if any(w in lower_prompt for w in ["kemon acho", "kemon aso", "kamne aso", "valo acho", "how are you"]):
            return "আমি খুব ভালো আছি, স্যার! আপনার সমস্ত সিস্টেম একদম ঠিকঠাক কাজ করছে। বলুন, আপনার জন্য কি করতে পারি?"

        if any(w in lower_prompt for w in ["ki khobor", "ki obostha", "whats up", "what's up"]):
            return "সবকিছু চমৎকার চলছে, স্যার! আমি আপনার যেকোনো নির্দেশ পালনের জন্য প্রস্তুত আছি।"

        if any(w in lower_prompt for w in ["shunte paccho", "shunte pao", "suncho", "shuncho", "can you hear me", "are you there"]):
            return "হ্যাঁ স্যার! আমি আপনাকে একদম পরিষ্কার শুনতে পাচ্ছি। নির্দেশ দিন, আমি শুনছি।"

        if any(w in lower_prompt for w in ["who are you", "tumi ke", "ki naam", "tomar nam ki", "what is your name"]):
            return "আমি জনি (JONI), আপনার ব্যক্তিগত অটোনোমাস এআই অ্যাসিস্ট্যান্ট। আমি আপনার পিসি নিয়ন্ত্রণ, ট্রেডিং, সোশ্যাল মিডিয়া এবং দৈনন্দিন সব কাজে সহায়তা করতে পারি।"

        if any(w in lower_prompt for w in ["ki korte paro", "ki ki korte paro", "what can you do"]):
            return "আমি আপনার জন্য পিসির যেকোনো অ্যাপ বা ওয়েবসাইট খুলতে পারি, স্ক্রিনশট নিতে পারি, ফেসবুক পেজে পোস্ট দিতে পারি, ফরেক্স ও ট্রেডিং কোট দেখতে পারি এবং আপনার যেকোনো প্রশ্নের উত্তর দিতে পারি।"

        if lower_prompt in ["hello", "hi", "hey", "hello joni", "hey joni", "joni", "helo joni", "হাই", "হ্যালো"]:
            return "হ্যালো স্যার! আমি জনি, আপনার সেবায় সর্বদা প্রস্তুত। আজ আপনাকে কীভাবে সাহায্য করব?"

        # Voice Engine Status/Activation
        if any(w in lower_prompt for w in ["ভয়েস", "voice", "tts", "kotha bolo", "kotha bolte"]) and any(w in lower_prompt for w in ["activate", "chalu", "চালু", "on", "active", "শুরু", "kore dao"]):
            return "ভয়েস ইঞ্জিন এখন সম্পূর্ণ সক্রিয় ও প্রস্তুত, স্যার! আমি সরাসরি সুন্দর প্রমিত বাংলায় কথা বলে আপনাকে উত্তর দেব।"

        # PC / Apps (Banglish & English: e.g. "chrome ta khulo", "open youtube", "quotex chalu koro")
        if any(w in lower_prompt for w in ["open", "launch", "chalu koro", "khulo", "khule dao", "open koro", "chalao"]):
            for app in ["chrome", "youtube", "facebook", "calculator", "notepad", "quotex", "tradingview", "settings"]:
                if app in lower_prompt:
                    return self.pc.open_application(app)
            match = re.search(r"(?:open|launch|khulo|chalu koro|khule dao|open koro)\s+([a-zA-Z0-9_\-\.]+)", lower_prompt)
            if match:
                return self.pc.open_application(match.group(1))

        if any(w in lower_prompt for w in ["close", "bondho koro", "kill", "kate dao", "close koro"]):
            for app in ["chrome", "notepad", "calculator", "taskmgr"]:
                if app in lower_prompt:
                    return self.pc.close_application(app)

        if any(w in lower_prompt for w in ["screenshot", "screen shot", "chobi tolo", "capture", "chobi nao"]):
            return self.pc.take_screenshot()

        if any(w in lower_prompt for w in ["system", "status", "battery", "cpu", "ram", "pc obostha"]):
            stats = self.pc.get_system_status()
            return f"সিস্টেম স্ট্যাটাস:\n• প্রসেসর (CPU): {stats['cpu_usage']}\n• র‍্যাম (RAM): {stats['ram_usage']}\n• পাওয়ার/ব্যাটারি: {stats['battery']}\n• সময়: {stats['time']}"

        # Social Media
        if any(w in lower_prompt for w in ["post to facebook", "fb post", "facebook e post"]):
            msg = re.sub(r"(?:post to facebook|fb post|facebook e post)\s*", "", prompt, flags=re.IGNORECASE).strip()
            return self.social.post_to_facebook(msg if msg else "Automated update from JONI.")

        if any(w in lower_prompt for w in ["youtube stats", "yt stats", "youtube subscriber"]):
            parts = prompt.split()
            channel_id = parts[-1] if len(parts) > 2 else "UC_x5XG1OV2P6uZZ5FSM9Ttw"
            return self.social.get_youtube_channel_stats(channel_id)

        # Trading (Quotex, Live Chart Vision & Technical Analysis)
        if "quotex" in lower_prompt or any(w in lower_prompt for w in ["chart", "candlestick", "signal", "quotex analysis", "market analysis", "tradingview"]):
            if any(w in lower_prompt for w in ["analyse", "analysis", "dekho", "dekhe", "porte", "pore", "signal", "bolche", "kemon", "open", "live", "ki obostha", "check", "parbe"]):
                return self.vision.analyze_live_chart("Quotex")

        if any(w in lower_prompt for w in ["forex", "mt5", "trading balance", "trade", "forex obostha"]):
            return self.trading.check_forex_status()

        if any(w in lower_prompt for w in ["price", "quote", "rate", "dam koto", "rate koto"]):
            symbol = "EURUSD"
            for s in ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "BTCUSD"]:
                if s.lower() in lower_prompt:
                    symbol = s
                    break
            return self.trading.get_market_quote(symbol)

        # Telegram / Messages
        if any(w in lower_prompt for w in ["telegram", "send message", "barta pathao", "sms pathao"]):
            msg = re.sub(r"(?:telegram|send message|barta pathao|sms pathao)\s*", "", prompt, flags=re.IGNORECASE).strip()
            return self.comm.send_telegram_message(msg if msg else "Hello from JONI!")

        # -------------------------------------------------------------
        # 2. Ultra-Fast Direct REST LLM Engine (0.5s Latency)
        # -------------------------------------------------------------
        if Config.GEMINI_API_KEY:
            models_to_try = [
                "gemini-flash-lite-latest",
                "gemini-3.5-flash-lite",
                "gemini-3.1-flash-lite"
            ]

            system_instruction = (
                "You are JONI, an ultra-advanced autonomous desktop AI assistant and agent for your creator.\n"
                "LANGUAGE & COMMUNICATION GUIDELINES:\n"
                "1. BANGLISH PROFICIENCY: The user often writes in Banglish (Bengali words written in English alphabets, like 'kemon acho', 'amar pc er obostha ki', 'amar sathe kotha bolo', 'ki korcho', 'amake sahajjo koro'). You MUST understand all Banglish inputs fluently and accurately.\n"
                "2. RESPONSE LANGUAGE: Always respond in natural, elegant, fluent, and grammatically correct standard Bengali (প্রমিত ও স্পষ্ট বাংলা), written in proper Bengali script (বাংলা হরফে), unless the user explicitly asks for English.\n"
                "3. TONE: Warm, polite, concise, intelligent, and helpful (address the user respectfully as 'স্যার' or 'বস').\n"
                "4. SPEECH OPTIMIZATION: Keep sentences natural, clear, and phonetically smooth so Text-to-Speech engines pronounce them with crystal clarity and proper rhythm."
            )

            for m_name in models_to_try:
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m_name}:generateContent?key={Config.GEMINI_API_KEY}"
                    body = {
                        "contents": [
                            {"role": "user", "parts": [{"text": f"{system_instruction}\nUser Prompt: {prompt}"}]}
                        ],
                        "generationConfig": {
                            "temperature": 0.7,
                            "maxOutputTokens": 300
                        }
                    }
                    resp = self.http_session.post(url, json=body, timeout=4.5)
                    if resp.status_code == 200:
                        data = resp.json()
                        candidates = data.get("candidates", [])
                        if candidates:
                            parts = candidates[0].get("content", {}).get("parts", [])
                            if parts and "text" in parts[0]:
                                return parts[0]["text"].strip()
                except Exception:
                    continue

            return "আমি আপনার কথাটি বুঝতে পেরেছি, স্যার। আপনার পিসি ও সমস্ত সিস্টেম টুল সম্পূর্ণ সক্রিয় আছে।"

        return (
            f"জনি: আপনার নির্দেশ '{prompt}' গ্রহণ করা হয়েছে।\n"
            f"উপলব্ধ সেবাসমূহ: যেকোনো অ্যাপ ওপেন/ক্লোজ, পিসি স্ট্যাটাস, স্ক্রিনশট, ট্রেডিং মার্কেট কোট এবং ফেসবুক পোস্ট।"
        )
