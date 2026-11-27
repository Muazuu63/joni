import requests
from jarvis.config import Config

class SocialMediaManager:
    """Manages Facebook Page and YouTube Automation"""

    def __init__(self):
        self.fb_token = Config.FB_PAGE_ACCESS_TOKEN
        self.fb_page_id = Config.FB_PAGE_ID
        self.yt_key = Config.YOUTUBE_API_KEY

    def post_to_facebook(self, message: str) -> str:
        """Publishes a text post to the configured Facebook Page"""
        if not self.fb_token or not self.fb_page_id:
            return "[Facebook] FB_PAGE_ACCESS_TOKEN or FB_PAGE_ID is missing in .env."

        url = f"https://graph.facebook.com/v19.0/{self.fb_page_id}/feed"
        payload = {
            "message": message,
            "access_token": self.fb_token
        }
        try:
            response = requests.post(url, data=payload)
            data = response.json()
            if "id" in data:
                return f"[Facebook] Successfully posted! Post ID: {data['id']}"
            else:
                return f"[Facebook Error] {data.get('error', {}).get('message', 'Unknown error')}"
        except Exception as e:
            return f"[Facebook Error] Failed to post: {str(e)}"

    def get_youtube_channel_stats(self, channel_id: str) -> str:
        """Fetches YouTube channel subscribers, view count, and video count"""
        if not self.yt_key:
            return "[YouTube] YOUTUBE_API_KEY is not configured in .env."

        url = f"https://www.googleapis.com/youtube/v3/channels?part=statistics,snippet&id={channel_id}&key={self.yt_key}"
        try:
            resp = requests.get(url)
            data = resp.json()
            items = data.get("items", [])
            if not items:
                return f"[YouTube] No channel found for ID: {channel_id}"

            item = items[0]
            title = item["snippet"]["title"]
            stats = item["statistics"]
            subs = stats.get("subscriberCount", "N/A")
            views = stats.get("viewCount", "N/A")
            vids = stats.get("videoCount", "N/A")

            return f"[YouTube] Channel: {title} | Subs: {subs} | Total Views: {views} | Videos: {vids}"
        except Exception as e:
            return f"[YouTube Error] {str(e)}"
