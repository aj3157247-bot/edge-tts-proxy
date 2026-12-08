import os
import edge_tts
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

app = FastAPI()
KEY = os.environ.get("PROXY_KEY", "")


class Req(BaseModel):
    text: str
    voice: str = "fa-IR-DilaraNeural"
    pitch: int = 0
    rate: int = 0


@app.get("/")
def health():
    return {"ok": True}


@app.post("/tts")
async def tts(r: Req, authorization: str = Header(default="")):
    if KEY and authorization != f"Bearer {KEY}":
        raise HTTPException(status_code=401, detail="unauthorized")
    text = r.text.strip()
    if not text or len(text) > 4000:
        raise HTTPException(status_code=400, detail="bad text")
    comm = edge_tts.Communicate(
        text,
        r.voice,
        rate=f"{r.rate:+d}%",
        pitch=f"{r.pitch:+d}Hz",
    )
    audio = b""
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
    if not audio:
        raise HTTPException(status_code=502, detail="no audio")
    return Response(content=audio, media_type="audio/mpeg")
