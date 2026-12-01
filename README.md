# NeonFresh Studio

**Zero metadata. Brand new full-length video. Built by [Toshit Kumar](https://www.youtube.com/@TechwithToshit).**

[![Live Website](https://img.shields.io/badge/Live%20Website-toshitkumar.github.io%2Fneonfresh-3df3cb?style=for-the-badge&logo=githubpages&logoColor=black)](https://toshitkumar.github.io/neonfresh/)
[![YouTube](https://img.shields.io/badge/YouTube-Toshit%20Kumar-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@TechwithToshit)
[![GitHub](https://img.shields.io/badge/GitHub-toshitkumar%2Fneonfresh-181717?style=for-the-badge&logo=github)](https://github.com/toshitkumar/neonfresh)

🌐 **Live Project Page:** <https://toshitkumar.github.io/neonfresh/>

NeonFresh Studio is a 100% local full-video metadata cleaner, multi-layer visual & audio transform shield, and automated Movie Intro/Credits & Song remover built with Python, FastAPI, FFmpeg, NumPy, and `yt-dlp`.

---

## Features
- **Local Video Upload or Direct Link Import:** Bring any `MP4`, `MKV`, `MOV`, `WEBM` or paste a YouTube / Twitch / Kick link (up to 4K `2160p`).
- **Deep Metadata & SHA-256 Inspector:** Exposes every embedded container tag, stream tag, chapter marker, and original SHA-256 hash before rebuilding, then verifies `0` tracking tags and a brand-new SHA-256 fingerprint after export.
- **3 Rebuild Modes:**
  1. **⚡ Ultra-Fast Metadata Wipe (Stream Copy):** Strips 100% metadata (`-map_metadata -1`, `-map_chapters -1`, `+bitexact`) in 1–3 seconds with zero quality loss.
  2. **🔥 Deep Fresh Re-Encode (NVIDIA NVENC GPU / CPU x264):** Re-encodes video frames & audio packets from scratch.
  3. **🛡️ Stealth Fresh Rebuild + 5 Shield Levels (up to Level 5 Full Movie Fortress):**
     - **76% Cinema PiP + Neon Border + Mirrored Blurred Backdrop**
     - **Periodic L/R Mirror Switch** (flips every 18s to break continuous visual sequence lock)
     - **Dynamic Breathing Pan Drift & 0.5° Sinusoidal Micro-Rotation**
     - **Color LUT Shift + Edge Luminance Vignette + Anti-Hash Pixel Micro-Dither**
     - **Audio Shield:** Pitch & Formant shift (`+0.35` to `+1.65` semitones), 6-Band FFT Notch Comb Filter, Voice Isolation, Broadcast EQ + ExtraStereo, Micro-Phase Modulation, Ambient Brown-Noise Spectral Mask, or Custom Audio Track Replacement.
- **🎵 Auto Movie Intro, End Credits & Song Remover (`detector.py`):**
  - Scans chapters & 8 kHz PCM audio sustain ratios to detect studio intros, ending credits, and musical numbers.
  - Supports **Auto-Cut Song Scenes**, **Auto-Suppress Music (`-18dB`)**, or **Auto-Mute Audio During Songs**, plus **Temporal Content-ID Rhythm Slicer** (`0.28s` micro-cuts every `18s`).

---

## Quick Start (Windows)

### Option 1: One-Click Installer
Download [`NeonFresh-Setup.bat`](https://raw.githubusercontent.com/toshitkumar/neonfresh/main/NeonFresh-Setup.bat) and double-click it.

### Option 2: Clone & Run
```powershell
git clone https://github.com/toshitkumar/neonfresh.git
cd neonfresh
.\run.ps1
```
Opens automatically at **http://127.0.0.1:8780**.
