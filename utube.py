# utube_fixed.py
import yt_dlp
import os
import sys
import traceback
import shutil

class SimpleLogger:
    def debug(self, msg):
        # Comment this out if you don't want very noisy logs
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
    status = d.get("status")
    if status == "downloading":
        percent = (d.get("_percent_str") or "").strip()
        eta = (d.get("_eta_str") or "").strip()
        filename = os.path.basename(d.get("filename") or "")
        print(f"[DOWNLOADING] {filename} {percent} ETA:{eta}")
    elif status == "finished":
        print(f"[FINISHED] {os.path.basename(d.get('filename') or '')}")

def main():
    url = input("Enter the YouTube URL: ").strip()
    download_path = input("Enter folder to save (leave blank = current folder): ").strip()
    if not download_path:
        download_path = os.getcwd()
    download_path = sanitize_path(download_path)

    is_playlist = "list=" in url.lower()

    # Pick a better filename template for single videos vs playlists
    outtmpl = (
        os.path.join(download_path, "%(playlist_index)03d - %(title)s.%(ext)s")
        if is_playlist
        else os.path.join(download_path, "%(title)s.%(ext)s")
    )

    deno_path = shutil.which("deno")

    ydl_opts = {
        "restrictfilenames": True,
        "outtmpl": outtmpl,
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "noplaylist": not is_playlist,   # single video: True, playlist: False
        "ignoreerrors": False,
        "continuedl": True,
        "quiet": False,
        "no_warnings": False,
        "logger": SimpleLogger(),
        "progress_hooks": [progress_hook],

        # Deno JS runtime (dict format)
        "js_runtimes": {
            "deno": {"path": deno_path} if deno_path else {}
        },

        # Optional stability
        "retries": 10,
        "fragment_retries": 10,
        "sleep_interval": 2,
        "max_sleep_interval": 6,
    }

    # OPTIONAL (only if you hit: "Sign in to confirm you’re not a bot")
    # Pick the browser where you're logged into YouTube:
    # ydl_opts["cookiesfrombrowser"] = ("chrome",)  # or ("edge",) or ("firefox",)

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print("Starting download...")
            ret = ydl.download([url])

        if ret == 0:
            print(f"Download completed. Saved to: {download_path}")
        else:
            print("Download failed (yt-dlp returned an error). Check the log above.")
            sys.exit(ret)

    except Exception:
        print("Download failed. Full traceback below:")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
