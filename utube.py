# utube_fixed.py
import yt_dlp
import os
import sys
import traceback

class SimpleLogger:
    def debug(self, msg):
        # yt-dlp sometimes sends bytes; ensure string
        try:
            print("[DEBUG]", msg)
        except Exception:
            print("[DEBUG] (unprintable debug message)")

    def info(self, msg):
        print("[INFO]", msg)

    def warning(self, msg):
        print("[WARN]", msg)

    def error(self, msg):
        print("[ERROR]", msg)

def sanitize_path(path):
    os.makedirs(path, exist_ok=True)
    return os.path.abspath(path)

def progress_hook(d):
    status = d.get('status')
    if status == 'downloading':
        percent = d.get('_percent_str', '').strip()
        eta = d.get('_eta_str', '').strip()
        filename = d.get('filename') or d.get('info_dict', {}).get('title', '')
        print(f"[DOWNLOADING] {filename} {percent} ETA:{eta}")
    elif status == 'finished':
        print(f"[FINISHED] {d.get('filename')}")

def main():
    url = input("Enter the YouTube URL: ").strip()
    download_path = input("Enter folder to save (leave blank = current folder): ").strip()
    if not download_path:
        download_path = os.getcwd()
    download_path = sanitize_path(download_path)

    ydl_opts = {
    'restrictfilenames': True,
    'outtmpl': os.path.join(download_path, '%(playlist_index)s - %(title)s.%(ext)s'),
    'format': 'bestvideo+bestaudio/best',
    'merge_output_format': 'mp4',
    'noplaylist': False,
    'ignoreerrors': True,
    'continuedl': True,
    'quiet': False,
    'no_warnings': False,
    'logger': SimpleLogger(),
    'progress_hooks': [progress_hook],

    'js_runtimes': {
    'deno': {}
},

}


    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print("Starting download...")
            ydl.download([url])
            print(f"✅ Download completed! Saved to: {download_path}")
    except Exception:
        print("❌ Download failed. Full traceback below:")
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
