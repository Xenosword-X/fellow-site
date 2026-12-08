"""產品清單的單一資料來源，並重新產生各頁的產品列表區塊。

用法：
    python _mirror/products.py          # 依 PRODUCTS 重新產生下列區塊
    python _mirror/products.py --check  # 只檢查，不寫檔

會重新產生的區塊：
1. 分類頁左側選單（.menu_Left）
2. 分類頁的產品卡片：<!-- products:grid 分類 START/END --> 之間
3. 產品頁的「推薦其他商品」：<section class="recommendation ...">，取同分類的其他 3 項
4. 首頁「熱門洗地清潔產品」：<!-- products:home START/END --> 之間（HOME 清單）
5. 首頁 LocalBusiness schema 的 hasOfferCatalog

增減產品時：改 PRODUCTS（產品頁本身要另外新增或刪除），再執行本程式與 sync_layout.py。
"""
import io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://trade.1111.com.tw/web/fellow/"

# 分類：key -> (分類頁檔名, 名稱)
CATS = {
    "sweeper": ("category-auto-sweeper.html", "掃地機系列"),
    "scrubber": ("category-auto-scrubber.html", "洗地機系列"),
    "robot": ("category-cleaning-robot.html", "清潔機器人系列"),
    "accessory": ("category-accessories.html", "配件系列"),
}

