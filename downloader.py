import os
import yt_dlp
from typing import List, Dict
from pathlib import Path
from dotenv import load_dotenv

# Load credentials if present
load_dotenv()

class InstagramDownloader:
    def __init__(self, output_dir: str = "./output", quality: str = "best", verbose: bool = False):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.quality = quality
        self.verbose = verbose
        
        # Determine format string based on quality
        # Using pre-merged formats (mp4) because ffmpeg is not installed
        format_map = {
            "best": "mp4/best",
            "worst": "worst[ext=mp4]/worst",
            "720": "best[height<=720][ext=mp4]/best[height<=720]",
            "1080": "best[height<=1080][ext=mp4]/best[height<=1080]"
        }
        self.format_str = format_map.get(quality, "mp4/best")

    def get_ydl_opts(self) -> Dict:
        opts = {
            'format': self.format_str,
            'outtmpl': str(self.output_dir / 'instagram_%(id)s.%(ext)s'),
            'quiet': not self.verbose,
            'no_warnings': not self.verbose,
            'extract_flat': False,
        }
        
        # Add credentials if available in .env
        username = os.getenv("INSTAGRAM_USERNAME")
        password = os.getenv("INSTAGRAM_PASSWORD")
        if username and password:
            opts['username'] = username
            opts['password'] = password
            
        return opts

    def download(self, urls: List[str]) -> List[Dict]:
        results = []
        
        with yt_dlp.YoutubeDL(self.get_ydl_opts()) as ydl:
            for url in urls:
                try:
                    result = ydl.extract_info(url, download=True)
                    filename = ydl.prepare_filename(result)
                    results.append({
                        "url": url,
                        "status": "success",
                        "path": filename
                    })
                except yt_dlp.utils.DownloadError as e:
                    results.append({
                        "url": url,
                        "status": "failed",
                        "error": str(e)
                    })
                except Exception as e:
                    results.append({
                        "url": url,
                        "status": "failed",
                        "error": f"An unexpected error occurred: {str(e)}"
                    })
                    
        return results
