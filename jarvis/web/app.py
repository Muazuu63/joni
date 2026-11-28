import os
import urllib.parse
from pathlib import Path
from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from jarvis.config import Config
from jarvis.core.brain import JarvisBrain
from jarvis.core.voice import VoiceEngine

app = FastAPI(title="JONI Autonomous AI HUD")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

brain = JarvisBrain()
voice = VoiceEngine()

STATIC_DIR = Path(__file__).resolve().parent / "static"

class CommandRequest(BaseModel):
    command: str

@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return "<h1>JONI Web Dashboard</h1><p>Static files missing.</p>"

@app.get("/api/status")
async def get_status():
    stats = brain.pc.get_system_status()
    return {
        "agent_name": Config.AGENT_NAME,
        "status": "ONLINE",
        "cpu": stats["cpu_usage"],
        "ram": stats["ram_usage"],
        "battery": stats["battery"],
        "time": stats["time"],
        "model": "gemini-flash-lite-latest"
    }

@app.post("/api/command")
async def execute_command(req: CommandRequest):
    prompt = req.command.strip()
    if not prompt:
        return {"response": "Please provide a command."}

    # Execute through JONI Brain - Ultra fast (~0.2s - 0.5s)
    reply = brain.think_and_act(prompt)
    summary = reply.split("\n")[0][:100].strip()

    # Trigger PC background speak asynchronously
    voice.speak(summary)

    # Return immediately so user sees message without delay!
    return {
        "command": prompt,
        "response": reply,
        "summary": summary
    }

@app.get("/api/audio")
async def stream_audio(text: str = ""):
    clean_text = urllib.parse.unquote(text).strip()
    if not clean_text:
        return Response(status_code=400)
    audio_bytes = voice.get_audio_bytes(clean_text[:120])
    if audio_bytes:
        return Response(content=audio_bytes, media_type="audio/mpeg")
    return Response(status_code=404)

@app.post("/api/action/{action_name}")
async def quick_action(action_name: str):
    action = action_name.lower()
    if action == "screenshot":
        res = brain.pc.take_screenshot()
    elif action == "youtube":
        res = brain.pc.open_application("youtube")
    elif action == "quotex":
        res = brain.pc.open_application("quotex")
    elif action == "chrome":
        res = brain.pc.open_application("chrome")
    elif action == "status":
        stats = brain.pc.get_system_status()
        res = f"CPU: {stats['cpu_usage']} | RAM: {stats['ram_usage']} | Battery: {stats['battery']}"
    else:
        res = brain.pc.open_application(action)

    summary = res.split("\n")[0][:80]
    voice.speak(summary)

    return {
        "action": action,
        "result": res,
        "summary": summary
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("jarvis.web.app:app", host="0.0.0.0", port=8000, reload=False)