# 品名以飛樂官網（fellow.com.tw）為準；kw 是 H1 後面【】裡的字；card 是卡片上的簡介
PRODUCTS = [
    # 掃地機
    dict(file="auto-sweeper-26B.html", cat="sweeper", name="自動掃地機 26-B", kw="工業用大型掃地機", img="26-B.jpg",
         card="工業用大型掃地機廠商推薦，自動掃地機第一選擇，適合中小型工廠掃地清潔需求或健身房等場所。機身輕巧，電池動力，環保高效率。"),
    dict(file="auto-sweeper-26G.html", cat="sweeper", name="自動掃地機 26-G", kw="工業自動掃地機器人", img="26-G.jpg",
         card="汽油引擎動力，不用擔心電池沒電中斷作業，可以清潔室內和室外區域，清掃效率 2,925 平方公尺/時。"),
    dict(file="auto-sweeper-36B.html", cat="sweeper", name="自動掃地機 36-B", kw="大型自動掃地機", img="36-B.jpg",
         card="大型電動掃地機廠商推薦，由電池啟動的工業掃地機。無廢氣排放，低噪音，清潔高效率 4,140 平方公尺/時，無揚塵清潔。"),
    dict(file="auto-sweeper-36G.html", cat="sweeper", name="自動掃地機 36-G", kw="大型電動掃地機", img="36-G.jpg",
         card="汽油引擎動力，清潔效率高達 4,140 平方公尺/時，能深度無塵清潔室外區域與中大型工廠等地方。"),
    dict(file="rideon-sweeper-D36B.html", cat="sweeper", name="駕駛式掃地機 D-36B", kw="", img="D-36B.jpg",
         card="機身輕巧，迴轉半徑小於120公分，可通過88公分的走道，適用於室內和室外場合清掃，範圍為 6,840 平方公尺/時。"),
    dict(file="rideon-sweeper-D48B.html", cat="sweeper", name="駕駛式掃地機 D-48B", kw="", img="D-48B.jpg",
         card="專業用的工業掃地機，可通過120公分的走道，操作簡單且具有高面積的清潔性能，效率高達 8,640 平方公尺/時。"),
    dict(file="rideon-sweeper-D2.html", cat="sweeper", name="駕駛式掃地機 D2", kw="大坪數駕駛式掃地機", img="D2.jpg",
         card="專為倉儲、停車場等大坪數場域打造，清掃寬度 1,500 mm，清掃效率最高 10,500 平方公尺/時，全機不鏽鋼製。"),
    # 洗地機
    dict(file="auto-scrubber-CB21.html", cat="scrubber", name="自動洗地機 CB-21", kw="高CP值自動洗地機", img="CB-21.jpg",
         card="刷洗、清潔、吸乾一次完成，操作簡單、CP值高，適合中小型賣場、辦公室、餐飲業，清洗效率 2,650 平方公尺/時。"),
    dict(file="auto-scrubber-CB21D.html", cat="scrubber", name="自動洗地機 CB-21D", kw="全自動洗地機推薦", img="CB21D.jpg",
         card="全自動洗地機第一品牌，工業洗地機首選。適用廠房、飯店、醫院、辦公室等公共場所，提升清潔效率。"),
    dict(file="rideon-scrubber-DB33.html", cat="scrubber", name="駕駛式洗地機 DB-33", kw="大型工業用洗地機", img="DB-33.jpg",
         card="工業用大型洗地機首選，採用無刷馬達，清洗效率可達 4,800 平方公尺/時，迴轉半徑僅 1.3m。(電池充電式)"),
    dict(file="rideon-scrubber-DB660.html", cat="scrubber", name="駕駛式洗地機 DB660", kw="中大型駕駛式洗地機", img="DB660.jpg",
         card="一次完成刷洗、沖淨與吸乾，清洗寬度 660 mm，清洗效率最高 3,960 平方公尺/時，不鏽鋼底盤耐用防鏽。"),
    dict(file="rideon-scrubber-DB860.html", cat="scrubber", name="駕駛式洗地機 DB860", kw="大型工業洗地機", img="DB860.jpg",
         card="適合大型廠房、物流倉儲、大賣場，清洗寬度 860 mm，清水桶 150 L，清洗效率最高 5,160 平方公尺/時。"),
    # 商用清潔機器人
    dict(file="cleaning-robot-S100N.html", cat="robot", name="S100-N 商用清潔機器人", kw="戶外清掃機器人", img="S100-N.jpg",
         card="專為公園、工業園區、廣場等大型戶外場景打造，自主清掃、灑水與垃圾收集，清潔效率最高 3,000 平方公尺/時。"),
    dict(file="cleaning-robot-MIX1.html", cat="robot", name="MIX1 商用清潔機器人", kw="小型室內清潔機器人", img="MIX1.jpg",
         card="洗地、掃地、吸塵、塵推六種模式一鍵切換，噪音低至 55 dB，高度 550 mm 可穿行桌下，適合辦公室、飯店、醫院。"),
    dict(file="cleaning-robot-SC50.html", cat="robot", name="SC50 商用清潔機器人", kw="中小型洗地機器人", img="SC50.jpg",
         card="掃地、洗地、塵推三合一，支援梯控與門禁聯動、自動回充換水，適合購物中心、超市、醫院及商辦大樓。"),
    dict(file="cleaning-robot-SC80.html", cat="robot", name="SC80 商用清潔機器人", kw="大型洗地機器人", img="SC80.jpg",
         card="中大型場域的高效能清潔機器人，清水箱 140 L，清潔效率最高 4,000 平方公尺/時，適合倉儲、展館、體育館。"),
    # 配件及耗材
    dict(file="squeegee.html", cat="accessory", name="洗地機膠片（膠條）", kw="洗地機耗材、配件", img="squeegee.jpg",
         card="飛樂科技洗地機膠片、膠條，耐油、耐磨，給您高品質好用的洗地機配件。"),
    dict(file="floor-brush.html", cat="accessory", name="尼龍刷", kw="工業用大型洗地機耗材", img="20211221-4.jpg",
         card="大型工業洗地機尼龍刷，飛樂科技洗地機尼龍刷盤材質有：PP、杜邦絲、椰子棕、尼龍絲、PP直絲等。"),
    dict(file="pad.html", cat="accessory", name="菜瓜布", kw="2027高CP值洗地機耗材", img="20211221-5.jpg",
         card="自動洗地機專用菜瓜布，適用污垢或陳年積垢、容易損傷或較軟的地面。"),
    dict(file="main-brush.html", cat="accessory", name="主刷", kw="掃地機耗材", img="main-brush.jpg",
         card="掃地機清掃主要使用刷具，可調整刷毛的設計，耐用壽命長。"),
    dict(file="side-brush.html", cat="accessory", name="邊刷", kw="掃地機耗材", img="side-brush.jpg",
         card="掃地機清掃輔助使用刷具，走道邊角灰塵也能一併掃入。"),
    dict(file="cleaner-FC110.html", cat="accessory", name="萬用清潔劑 FC-110／FC-120", kw="地面清潔劑", img="FC-110.jpg",
         card="芳香、除垢多用途濃縮清潔劑，可稀釋 300～500 倍，清洗地面污垢、油漬而不傷地面。"),
    dict(file="floor-finish-FC210.html", cat="accessory", name="水蠟 FC-210", kw="地板保養蠟", img="FC-210.jpg",
         card="水性高分子樹脂與乳化蠟為主要原料，蠟面堅硬、耐磨、高光澤，防滑、防鞋跟印。"),
    dict(file="stripper-FC310.html", cat="accessory", name="除蠟劑 FC-310", kw="地板除蠟劑", img="FC-310.jpg",
         card="強效除蠟劑，迅速分解變黃變髒的舊蠟與油污，除蠟後可直接上蠟，不含氨水、無刺鼻氣味。"),
    dict(file="heavy-duty-cleaner-FC320.html", cat="accessory", name="強效型除污劑 FC-320／FC-321（胎痕去除劑）", kw="重油污清潔劑",
         img="FC-310.jpg",
         card="濃縮配方去除頑固污垢，適用膠痕、柏油、油墨、橡膠胎痕、口香糖、重油污等地面。"),
]

