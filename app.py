#!/usr/bin/env python3
"""音视频转录助手 · 在线版 (FastAPI)
上传音视频 -> ffmpeg 抽 16k 音轨 -> 本地 whisper(medium, 中文) 转写 -> 返回纯文本 md
"""
import subprocess
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse

WHISPER = "/Users/rain/.local/bin/whisper"
FFMPEG = "/opt/homebrew/bin/ffmpeg"
BASE = Path(__file__).parent
BASE.mkdir(parents=True, exist_ok=True)
INDEX = BASE / "index.html"

app = FastAPI(title="音视频转录助手 · 在线版")


@app.get("/", response_class=HTMLResponse)
async def index():
    return INDEX.read_text(encoding="utf-8")


@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    uid = uuid.uuid4().hex
    fname = file.filename or "media"
    ext = fname.rsplit(".", 1)[-1].lower() if "." in fname else "mp4"
    src = BASE / f"{uid}.{ext}"
    wav = BASE / f"{uid}.wav"
    outdir = BASE / uid
    outdir.mkdir(parents=True, exist_ok=True)
    try:
        src.write_bytes(await file.read())

        # 1) ffmpeg 抽 16k 单声道音轨
        r1 = subprocess.run(
            [FFMPEG, "-y", "-i", str(src), "-ar", "16000", "-ac", "1",
             "-c:a", "pcm_s16le", str(wav)],
            capture_output=True, text=True,
        )
        if not wav.exists():
            raise HTTPException(500, "ffmpeg 抽音轨失败: " + r1.stderr[-600:])

        # 2) whisper 中文转写 (无时间戳 txt)
        r2 = subprocess.run(
            [WHISPER, str(wav), "--model", "medium", "--language", "Chinese",
             "--output_format", "txt", "--output_dir", str(outdir)],
            capture_output=True, text=True,
        )
        txt_path = outdir / f"{wav.stem}.txt"
        if not txt_path.exists():
            raise HTTPException(500, "whisper 转写失败: " + r2.stderr[-900:])

        text = txt_path.read_text(encoding="utf-8")
        return PlainTextResponse(text)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"处理出错: {e}")
    finally:
        for p in (src, wav):
            try:
                p.unlink()
            except Exception:
                pass
