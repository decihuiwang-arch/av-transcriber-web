# 音视频转录助手 · 在线版

把音视频文件转成**无时间戳的纯文本 Markdown 转录稿**。后端用本地 `whisper`（medium 中文模型，无需联网下载大模型），前端是一个可直接分享链接使用的网页。

> 适合：本地 mp4/mp3/wav 等文件、直链媒体、YouTube/B站/抖音（yt-dlp 下载后转）。
> 不适合：藏在微信视频号里、需扫码或登录态才能获取的流（这种请先从源端把文件存出来再上传）。

## 功能
- 网页上传音视频 → 自动用 ffmpeg 抽 16k 单声道音轨
- 本地 whisper(medium) 中文转写
- 返回无时间戳纯文本，可一键下载 `.md`

## 环境依赖
- Python 3.10+
- `ffmpeg`（抽音轨）
- 本地 `whisper`（OpenAI whisper CLI，已下载 `medium` 模型）

```bash
pip install openai-whisper
# 或
pip install -r requirements.txt
```

## 本地运行
```bash
python -m venv venv && source venv/bin/activate
pip install fastapi uvicorn python-multipart
uvicorn app:app --host 0.0.0.0 --port 8000
# 浏览器打开 http://localhost:8000
```

## 分享给别人（公网访问）
用 Cloudflare quick tunnel 把本地 8000 端口暴露成公网 https 链接：

```bash
cloudflared tunnel --url http://localhost:8000
```

> 注意：quick tunnel 是免账号临时隧道，无 SLA，进程或本机重启后链接会失效、Cloudflare 也可能回收。需要长期稳定请自建 named tunnel + 域名。

## 目录
- `app.py` — FastAPI 后端（上传 / 转写 / 返回 md）
- `index.html` — 前端上传页
