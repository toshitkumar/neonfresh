# NeonFresh Studio

**Zero metadata. Brand new full-length video. Built by [Toshit Kumar](https://www.youtube.com/@TechwithToshit).**

NeonFresh Studio is a local full-video metadata cleaner and stream rebuilder inspired by NeonClipping's dark neon aesthetic. Unlike clippers that cut short vertical segments, NeonFresh preserves your **full-length video** while wiping 100% of hidden container/stream metadata, chapters, encoder signatures, and rebuilding a fresh MP4 with a brand-new SHA-256 fingerprint.

## Features
- **Local Video Upload or Direct Link Import:** Bring any MP4, MKV, MOV, WEBM or paste a YouTube/Twitch/Kick link (up to 4K).
- **Deep Metadata & Hash Inspector:** Uses `ffprobe` and `SHA-256` hashing to expose every hidden container tag, stream tag, chapter marker, and file signature before cleaning.
- **3 Rebuild Modes:**
  1. **⚡ Ultra-Fast Metadata Wipe (Stream Copy):** Strips 100% of metadata (`-map_metadata -1`, `-map_chapters -1`, `+bitexact`) in 1–3 seconds with zero quality loss.
  2. **🔥 Deep Fresh Re-Encode (GPU NVENC / CPU x264):** Re-encodes video frames and audio packets from scratch so every packet and container header is brand new.
  3. **🛡️ Stealth Fresh Rebuild (Pixel + Audio Refresh):** Applies an imperceptible 2% smart crop, +1.5% color/contrast micro-shift, and audio frequency refresh to create a completely new visual and audio digital fingerprint.
- **Before vs After Proof:** Side-by-side verification showing original vs cleaned metadata tag counts and SHA-256 hashes.

## Run on Windows
Double-click **`NeonFresh`** on your Desktop or run:
```powershell
.\Start-NeonFresh.bat
```
Opens at **http://127.0.0.1:8780**.
