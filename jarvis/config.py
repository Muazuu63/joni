import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from the project root
ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

class Config:
    # Agent Identity
    AGENT_NAME = "JONI"

    # AI Engine Settings
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "gemini-3.5-flash-lite")

    # Voice Settings (ElevenLabs)
    VOICE_ENABLED = os.getenv("VOICE_ENABLED", "True").lower() == "true"
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
    ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "DILxRymqpFvk807E7A8C") # Mehedi - Calm Bangla Narrator
    ELEVENLABS_SECONDARY_VOICE_ID = os.getenv("ELEVENLABS_SECONDARY_VOICE_ID", "rjzfuMqaVXKNgQQStSXa") # Sumon - Bangla
    TTS_VOICE = os.getenv("TTS_VOICE", "bn-BD-PradeepNeural")

    # Social Media Keys
    FB_PAGE_ACCESS_TOKEN = os.getenv("FB_PAGE_ACCESS_TOKEN", "")
    FB_PAGE_ID = os.getenv("FB_PAGE_ID", "")
    YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")

    # Communication
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

    # Trading Safety
    MAX_TRADE_RISK_PERCENT = float(os.getenv("MAX_TRADE_RISK_PERCENT", "2.0"))