# 首頁「熱門洗地清潔產品」顯示的 8 項
HOME = ["auto-scrubber-CB21D.html", "auto-scrubber-CB21.html", "rideon-scrubber-DB33.html", "rideon-scrubber-DB860.html",
        "auto-sweeper-26B.html", "auto-sweeper-36B.html", "rideon-sweeper-D2.html", "cleaning-robot-SC50.html"]

BY_FILE = {p["file"]: p for p in PRODUCTS}


def title(p):
    """卡片與 H1 用的完整名稱。"""
    return p["name"] + (f"【{p['kw']}】" if p["kw"] else "")


def in_cat(cat):
    return [p for p in PRODUCTS if p["cat"] == cat]


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, s):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(s)


def nl_of(s):
    return "\r\n" if "\r\n" in s else "\n"


def cards(items, ind, link_prefix, img_prefix, col="col-sm-12 col-md-6 col-lg-4"):
    """產品卡片。link_prefix 是到 product/ 的路徑，img_prefix 是到網站根目錄的路徑。"""
    out = []
    for p in items:
        out += [
            f'{ind}<div class="{col}">',
            f'{ind}    <div class="text"><a href="{link_prefix}{p["file"]}">',
            f'{ind}        <img src="{img_prefix}img/{p["img"]}" width="100%" class="rounded-top" alt="{p["name"]}">',
            f'{ind}        <h3 class="h3-bgcolor">{title(p)}</h3>',
            f'{ind}        <p class="h3-p">{p["card"]}</p>',
            f'{ind}    </a>',
            f'{ind}    </div>',
            f'{ind}</div>',
        ]
    return out


def sidebar(ind):
    """左側選單，ind 是 menu_Left 那一層的縮排。"""
    out = [f'{ind}<div class="col-sm-0 col-md-3 col-lg-3 menu_Left">', f"{ind}    <div>"]
    for key, (_, label) in CATS.items():
        out.append(f'{ind}        <h5 class="menu_h5">{label}</h5>')
        out.append(f'{ind}        <ul class="menu_ul">')
        for p in in_cat(key):
            out.append(f'{ind}            <li><a href="../product/{p["file"]}">{p["name"]}</a></li>')
        out.append(f"{ind}        </ul>")
    out += [f"{ind}    </div>", f"{ind}</div>"]
    return out


def balanced_div(s, start):
    """回傳從 start（一個 <div 開頭）到對應 </div> 結尾的位置。"""
    depth = 0
    for m in re.compile(r"<div\b|</div>").finditer(s, start):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            return m.end()
    raise ValueError("unbalanced div")


def recommend(p, ind):
    group = in_cat(p["cat"])
    i = group.index(p)
    picks = [group[(i + k) % len(group)] for k in range(1, len(group))][:3]
    out = [f'{ind}<section class="recommendation pt-5">', f"{ind}    <h2>推薦其他商品</h2>", f"{ind}    <hr>", f'{ind}    <div class="row">']
    out += cards(picks, ind + "        ", "", "../")
    out += [f"{ind}    </div>", f"{ind}</section>"]
    return out


