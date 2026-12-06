"""Pendamping Konversi Media.

Program kecil yang berjalan di komputer Anda sendiri. Ia membuka aplikasi
Konversi Media di browser dan menangani unduhan video/audio dari tautan
(YouTube, Instagram, Facebook, TikTok, X, Vimeo, dan ratusan situs lain)
memakai yt-dlp. Tidak ada yang dikirim ke server lain selain situs sumber.

Jalankan lewat "Jalankan-Windows.bat" (Windows) atau
"Jalankan-Mac-Linux.command" (Mac/Linux).
"""
import json
import os
import subprocess
import sys
import threading
import time
import traceback
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

VERSION = "1.0"
HOST, PORT = "127.0.0.1", 8777
HERE = Path(__file__).resolve().parent
PAGE = HERE / "index.html"
STATIC = {"manifest.webmanifest": "application/manifest+json", "sw.js": "text/javascript",
          "icon-192.png": "image/png", "icon-512.png": "image/png", "icon.svg": "image/svg+xml"}
OUT_DIR = Path.home() / "Downloads" / "Konversi Media"

try:
    import yt_dlp
except ImportError:
    print("yt-dlp belum terpasang. Jalankan lewat Jalankan-Windows.bat atau Jalankan-Mac-Linux.command.")
    sys.exit(1)

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG = None  # yt-dlp akan mencari ffmpeg di PATH

try:
    import deno
    DENO = deno.find_deno_bin()
except Exception:
    DENO = None

JOBS = {}
LOCK = threading.Lock()


class Cancelled(Exception):
    pass


def base_opts():
    o = {
        "quiet": True,
        "noprogress": True,
        "no_warnings": True,
        "noplaylist": True,
        "windowsfilenames": True,
        "socket_timeout": 30,
        "retries": 5,
        "fragment_retries": 5,
    }
    if FFMPEG:
        o["ffmpeg_location"] = FFMPEG
    if DENO:
        o["js_runtimes"] = {"deno": {"path": DENO}}
    return o


def friendly_error(e):
    m = str(e)
    low = m.lower()
    if "unsupported url" in low:
        return "Situs atau tautan ini belum didukung."
    if "private" in low or "login" in low or "sign in" in low or "cookies" in low:
        return "Konten ini perlu masuk akun (privat, terbatas umur, atau hanya untuk pengikut). Hanya konten publik yang bisa diunduh."
    if "not available" in low or "removed" in low or "404" in low:
        return "Konten tidak tersedia (mungkin sudah dihapus atau dibatasi di wilayah Anda)."
    if "urlopen error" in low or "timed out" in low or "getaddrinfo" in low or "connection" in low:
        return "Gagal terhubung. Periksa koneksi internet lalu coba lagi."
    if "ffmpeg" in low:
        return "Komponen ffmpeg tidak ditemukan. Tutup jendela pendamping lalu jalankan ulang file Jalankan."
    return m.replace("ERROR: ", "")[:400]


def get_info(url):
    with yt_dlp.YoutubeDL({**base_opts(), "skip_download": True}) as ydl:
        info = ydl.extract_info(url, download=False)
    if info.get("_type") == "playlist" and info.get("entries"):
        first = next((e for e in info["entries"] if e), None)
        if first:
            info = first
    heights = sorted({f.get("height") for f in info.get("formats") or [] if f.get("height")}, reverse=True)
    return {
        "title": info.get("title") or "Tanpa judul",
        "uploader": info.get("uploader") or info.get("channel") or "",
        "duration": info.get("duration"),
        "site": info.get("extractor_key") or "",
        "thumbnail": info.get("thumbnail") or "",
        "heights": heights[:8],
    }


def run_job(job):
    def hook(d):
        if job["cancel"]:
            raise Cancelled()
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            job.update(stage="download", loaded=done, total=total,
                       speed=d.get("speed") or 0, eta=d.get("eta"))
        elif d["status"] == "finished":
            job["stage"] = "process"

    def pp_hook(d):
        if d.get("status") == "started":
            job["stage"] = "process"

    opts = base_opts()
    opts.update(
        paths={"home": str(OUT_DIR), "temp": str(OUT_DIR / ".sementara")},
        outtmpl="%(title).120B [%(id)s].%(ext)s",
        progress_hooks=[hook],
        postprocessor_hooks=[pp_hook],
    )
    if job["kind"] == "audio":
        opts["format"] = "ba/b"
        codec = job.get("audio_format") or "mp3"
        pp = {"key": "FFmpegExtractAudio", "preferredcodec": codec}
        if codec == "mp3":
            pp["preferredquality"] = "192"
        opts["postprocessors"] = [pp]
    else:
        h = job.get("height")
        sort = ["vcodec:h264", "acodec:aac", "ext:mp4:m4a"]
        if h:
            sort.insert(0, f"res:{int(h)}")
        opts["format"] = "bv*+ba/b"
        opts["format_sort"] = sort
        opts["merge_output_format"] = "mp4"

    try:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(job["url"], download=True)
            if info.get("_type") == "playlist" and info.get("entries"):
                info = next(e for e in info["entries"] if e)
            path = None
            for r in info.get("requested_downloads") or []:
                path = r.get("filepath") or path
            path = path or info.get("filepath") or ydl.prepare_filename(info)
        p = Path(path)
        if job["kind"] == "audio" and p.suffix.lower() != "." + (job.get("audio_format") or "mp3"):
            alt = p.with_suffix("." + (job.get("audio_format") or "mp3"))
            if alt.exists():
                p = alt
        job.update(stage="done", path=str(p), name=p.name, size=p.stat().st_size if p.exists() else 0)
    except Cancelled:
        job.update(stage="cancelled")
    except Exception as e:
        traceback.print_exc()
        job.update(stage="error", error=friendly_error(e))


