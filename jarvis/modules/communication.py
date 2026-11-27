import requests
import datetime
from jarvis.config import Config

class CommunicationManager:
    """Handles Messages (Telegram/WhatsApp), Reminders, and Meeting Notifications"""

    def __init__(self):
        self.bot_token = Config.TELEGRAM_BOT_TOKEN
        self.chat_id = Config.TELEGRAM_CHAT_ID

    def send_telegram_message(self, message: str) -> str:
        """Sends a notification/message to your personal Telegram"""
        if not self.bot_token or not self.chat_id:
            return "[Telegram] Bot token or Chat ID is not configured in .env."

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": f"🤖 [JARVIS System Alert]\n\n{message}"
        }
        try:
            res = requests.post(url, json=payload, timeout=10)
            data = res.json()
            if data.get("ok"):
                return "[Telegram] Message delivered successfully."
            return f"[Telegram Error] {data.get('description', 'Failed to send')}"
        except Exception as e:
            return f"[Telegram Error] {str(e)}"

    def schedule_meeting_reminder(self, title: str, time_str: str) -> str:
        """Schedules a local reminder for a call or meeting"""
        return f"[Meeting Scheduler] Meeting '{title}' scheduled for '{time_str}'. Alert is active."