def catalog():
    names = {"sweeper": "工業用掃地機系列", "scrubber": "自動洗地機系列", "robot": "商用清潔機器人系列", "accessory": "清潔設備配件及耗材"}
    return {
        "@type": "OfferCatalog",
        "name": "各式清潔機械設備",
        "itemListElement": [
            {
                "@type": "OfferCatalog",
                "name": names[key],
                "itemListElement": [
                    {"@type": "Product", "image": BASE + "img/" + p["img"], "description": p["card"],
                     "url": BASE + "product/" + p["file"], "name": p["name"]}
                    for p in in_cat(key)
                ],
            }
            for key in CATS
        ],
    }


def replace_marked(s, name, make_lines, path):
    nl = nl_of(s)
    m = re.search(r"([ \t]*)<!-- " + re.escape(name) + r" START[^>]*-->.*?<!-- " + re.escape(name) + r" END -->", s, re.S)
    if not m:
        raise SystemExit(f"{path}: 找不到 <!-- {name} START/END -->")
    ind = m.group(1)
    block = [f"{ind}<!-- {name} START（由 _mirror/products.py 產生） -->"] + make_lines(ind) + [f"{ind}<!-- {name} END -->"]
    return s[:m.start()] + nl.join(block) + s[m.end():]


def update_category(path, key):
    s = read(path)
    nl = nl_of(s)
    m = re.search(r'([ \t]*)<div class="col-sm-0 col-md-3 col-lg-3 menu_Left">', s)
    end = balanced_div(s, m.start() + len(m.group(1)))
    s = s[:m.start()] + nl.join(sidebar(m.group(1))) + s[end:]
    if key == "all":
        for k in CATS:
            s = replace_marked(s, f"products:grid {k}", lambda ind, k=k: cards(in_cat(k), ind, "../product/", "../"), path)
    else:
        s = replace_marked(s, f"products:grid {key}", lambda ind: cards(in_cat(key), ind, "../product/", "../"), path)
    return s


def update_product(path, p):
    s = read(path)
    nl = nl_of(s)
    m = re.search(r'([ \t]*)<section class="recommendation[^"]*">.*?</section>', s, re.S)
    if not m:
        raise SystemExit(f"{path}: 找不到推薦其他商品區塊")
    return s[:m.start()] + nl.join(recommend(p, m.group(1))) + s[m.end():]


def update_index(path):
    s = read(path)
    s = replace_marked(s, "products:home", lambda ind: cards([BY_FILE[f] for f in HOME], ind, "product/", "",
                                                            "col-sm-12 col-md-6 col-lg-3"), path)
    nl = nl_of(s)
    for m in re.finditer(r'([ \t]*)<script type="application/ld\+json">(.*?)</script>', s, re.S):
        obj = json.loads(m.group(2))
        if obj.get("@type") == "LocalBusiness":
            obj["hasOfferCatalog"] = catalog()
            ind = m.group(1)
            body = nl.join(ind + "    " + l for l in json.dumps(obj, ensure_ascii=False, indent=4).split("\n"))
            s = s[:m.start()] + f'{ind}<script type="application/ld+json">{nl}{body}{nl}{ind}</script>' + s[m.end():]
            break
    return s


def main(check):
    jobs = []
    for key, (f, _) in CATS.items():
        jobs.append((os.path.join(ROOT, "category", f), lambda p, key=key: update_category(p, key)))
    jobs.append((os.path.join(ROOT, "category", "category-all.html"), lambda p: update_category(p, "all")))
    for prod in PRODUCTS:
        jobs.append((os.path.join(ROOT, "product", prod["file"]), lambda p, prod=prod: update_product(p, prod)))
    jobs.append((os.path.join(ROOT, "index.html"), update_index))
    missing = [prod["file"] for prod in PRODUCTS if not os.path.exists(os.path.join(ROOT, "product", prod["file"]))]
    missing += [p["img"] for p in PRODUCTS if not os.path.exists(os.path.join(ROOT, "img", p["img"]))]
    if missing:
        raise SystemExit("缺少檔案：" + "、".join(missing))
    changed = []
    for path, fn in jobs:
        old = read(path)
        new = fn(path)
        if new != old:
            changed.append(os.path.relpath(path, ROOT))
            if not check:
                write(path, new)
    verb = "需要更新" if check else "已更新"
    print(f"檢查 {len(jobs)} 頁，{verb} {len(changed)} 頁")
    for c in changed:
        print("  " + c)
    return 1 if (check and changed) else 0


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.exit(main("--check" in sys.argv))
