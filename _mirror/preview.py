"""本機預覽：python _mirror/preview.py  →  開 http://localhost:8000/web/fellow/

網站用 jQuery .load() 載入 header/footer，直接雙擊 HTML（file://）會載不到，
所以要用這支小伺服器，並且掛在跟線上一樣的 /web/fellow/ 路徑下。
"""
import http.server, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIX = "/web/fellow"
PORT = int(os.environ.get("PORT") or (sys.argv[1] if len(sys.argv) > 1 else 8000))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def translate_path(self, path):
        p = path.split("?", 1)[0]
        if p in ("", "/"):
            p = PREFIX + "/"
        if p == PREFIX or p.startswith(PREFIX + "/"):
            p = p[len(PREFIX):] or "/"
        return super().translate_path(p)

    def do_GET(self):
        if self.path in ("", "/", PREFIX):
            self.send_response(301)
            self.send_header("Location", PREFIX + "/")
            self.end_headers()
            return
        super().do_GET()


if __name__ == "__main__":
    print(f"http://localhost:{PORT}{PREFIX}/", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
