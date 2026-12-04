"""產出 GitHub Pages 預覽版：python _mirror/build_preview.py  →  _site/

只改預覽版，原始檔（要交給 1111 上傳的檔案）完全不動。預覽版會：
1. 把 <a href="https://trade.1111.com.tw/web/fellow/..."> 改成相對路徑，點選單和內文連結時留在預覽站
   （canonical、og、schema 不改，繼續指向正式站）
2. 每頁加 <meta name="robots" content="noindex, nofollow">，避免預覽站被 Google 收錄成重複內容
3. 拿掉 1111 全站的 GTM（含 noscript），避免預覽流量混進 GA／Clarity
4. 只複製網站檔案：不含 _mirror/、_notes/、README、header/footer 範本、.github 等
"""
import io, os, posixpath, re, shutil, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
BASE = "https://trade.1111.com.tw/web/fellow/"
SKIP_DIRS = {"_mirror", "_notes", "_site", ".git", ".github", ".claude", "__pycache__"}
SKIP_FILES = {"README.md", ".gitignore", ".gitattributes", "header.html", "footer.html", "header2.html", "footer2.html"}

GTM_RE = re.compile(
    r"[ \t]*<!-- Google Tag Manager( \(noscript\))? -->.*?<!-- End Google Tag Manager( \(noscript\))? -->[ \t]*\r?\n?",
    re.S)
A_RE = re.compile(r'(<a\b[^>]*?\bhref=")' + re.escape(BASE) + r'([^"]*)(")')


def to_relative(page, target):
    """page、target 都是網站內路徑（例如 product/pad.html、floor-sweeping-machine.html#s1）。"""
    path, sep, frag = target.partition("#")
    path, qsep, query = path.partition("?")
    if path == "" or path.endswith("/"):
        path += "index.html"
    rel = posixpath.relpath(path, posixpath.dirname(page) or ".")
    return rel + (qsep + query) + (sep + frag)


def transform(page, s):
    s, links = A_RE.subn(lambda m: m.group(1) + to_relative(page, m.group(2)) + m.group(3), s)
    s, gtm = GTM_RE.subn("", s)
    if 'name="robots"' in s:
        s = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex, nofollow" />', s)
    else:
        s = re.sub(r"(<head[^>]*>)(\r?\n)", r'\1\2    <meta name="robots" content="noindex, nofollow" />\2', s, count=1)
    assert 'content="noindex, nofollow"' in s, page
    assert "googletagmanager" not in s, page
    return s, links, gtm


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    pages = files = links = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            src = os.path.join(dirpath, name)
            rel = os.path.relpath(src, ROOT).replace("\\", "/")
            if rel in SKIP_FILES:
                continue
            dst = os.path.join(OUT, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if name.endswith(".html"):
                with open(src, "rb") as f:
                    s = f.read().decode("utf-8")
                s, n, _ = transform(rel, s)
                with open(dst, "wb") as f:
                    f.write(s.encode("utf-8"))
                pages += 1
                links += n
            else:
                shutil.copy2(src, dst)
            files += 1
    # GitHub Pages 預設會跑 Jekyll；加 .nojekyll 讓檔案原樣發佈
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print(f"_site/ 完成：{files} 個檔案，{pages} 頁，{links} 個連結改成相對路徑，已加 noindex、拿掉 GTM")


if __name__ == "__main__":
    main()
