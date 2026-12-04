"""列出跟下載當時相比「改過」或「新增」的檔案，方便整理成交給工程上傳的清單。

用法：python _mirror/changed.py
比對基準是 _mirror/manifest.csv 裡記錄的 sha1（下載當下線上版本的指紋）。
"""
import csv, hashlib, os, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"_mirror", "_notes", "_site", ".git", ".github", ".claude"}  # _notes：SEO 分析筆記，不上傳
SKIP_FILES = {"README.md", ".gitignore", ".gitattributes"}

base = {}
with open(os.path.join(ROOT, "_mirror", "manifest.csv"), encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        if row.get("sha1") and row.get("bytes"):
            base[row["path"]] = row["sha1"]

changed, added, current = [], [], set()
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    for name in filenames:
        rel = os.path.relpath(os.path.join(dirpath, name), ROOT).replace("\\", "/")
        if rel in SKIP_FILES:
            continue
        current.add(rel)
        with open(os.path.join(dirpath, name), "rb") as fh:
            sha = hashlib.sha1(fh.read()).hexdigest()
        if rel not in base:
            added.append(rel)
        elif base[rel] != sha:
            changed.append(rel)
removed = sorted(set(base) - current)

for title, items in (("修改", changed), ("新增", added), ("刪除", removed)):
    print(f"{title}（{len(items)}）")
    for p in sorted(items):
        print("  /web/fellow/" + p)
if not (changed or added or removed):
    print("跟下載當時完全一樣，沒有要上傳的檔案。")