def open_folder(path):
    path = str(path)
    if sys.platform.startswith("win"):
        os.startfile(path)  # noqa
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


class Handler(BaseHTTPRequestHandler):
    server_version = "PendampingKonversiMedia/" + VERSION

    def log_message(self, *a):
        pass

    def cors(self):
        origin = self.headers.get("Origin")
        # Halaman yang dibuka langsung dari file punya Origin "null".
        if origin in ("null", f"http://{HOST}:{PORT}", f"http://localhost:{PORT}"):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Vary", "Origin")

    def send_json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.cors()
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def host_ok(self):
        # Hanya terima permintaan yang ditujukan ke komputer ini (mencegah DNS rebinding).
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if not self.host_ok():
            return self.send_json({"error": "host"}, 403)
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path in ("/", "/index.html"):
            b = PAGE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)
        elif u.path.lstrip("/") in STATIC and (HERE / u.path.lstrip("/")).is_file():
            name = u.path.lstrip("/")
            b = (HERE / name).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", STATIC[name])
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        elif u.path == "/api/ping":
            self.send_json({"ok": True, "version": VERSION, "yt_dlp": yt_dlp.version.__version__,
                            "folder": str(OUT_DIR), "ffmpeg": bool(FFMPEG), "deno": bool(DENO)})
        elif u.path == "/api/job":
            job = JOBS.get(q.get("id"))
            if not job:
                return self.send_json({"error": "Tugas tidak ditemukan."}, 404)
            self.send_json({k: v for k, v in job.items() if k not in ("cancel",)})
        elif u.path == "/api/file":
            job = JOBS.get(q.get("id"))
            if not job or job.get("stage") != "done" or not Path(job["path"]).exists():
                return self.send_json({"error": "Berkas tidak ada."}, 404)
            p = Path(job["path"])
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(p.stat().st_size))
            self.cors()
            self.end_headers()
            with p.open("rb") as f:
                while chunk := f.read(1 << 20):
                    self.wfile.write(chunk)
        else:
            self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        if not self.host_ok():
            return self.send_json({"error": "host"}, 403)
        u = urlparse(self.path)
        try:
            data = self.body()
        except Exception:
            return self.send_json({"error": "Permintaan tidak valid."}, 400)
        if u.path == "/api/info":
            url = (data.get("url") or "").strip()
            if not url.startswith(("http://", "https://")):
                return self.send_json({"error": "Tautan harus diawali http:// atau https://"}, 400)
            try:
                self.send_json(get_info(url))
            except Exception as e:
                self.send_json({"error": friendly_error(e)}, 400)
        elif u.path == "/api/download":
            url = (data.get("url") or "").strip()
            if not url.startswith(("http://", "https://")):
                return self.send_json({"error": "Tautan tidak valid."}, 400)
            jid = uuid.uuid4().hex[:12]
            job = {"id": jid, "url": url, "kind": "audio" if data.get("kind") == "audio" else "video",
                   "height": data.get("height"), "audio_format": data.get("audio_format") if data.get("audio_format") in ("mp3", "m4a", "wav") else "mp3",
                   "stage": "start", "loaded": 0, "total": 0, "cancel": False, "started": time.time()}
            with LOCK:
                JOBS[jid] = job
            threading.Thread(target=run_job, args=(job,), daemon=True).start()
            self.send_json({"id": jid})
        elif u.path == "/api/cancel":
            job = JOBS.get(data.get("id"))
            if job:
                job["cancel"] = True
            self.send_json({"ok": True})
        elif u.path == "/api/open-folder":
            OUT_DIR.mkdir(parents=True, exist_ok=True)
            try:
                open_folder(OUT_DIR)
                self.send_json({"ok": True})
            except Exception as e:
                self.send_json({"error": str(e)}, 500)
        else:
            self.send_json({"error": "not found"}, 404)


def main():
    try:
        srv = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError:
        print("Pendamping sudah berjalan. Membuka aplikasi di browser...")
        webbrowser.open(f"http://{HOST}:{PORT}/")
        return
    url = f"http://{HOST}:{PORT}/"
    print("=" * 60)
    print(" Pendamping Konversi Media sedang berjalan")
    print(f" Aplikasi: {url}")
    print(f" Hasil unduhan disimpan di: {OUT_DIR}")
    print(f" yt-dlp {yt_dlp.version.__version__} | ffmpeg: {'ada' if FFMPEG else 'TIDAK ADA'} | deno: {'ada' if DENO else 'tidak ada'}")
    print(" Biarkan jendela ini terbuka selama memakai aplikasi.")
    print(" Tutup jendela ini (atau tekan Ctrl+C) untuk berhenti.")
    print("=" * 60)
    if "--no-browser" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
