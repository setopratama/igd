# 📥 Instagram Video Downloader — Python CLI Tool

## 🧭 Overview

This project is a **Python-based Instagram video downloader** that:
- Accepts Instagram post/reel/video URLs as input
- Reads a **pre-existing list of links from a file** (drop-file approach)
- Downloads videos to a local output folder
- Supports batch downloading from multiple links at once

---

## 📁 Project Structure

```
instagram-downloader/
├── main.py                  # Entry point — reads links file and starts download
├── downloader.py            # Core download logic using yt-dlp
├── links.txt                # Drop your Instagram video links here (one per line)
├── output/                  # Downloaded videos saved here (auto-created)
├── requirements.txt         # Python dependencies
├── .env                     # (Optional) Instagram credentials for private content
└── README.md                # This file
```

---

## ⚙️ Tech Stack & Dependencies

| Library      | Purpose                                      |
|--------------|----------------------------------------------|
| `yt-dlp`     | Core download engine (supports Instagram)    |
| `python-dotenv` | Load `.env` credentials (optional)        |
| `rich`       | Pretty terminal output / progress display    |
| `pathlib`    | File path management                         |

Install all dependencies:

```bash
pip install -r requirements.txt
```

`requirements.txt` contents:
```
yt-dlp>=2024.1.0
python-dotenv>=1.0.0
rich>=13.0.0
```

---

## 🚀 Quick Start / Cara Menjalankan

### 1. Instalasi Dependensi
Pastikan Anda sudah menginstal Python (3.8+). Jalankan perintah berikut untuk menginstal library yang dibutuhkan:
```bash
pip install -r requirements.txt
```

### 2. Isi Daftar Link
Buka file `links.txt` dan tempelkan URL Instagram (post/reel/video) yang ingin Anda unduh, satu per baris:
```text
https://www.instagram.com/reel/C3R5x8rLxyz/
https://www.instagram.com/p/C3R5x8rLxyz/
```

### 3. Jalankan Program
Gunakan perintah berikut untuk memulai proses pengunduhan:
```bash
python main.py
```

Optional flags:
```bash
python main.py --links links.txt       # Gunakan file links kustom
python main.py --output ./downloads    # Tentukan folder output kustom
python main.py --quality 1080          # Tentukan kualitas (best | worst | 720 | 1080)
python main.py --verbose               # Tampilkan log detail dari yt-dlp
```

### 4. Lokasi Penyimpanan Video
Hasil unduhan secara default akan tersimpan di dalam folder `output/` dengan format:
```text
output/
├── instagram_ABC123.mp4
├── instagram_XYZ456.mp4
└── instagram_DEF789.mp4
```

---

## 🔐 Authentication (For Private Accounts)

To download from **private accounts** you follow, provide your Instagram credentials in a `.env` file:

```env
INSTAGRAM_USERNAME=your_username_here
INSTAGRAM_PASSWORD=your_password_here
```

> ⚠️ **Security Note:** Never commit `.env` to version control. Add it to `.gitignore`.

The downloader will automatically use these credentials via yt-dlp's cookie-based auth.

---

## 📄 File Descriptions for AI Agent

### `main.py`
- **Role:** Entry point
- **Responsibilities:**
  - Parse CLI arguments (`--links`, `--output`, `--quality`, `--verbose`)
  - Read `links.txt` and clean/validate each URL
  - Pass list of valid URLs to `downloader.py`
  - Display summary (success count, failed count, output path)

### `downloader.py`
- **Role:** Download engine wrapper
- **Responsibilities:**
  - Accept a list of Instagram URLs + output path + quality setting
  - Configure `yt-dlp` options (format, outtmpl, quiet mode, etc.)
  - Handle per-URL errors gracefully (skip failed, continue others)
  - Return download results (success/fail per URL)
  - Optionally inject credentials from `.env` via `cookiefile` or `username/password`

### `links.txt`
- **Role:** Input file for batch URLs
- **Format:** Plain text, one URL per line
- **Rules:**
  - Lines starting with `#` are treated as comments
  - Blank lines are skipped
  - Supports: `/p/`, `/reel/`, `/tv/` URL formats

---

## 🧠 Implementation Guide for AI Agent


