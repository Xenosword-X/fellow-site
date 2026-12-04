"""把共用的導覽列、頁尾直接寫進每一頁（取代原本的 jQuery .load()）。

改選單或頁尾時：
  1. 改 header.html / footer.html（根目錄頁面用）和 header2.html / footer2.html（category/、product/ 用）
  2. 執行  python _mirror/sync_layout.py
  3. 每一頁標記 <!-- layout:... START --> 到 <!-- layout:... END --> 之間的內容會被換成最新版本
     （標記之間不要手動改，下次同步會被蓋掉）

第一次執行時，會把空的 <div class="headerpage"></div>、<div class="footerpage"></div>
和 .load() 那段 script 轉成上面的標記區塊。可以重複執行，內容沒變就不會寫檔。
加上 --check 只檢查、不寫檔（有頁面需要更新時回傳 1）。
"""
import os, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = "--check" in sys.argv
SKIP = {"header.html", "header2.html", "footer.html", "footer2.html"}
NOTE = "由 {src} 產生，請改 {src} 後執行 python _mirror/sync_layout.py"


def read_fragment(name):
    t = open(os.path.join(ROOT, name), encoding="utf-8").read().replace("\r\n", "\n")
    t = re.sub(r"^\s*<!DOCTYPE html>\s*\n", "", t)
    if re.search(r'<script src="[^"]*jquery[^"]*"', t):
        print(f"{name} 裡還有載入 jQuery，頁面本身已經載入過了，請先刪掉那一行")
        sys.exit(1)
    return t.strip("\n")


def split_footer(t):
    """頁尾片段 = 版面（HTML）＋ 回到頂端的 script；script 要放在 jQuery 之後"""
    i = t.find("<!-- 回到頂端按鈕語法 start-->")
    if i < 0:
        i = t.find("<script")
    if i < 0:
        return t.strip("\n"), ""
    return t[:i].strip("\n"), t[i:].strip("\n")


def block(tag, src, body, indent, nl):
    lines = [f"{indent}<!-- layout:{tag} START（{NOTE.format(src=src)}） -->"]
    lines += [(indent + l) if l.strip() else "" for l in body.split("\n")] if body else []
    lines.append(f"{indent}<!-- layout:{tag} END -->")
    return nl.join(lines)


frag = {}
for h, f in [("header.html", "footer.html"), ("header2.html", "footer2.html")]:
    fm, fs = split_footer(read_fragment(f))
    frag[h] = {"header": (h, read_fragment(h)), "footer": (f, fm), "footer-script": (f, fs)}

pages = []
for d, _, files in os.walk(ROOT):
    rel_d = os.path.relpath(d, ROOT).replace(os.sep, "/")
    if rel_d.split("/")[0] in ("_mirror", "_site", "_notes", ".git", ".github", ".claude", "css", "js", "img"):
        continue
    for fn in files:
        if fn.endswith(".html") and not (rel_d == "." and fn in SKIP):
            pages.append(fn if rel_d == "." else f"{rel_d}/{fn}")
pages.sort()

errors, changed = [], []
for rel in pages:
    path = os.path.join(ROOT, *rel.split("/"))
    raw = open(path, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    t = raw.decode("utf-8-sig")
    nl = "\r\n" if "\r\n" in t else "\n"
    key = "header.html" if "/" not in rel else "header2.html"
    F = frag[key]
    orig = t

    # ---- 第一次：把 .load() 轉成標記 ----
    m_load = re.search(r'([ \t]*)<script>\s*\$\(\s*function\s*\(\)\s*\{\s*(?:/\*.*?\*/)?\s*'
                       r'\$\("\.headerpage"\)\.load\("([^"]+)"\);\s*\$\("\.footerpage"\)\.load\("([^"]+)"\);\s*\}\);\s*</script>',
                       t, re.S)
    if m_load:
        want = ("header.html", "footer.html") if key == "header.html" else ("../header2.html", "../footer2.html")
        if (m_load.group(2), m_load.group(3)) != want:
            errors.append(f"{rel}: .load() 載入的是 {m_load.group(2)}、{m_load.group(3)}，預期 {want}")
            continue
        ind = m_load.group(1)
        t = t[:m_load.start()] + f"{ind}<!-- layout:footer-script START --><!-- layout:footer-script END -->" + t[m_load.end():]
        for cls, tag in [("headerpage", "header"), ("footerpage", "footer")]:
            n = len(re.findall(rf'<div class="{cls}">\s*</div>', t))
            if n != 1:
                errors.append(f"{rel}: 空的 .{cls} 有 {n} 個")
                break
            t = re.sub(rf'<div class="{cls}">\s*</div>',
                       f'<div class="{cls}"><!-- layout:{tag} START --><!-- layout:{tag} END --></div>', t)
        else:
            pass
        if errors and errors[-1].startswith(rel):
            continue
    elif ".load(" in t:
        errors.append(f"{rel}: 有 .load() 但格式不認得")
        continue

    # ---- 每次：換掉標記之間的內容 ----
    for tag in ("header", "footer", "footer-script"):
        src, body = F[tag]
        pat = re.compile(rf'([ \t]*)(<div class="\w+page">)?<!-- layout:{re.escape(tag)} START.*?<!-- layout:{re.escape(tag)} END -->(</div>)?', re.S)
        ms = pat.findall(t)
        if len(ms) != 1:
            errors.append(f"{rel}: layout:{tag} 標記有 {len(ms)} 組")
            break

        def rep(m, src=src, body=body, tag=tag):
            ind, opener, closer = m.group(1), m.group(2) or "", m.group(3) or ""
            if opener:   # 版面放在 div 裡面，跟 .load() 產生的 DOM 一樣
                return (ind + opener + nl + block(tag, src, body, ind + "    ", nl) + nl + ind + closer)
            return block(tag, src, body, ind, nl)
        t = pat.sub(rep, t)
    else:
        if t != orig:
            changed.append((path, (b"\xef\xbb\xbf" if bom else b"") + t.encode("utf-8"), rel))
        continue

if errors:
    print("沒有寫入任何檔案，錯誤：")
    print("\n".join(errors))
    sys.exit(1)
print(f"檢查 {len(pages)} 頁，需要更新 {len(changed)} 頁")
for _, _, rel in changed:
    print("  ", rel)
if CHECK:
    sys.exit(1 if changed else 0)
for path, data, _ in changed:
    open(path, "wb").write(data)
if changed:
    print("已寫入")
