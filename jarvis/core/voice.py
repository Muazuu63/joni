import os
import requests
import tempfile
import subprocess
import threading
import asyncio
from jarvis.config import Config

class VoiceEngine:
    """Manages Text-to-Speech (TTS) using ElevenLabs Bangla Voices with smart fallback"""

    def __init__(self):
        self.enabled = Config.VOICE_ENABLED
        self.eleven_key = Config.ELEVENLABS_API_KEY
        self.primary_voice = Config.ELEVENLABS_VOICE_ID           # DILxRymqpFvk807E7A8C (Mehedi - Bangla)
        self.secondary_voice = Config.ELEVENLABS_SECONDARY_VOICE_ID # rjzfuMqaVXKNgQQStSXa (Sumon - Bangla)
        self.default_eleven_voice = "pNInz6obpgDQGcFmaJgB"        # Adam
        self.edge_voice = Config.TTS_VOICE

    def get_audio_bytes(self, text: str) -> bytes:
        """Returns MP3 bytes from ElevenLabs or Edge-TTS for browser playback"""
        if not text.strip():
            return b""

        # 1. ElevenLabs: Try configured Bangla voices
        if self.eleven_key:
            voice_priority = [self.primary_voice, self.secondary_voice, "AyRPttdqoCVGu6Ae3lPx", self.default_eleven_voice]
            for vid in voice_priority:
                if not vid:
                    continue
                try:
                    url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}"
                    headers = {
                        "Accept": "audio/mpeg",
                        "Content-Type": "application/json",
                        "xi-api-key": self.eleven_key
                    }
                    payload = {
                        "text": text,
                        "model_id": "eleven_multilingual_v2",
                        "voice_settings": {
                            "stability": 0.5,
                            "similarity_boost": 0.75
                        }
                    }
                    resp = requests.post(url, json=payload, headers=headers, timeout=10)
                    if resp.status_code == 200 and len(resp.content) > 100:
                        return resp.content
                except Exception:
                    pass

        # 2. Edge-TTS Fallback (Ultra High-Quality Bengali Neural Voice)
        try:
            import edge_tts
            async def generate():
                # Uses bn-BD-PradeepNeural for Bengali or configured voice
                selected_voice = "bn-BD-PradeepNeural" if any(ord(c) > 0x0980 and ord(c) < 0x09FF for c in text) else self.edge_voice
                communicate = edge_tts.Communicate(text, selected_voice)
                data = b""
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        data += chunk["data"]
                return data

            return asyncio.run(generate())
        except Exception:
            return b""

    def speak(self, text: str):
        """Speaks the response using ElevenLabs, Edge-TTS, or Windows SAPI"""
        if not self.enabled or not text.strip():
            return

        def _run_speak():
            audio_data = self.get_audio_bytes(text)
            if audio_data:
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                        fp.write(audio_data)
                        audio_path = fp.name
                    self._play_audio_file(audio_path)
                    return
                except:
                    pass

            # Final Fallback: Windows SpeechSynthesizer
            try:
                clean_text = text.replace("'", "").replace('"', "")
                subprocess.run(
                    ["powershell", "-Command", f"Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{clean_text}')"],
                    capture_output=True
                )
            except:
                pass

        threading.Thread(target=_run_speak, daemon=True).start()

    def _play_audio_file(self, audio_path: str):
        """Plays an audio file via Windows Media Player quietly in the background"""
        try:
            ps_script = f"""
            Add-Type -AssemblyName presentationCore
            $player = New-Object System.Windows.Media.MediaPlayer
            $player.Open([System.Uri]'{audio_path}')
            $player.Play()
            Start-Sleep -Seconds 5
            """
            subprocess.run(["powershell", "-Command", ps_script], capture_output=True)
            try:
                os.remove(audio_path)
            except:
                pass
        except:
            pass

    def listen(self) -> str:
        """Listens via microphone and returns transcribed text"""
        try:
            import speech_recognition as sr
            r = sr.Recognizer()
            with sr.Microphone() as source:
                print("\n🎤 [Listening...] Speak now:")
                r.adjust_for_ambient_noise(source, duration=0.5)
                audio = r.listen(source, timeout=5, phrase_time_limit=8)
                text = r.recognize_google(audio)
                print(f"🗣️ You said: {text}")
                return text
        except Exception:
            return ""
