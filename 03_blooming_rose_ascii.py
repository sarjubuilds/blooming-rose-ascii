"""
Reel 3: Living ASCII Rose Time-Lapse
1. Tiny ASCII pieces rain down from the air (upward -> downward) into a closed bud.
2. The real crimson rose blooms open petal-by-petal.
3. The rose folds closed, then dissolves back upward into the air (downward -> upward).

Usage:
  python 03_blooming_rose_ascii.py --tab   # Opens in browser tab
  python 03_blooming_rose_ascii.py         # Clean borderless app window
"""

import argparse
import functools
import http.server
import os
import shutil
import socketserver
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def find_chromium_browser() -> str | None:
    candidates = [
        Path(os.environ.get("ProgramFiles", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LocalAppData", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("ProgramFiles", "")) / "Microsoft/Edge/Application/msedge.exe",
    ]
    for path in candidates:
        if path.is_file():
            return str(path)
    return shutil.which("chrome") or shutil.which("msedge")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tab", action="store_true", help="Open in normal browser tab.")
    parser.add_argument("--smoke-test", action="store_true", help="Verify server startup and files, then exit.")
    args = parser.parse_args()

    html_file = BASE_DIR / "blooming_rose_ascii.html"
    if not html_file.is_file():
        print(f"Missing simulation file: {html_file}", file=sys.stderr)
        sys.exit(1)

    handler = functools.partial(QuietHandler, directory=str(BASE_DIR))
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        url = f"http://127.0.0.1:{port}/blooming_rose_ascii.html"

        if args.smoke_test:
            print(f"BLOOMING_ROSE_READY:{url}")
            return

        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()

        browser_exe = find_chromium_browser()
        print(f"Launching Living ASCII Rose at {url}")
        print("Controls: [Space] Pause/Play | [R] Replay | [Left/Right] Scrub | [F] Fullscreen | [Ctrl+C] Stop")

        if browser_exe and not args.tab:
            proc = subprocess.Popen([browser_exe, f"--app={url}", "--window-size=1280,800"])
            try:
                proc.wait()
            except KeyboardInterrupt:
                proc.terminate()
        else:
            webbrowser.open(url)
            try:
                thread.join()
            except KeyboardInterrupt:
                pass
        httpd.shutdown()


if __name__ == "__main__":
    main()
