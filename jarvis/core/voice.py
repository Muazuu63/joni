import os
import requests
import tempfile
import subprocess
import threading
import asyncio
from jarvis.config import Config

class VoiceEngine:
    """Manages Text-to-Speech (TTS) with authentic native Bengali pronunciation and ultra-low latency"""

    def __init__(self):
        self.enabled = Config.VOICE_ENABLED
        self.eleven_key = Config.ELEVENLABS_API_KEY
        self.primary_voice = Config.ELEVENLABS_VOICE_ID           # DILxRymqpFvk807E7A8C
        self.secondary_voice = Config.ELEVENLABS_SECONDARY_VOICE_ID # rjzfuMqaVXKNgQQStSXa
        self.default_eleven_voice = "pNInz6obpgDQGcFmaJgB"        # Adam
        self.bangla_neural_voice = "bn-BD-PradeepNeural"         # High-clarity Bangladeshi native male voice
        self.english_neural_voice = Config.TTS_VOICE
        self._failed_eleven_voices = set()

    def _is_bengali_text(self, text: str) -> bool:
        """Detects if text contains Bengali characters"""
        return any(0x0980 <= ord(c) <= 0x09FF for c in text)

    def get_audio_bytes(self, text: str) -> bytes:
        """Synchronously generates MP3 bytes with language-appropriate neural voice"""
        if not text.strip():
            return b""

        is_bangla = self._is_bengali_text(text)

        # 1. Native Bengali Speech: Use Microsoft BD Neural Voice for authentic, pristine accent
        if is_bangla:
            try:
                import edge_tts
                async def _gen():
                    c = edge_tts.Communicate(text, self.bangla_neural_voice, rate="+3%", pitch="-1Hz")
                    buf = b""
                    async for chunk in c.stream():
                        if chunk["type"] == "audio":
                            buf += chunk["data"]
                    return buf

                # Run safely even if another loop is running
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        # Use a separate worker thread to avoid blocking running loop
                        import concurrent.futures
                        with concurrent.futures.ThreadPoolExecutor() as pool:
                            return pool.submit(lambda: asyncio.run(_gen())).result(timeout=6)
                    else:
                        return loop.run_until_complete(_gen())
                except Exception:
                    return asyncio.run(_gen())
            except Exception:
                pass

        # 2. English Speech: Use ElevenLabs or Edge-TTS
        else:
            if self.eleven_key and self.default_eleven_voice not in self._failed_eleven_voices:
                try:
                    url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.default_eleven_voice}"
                    headers = {
                        "Accept": "audio/mpeg",
                        "Content-Type": "application/json",
                        "xi-api-key": self.eleven_key
                    }
                    payload = {
                        "text": text,
                        "model_id": "eleven_multilingual_v2",
                        "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}
                    }
                    resp = requests.post(url, json=payload, headers=headers, timeout=2.5)
                    if resp.status_code == 200 and len(resp.content) > 500:
                        return resp.content
                    else:
                        self._failed_eleven_voices.add(self.default_eleven_voice)
                except Exception:
                    self._failed_eleven_voices.add(self.default_eleven_voice)

            # Fallback English Neural
            try:
                import edge_tts
                async def _gen_en():
                    c = edge_tts.Communicate(text, self.english_neural_voice)
                    buf = b""
                    async for chunk in c.stream():
                        if chunk["type"] == "audio":
                            buf += chunk["data"]
                    return buf
                return asyncio.run(_gen_en())
            except Exception:
                pass

        return b""

    def speak(self, text: str):
        """Asynchronously plays audio in background thread without blocking main application"""
        if not self.enabled or not text.strip():
            return

        def _worker():
            audio_data = self.get_audio_bytes(text)
            if audio_data:
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                        fp.write(audio_data)
                        audio_path = fp.name
                    self._play_audio_file(audio_path)
                except:
                    pass

        threading.Thread(target=_worker, daemon=True).start()

    def _play_audio_file(self, audio_path: str):
        """Plays audio in Windows quietly"""
        try:
            ps_script = f"""
            Add-Type -AssemblyName presentationCore
            $player = New-Object System.Windows.Media.MediaPlayer
            $player.Open([System.Uri]'{audio_path}')
            $player.Play()
            Start-Sleep -Seconds 4
            """
            subprocess.run(["powershell", "-Command", ps_script], capture_output=True)
            try:
                os.remove(audio_path)
            except:
                pass
        except:
            pass
