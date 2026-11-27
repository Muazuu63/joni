import os
import requests
import tempfile
import subprocess
import threading
from jarvis.config import Config

class VoiceEngine:
    """Manages Text-to-Speech (TTS) using ElevenLabs with smart fallback and STT"""

    def __init__(self):
        self.enabled = Config.VOICE_ENABLED
        self.eleven_key = Config.ELEVENLABS_API_KEY
        self.eleven_voice = Config.ELEVENLABS_VOICE_ID
        self.default_eleven_voice = "pNInz6obpgDQGcFmaJgB" # Adam (Jarvis-style deep voice)
        self.edge_voice = Config.TTS_VOICE

    def speak(self, text: str):
        """Speaks the response using ElevenLabs, Edge-TTS, or Windows SAPI"""
        if not self.enabled or not text.strip():
            return

        def _run_speak():
            # 1. Try ElevenLabs TTS
            if self.eleven_key:
                # Try requested voice first, then fallback to premade voice if free account restriction hits
                for vid in [self.eleven_voice, self.default_eleven_voice]:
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
                        resp = requests.post(url, json=payload, headers=headers, timeout=12)
                        if resp.status_code == 200:
                            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                                fp.write(resp.content)
                                audio_path = fp.name

                            self._play_audio_file(audio_path)
                            return
                    except Exception:
                        pass

            # 2. Fallback to Edge-TTS
            try:
                import edge_tts
                import asyncio

                async def generate():
                    communicate = edge_tts.Communicate(text, self.edge_voice)
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                        temp_path = fp.name
                    await communicate.save(temp_path)
                    return temp_path

                temp_audio = asyncio.run(generate())
                self._play_audio_file(temp_audio)
                return
            except Exception:
                pass

            # 3. Final Fallback: Windows SpeechSynthesizer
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
            Start-Sleep -Seconds 4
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
