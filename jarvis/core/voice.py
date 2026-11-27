import os
import requests
import tempfile
import subprocess
import threading
import asyncio
from jarvis.config import Config

class VoiceEngine:
    """Manages Text-to-Speech (TTS) with authentic native Bengali pronunciation and smart routing"""

    def __init__(self):
        self.enabled = Config.VOICE_ENABLED
        self.eleven_key = Config.ELEVENLABS_API_KEY
        self.primary_voice = Config.ELEVENLABS_VOICE_ID           # DILxRymqpFvk807E7A8C
        self.secondary_voice = Config.ELEVENLABS_SECONDARY_VOICE_ID # rjzfuMqaVXKNgQQStSXa
        self.default_eleven_voice = "pNInz6obpgDQGcFmaJgB"        # Adam (English only)
        self.bangla_neural_voice = "bn-BD-PradeepNeural"         # High-clarity Bangladeshi native male voice
        self.english_neural_voice = Config.TTS_VOICE

    def _is_bengali_text(self, text: str) -> bool:
        """Detects if text contains Bengali characters"""
        return any(0x0980 <= ord(c) <= 0x09FF for c in text)

    def get_audio_bytes(self, text: str) -> bytes:
        """Returns MP3 bytes with natural pronunciation tailored to language"""
        if not text.strip():
            return b""

        is_bangla = self._is_bengali_text(text)

        # 1. If text is Bengali: Prefer Native Bengali Neural Engine for 100% accurate native pronunciation
        if is_bangla:
            # First try ElevenLabs ONLY if primary Bangla voice is verified
            if self.eleven_key and self.primary_voice:
                for vid in [self.primary_voice, self.secondary_voice]:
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
                            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}
                        }
                        resp = requests.post(url, json=payload, headers=headers, timeout=8)
                        if resp.status_code == 200 and len(resp.content) > 1000:
                            return resp.content
                    except Exception:
                        pass

            # Primary Natural Bengali Engine: Microsoft Native BD Neural Voice (Flawless, authentic accent)
            try:
                import edge_tts
                async def generate_bangla():
                    communicate = edge_tts.Communicate(text, self.bangla_neural_voice, rate="+2%", pitch="-1Hz")
                    data = b""
                    async for chunk in communicate.stream():
                        if chunk["type"] == "audio":
                            data += chunk["data"]
                    return data

                audio_data = asyncio.run(generate_bangla())
                if audio_data and len(audio_data) > 500:
                    return audio_data
            except Exception:
                pass

        # 2. If text is English: Use ElevenLabs Adam / English Neural Voice
        else:
            if self.eleven_key:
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
                    resp = requests.post(url, json=payload, headers=headers, timeout=8)
                    if resp.status_code == 200 and len(resp.content) > 1000:
                        return resp.content
                except Exception:
                    pass

            # Fallback English Neural
            try:
                import edge_tts
                async def generate_en():
                    communicate = edge_tts.Communicate(text, self.english_neural_voice)
                    data = b""
                    async for chunk in communicate.stream():
                        if chunk["type"] == "audio":
                            data += chunk["data"]
                    return data
                return asyncio.run(generate_en())
            except Exception:
                pass

        return b""

    def speak(self, text: str):
        """Speaks the response using audio bytes and background player"""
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

            # Windows Speech Fallback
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
