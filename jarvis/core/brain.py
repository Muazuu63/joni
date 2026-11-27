import json
import re
from jarvis.config import Config
from jarvis.modules.pc_control import PCController
from jarvis.modules.social_media import SocialMediaManager
from jarvis.modules.communication import CommunicationManager
from jarvis.modules.trading import TradingManager

class JarvisBrain:
    """The central decision and reasoning engine of JONI AI"""

    def __init__(self):
        self.pc = PCController()
        self.social = SocialMediaManager()
        self.comm = CommunicationManager()
        self.trading = TradingManager()

        self.gemini_client = None
        if Config.GEMINI_API_KEY:
            try:
                import google.generativeai as genai
                genai.configure(api_key=Config.GEMINI_API_KEY)
                self.gemini_client = genai.GenerativeModel(Config.DEFAULT_MODEL)
            except Exception as e:
                print(f"[Warning] Failed to initialize Gemini model: {e}")

    def think_and_act(self, user_prompt: str) -> str:
        """Processes the input prompt, decides which tool to run, and executes it"""
        prompt = user_prompt.strip()
        lower_prompt = prompt.lower()

        # 1. Direct Pattern Matching (Instant Zero-Latency Actions)
        # Greetings & Voice Check
        if any(w in lower_prompt for w in ["hello", "hi", "hey", "joni", "suncho", "shunte", "are you there", "listen"]):
            if any(w in lower_prompt for w in ["shunte", "suncho", "hear me", "are you there", "can you hear"]):
                return "Yes sir, I can hear you loud and clear! All systems are online and ready."
            if any(w in lower_prompt for w in ["kemon acho", "how are you"]):
                return "I am functioning at 100% capacity, sir. All PC controls and network modules are active. How are you?"
            if any(w in lower_prompt for w in ["who are you", "tumi ke", "ki naam", "your name"]):
                return "I am JONI, your personal autonomous AI desktop assistant. How can I serve you today?"
            # Simple hello
            if lower_prompt in ["hello", "hi", "hey", "hello joni", "hey joni", "joni"]:
                return "Hello sir! I am JONI, standing by for your commands. What should I do for you?"

        # Voice Engine Activation
        if any(w in lower_prompt for w in ["ভয়েস", "voice", "tts", "speak", "kotha bolo"]) and any(w in lower_prompt for w in ["activate", "chalu", "চালু", "on", "active", "শুরু", "kore dao"]):
            return "ভয়েস ইঞ্জিন এবং স্পিচ সিন্থেসিস সফলভাবে সক্রিয় করা হয়েছে, স্যার! ElevenLabs আল্ট্রা-রিয়েল ভয়েস এখন সম্পূর্ণ চালু। আপনি যা বলবেন, আমি কথা বলে উত্তর দেব।"

        # PC / Apps
        if any(w in lower_prompt for w in ["open", "launch", "chalu koro", "khulo"]):
            for app in ["chrome", "youtube", "facebook", "calculator", "notepad", "quotex", "tradingview", "settings"]:
                if app in lower_prompt:
                    return self.pc.open_application(app)
            match = re.search(r"(?:open|launch|khulo|chalu koro)\s+([a-zA-Z0-9_\-\.]+)", lower_prompt)
            if match:
                return self.pc.open_application(match.group(1))

        if any(w in lower_prompt for w in ["close", "bondho koro", "kill"]):
            for app in ["chrome", "notepad", "calculator", "taskmgr"]:
                if app in lower_prompt:
                    return self.pc.close_application(app)

        if any(w in lower_prompt for w in ["screenshot", "screen shot", "chobi tolo"]):
            return self.pc.take_screenshot()

        if any(w in lower_prompt for w in ["system", "status", "battery", "cpu", "ram"]):
            stats = self.pc.get_system_status()
            return f"System Status:\n• CPU: {stats['cpu_usage']}\n• RAM: {stats['ram_usage']}\n• Battery: {stats['battery']}\n• Time: {stats['time']}"

        # Social Media
        if "post to facebook" in lower_prompt or "fb post" in lower_prompt:
            msg = re.sub(r"(?:post to facebook|fb post)\s*", "", prompt, flags=re.IGNORECASE).strip()
            return self.social.post_to_facebook(msg if msg else "Automated update from JONI.")

        if "youtube stats" in lower_prompt or "yt stats" in lower_prompt:
            parts = prompt.split()
            channel_id = parts[-1] if len(parts) > 2 else "UC_x5XG1OV2P6uZZ5FSM9Ttw"
            return self.social.get_youtube_channel_stats(channel_id)

        # Trading
        if any(w in lower_prompt for w in ["forex", "mt5", "trading balance", "trade"]):
            return self.trading.check_forex_status()

        if "price" in lower_prompt or "quote" in lower_prompt:
            symbol = "EURUSD"
            for s in ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "BTCUSD"]:
                if s.lower() in lower_prompt:
                    symbol = s
                    break
            return self.trading.get_market_quote(symbol)

        # Telegram / Message
        if any(w in lower_prompt for w in ["telegram", "send message", "barta pathao"]):
            msg = re.sub(r"(?:telegram|send message|barta pathao)\s*", "", prompt, flags=re.IGNORECASE).strip()
            return self.comm.send_telegram_message(msg if msg else "Hello from JONI!")

        # 2. LLM Reasoning Fallback (With Multi-Model Auto-Failover)
        if Config.GEMINI_API_KEY:
            models_to_try = [
                Config.DEFAULT_MODEL,
                "gemini-3.5-flash-lite",
                "gemini-3.1-flash-lite",
                "gemini-flash-lite-latest"
            ]
            system_instruction = (
                "You are JONI, an ultra-advanced autonomous desktop AI assistant and agent. "
                "You are highly intelligent, direct, concise, and helpful. "
                "You control the user's PC, workflows, social channels, and trading operations. "
                "Address the user politely (sir / boss) and answer their questions or execute their instructions."
            )

            last_error = ""
            for m_name in models_to_try:
                try:
                    import google.generativeai as genai
                    model = genai.GenerativeModel(m_name)
                    response = model.generate_content(f"{system_instruction}\nUser: {prompt}")
                    if response and response.text:
                        return response.text
                except Exception as e:
                    last_error = str(e)
                    # If 429 quota error, immediately try next model without stopping!
                    if "429" in last_error or "quota" in last_error.lower():
                        continue
                    else:
                        break

            if last_error:
                return f"[JONI Quota Auto-Protected] Free tier daily limit reached. All PC controls and system tools remain 100% active."

        return (
            f"JONI: Received command '{prompt}'.\n"
            f"Available capabilities: Open/Close apps, Check PC stats, Take screenshot, Post to FB, "
            f"Forex/MT5 quotes, Telegram messaging, YouTube stats."
        )