### ⚠️ CRITICAL — ffmpeg Not Installed Fix

**Root Cause:**  
`bestvideo+bestaudio` format requires `ffmpeg` to merge streams. If ffmpeg is not installed, yt-dlp throws:
```
ERROR: You have requested merging of multiple formats but ffmpeg is not installed. Aborting due to --abort-on-error
```

**Fix — Use a single pre-merged format that does NOT require ffmpeg:**

```python
ydl_opts = {
    # ✅ CORRECT: Use mp4 format that is already merged (no ffmpeg needed)
    'format': 'mp4',                        
    # outtmpl: output filename pattern
    'outtmpl': './output/%(id)s.%(ext)s',
    'quiet': True,
    'no_warnings': True,
    'extract_flat': False,
}
```

**Alternative format strings (in priority order, no ffmpeg needed):**
```python
# Option 1 — best single-file mp4 (RECOMMENDED)
'format': 'mp4'

# Option 2 — best quality that comes pre-merged
'format': 'best[ext=mp4]/best'

# Option 3 — only if ffmpeg IS installed
'format': 'bestvideo+bestaudio/best'
```

**If user wants to install ffmpeg (optional, for higher quality):**
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows — download from https://ffmpeg.org/download.html
# then add to PATH
```

### Key `yt-dlp` Options to Use

```python
ydl_opts = {
    'format': 'bestvideo+bestaudio/best',  # Quality selection
    'outtmpl': './output/%(id)s.%(ext)s',  # Output filename template
    'quiet': True,                          # Suppress raw yt-dlp logs
    'no_warnings': True,
    'extract_flat': False,
    # For authenticated downloads:
    # 'username': INSTAGRAM_USERNAME,
    # 'password': INSTAGRAM_PASSWORD,
}
```

### URL Validation Logic
Before passing URLs to yt-dlp, validate with regex:
```python
import re
INSTAGRAM_URL_PATTERN = re.compile(
    r'https?://(www\.)?instagram\.com/(p|reel|tv)/[\w-]+/?'
)
```

### Error Handling Strategy
- Wrap each download in `try/except yt_dlp.utils.DownloadError`
- Log failed URLs to `failed_downloads.log`
- Always continue to next URL on failure (don't abort batch)

### Rich Progress Display
Use `rich` library to show:
- Progress bar per download
- ✅ / ❌ status per URL
- Final summary table

---

## 🧪 Example Output (Terminal)

```
📥 Instagram Video Downloader
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📂 Links file : links.txt
📁 Output dir : ./output
🎯 Quality    : best

[1/3] Downloading: https://www.instagram.com/reel/ABC123/
      ✅ Saved: output/instagram_ABC123.mp4

[2/3] Downloading: https://www.instagram.com/p/XYZ456/
      ✅ Saved: output/instagram_XYZ456.mp4

[3/3] Downloading: https://www.instagram.com/tv/DEF789/
      ❌ Failed: Private or deleted post

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Success : 2
❌ Failed  : 1
📁 Output  : ./output/
```

---

## ⚠️ Known Limitations & Notes

| Issue | Notes |
|-------|-------|
| Private posts | Requires valid Instagram credentials in `.env` |
| Stories | Stories expire after 24h; yt-dlp may not support all story types |
| Rate limiting | Instagram may throttle rapid downloads; add delay if needed |
| Login required | Instagram increasingly requires login even for public content |
| Cookies alternative | Can use browser cookies via `--cookies-from-browser chrome` |

---

## 🔄 Recommended Implementation Order

1. Create `requirements.txt`
2. Implement `downloader.py` — core yt-dlp wrapper first
3. Implement `main.py` — CLI arg parsing + file reading + orchestration
4. Create sample `links.txt` with 2-3 test URLs
5. Test with public reels first, then add auth support
6. Polish terminal output with `rich`

---

## 📌 Important Constraints for AI Agent

- **Do NOT hardcode credentials** — always read from `.env`
- **Output folder must be auto-created** if it doesn't exist (`mkdir -p`)
- **links.txt must be the default input** — no need to type it every run
- **Must handle empty `links.txt`** gracefully (print warning, exit clean)
- **Must handle duplicate URLs** in links.txt — skip or warn
- Python version: **3.8+** compatible
