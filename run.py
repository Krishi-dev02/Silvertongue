"""Start SilverTongue and open it in your browser. Works on macOS, Windows and Linux."""
import os
import threading
import time
import webbrowser

import uvicorn

PORT = int(os.getenv("PORT", "8000"))


def open_browser():
    time.sleep(1.5)
    webbrowser.open(f"http://localhost:{PORT}")


if __name__ == "__main__":
    threading.Thread(target=open_browser, daemon=True).start()
    # 127.0.0.1 on purpose: this app is intentionally vulnerable, keep it local.
    uvicorn.run("app.main:app", host="127.0.0.1", port=PORT)
