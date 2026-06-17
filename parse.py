# -*- coding: utf-8 -*-
"""Parse the two source HTML files into a JSON dataset for the web page."""
import re, json, sys, html

UP = r"C:\Users\nazo\.claude\uploads\a1216e65-71b9-4186-9ba3-6eddd9c3b1a1"
APPENDIX = UP + r"\78ef289f-appendix2.html.html"
RYOUKIN  = UP + r"\de31ca6c-ryoukin_tokaido_sanyo.html.html"


def read(path):
    data = open(path, "rb").read()
    for enc in ("cp932", "utf-8"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "replace")


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


# ---- 1. appendix2 : station -> km from Tokyo --------------------------------
def parse_km():
    txt = read(APPENDIX)
    # each <tr> has: station name cell, then 東京から cell (first numeric), ...
    km = {}
    order = []
    for tr in re.findall(r"<tr>(.*?)</tr>", txt, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(cells) < 2:
            continue
        name = strip_tags(cells[0]).strip()
        val = strip_tags(cells[1]).strip().replace(",", "")
        if not name:
            continue
        m = re.match(r"^\d+(?:\.\d+)?$", val)
        if not m:
            continue
        km[name] = float(val)
        order.append(name)
    return km, order


# ---- 2. ryoukin : fare matrices ---------------------------------------------
def parse_fare_table(txt, header_after, ncells):
    """Find the data rows of a table given its header station list.
    Returns dict: rowstation -> list of cell-html (len up to len(cols))."""
    # locate first occurrence of the header sequence to know column order
    cols = header_after
    rows = {}
    for tr in re.findall(r"<tr>(.*?)</tr>", txt, re.S):
        # row pattern: <td>km</td> <th>station</th> <td>...</td>...
        thm = re.search(r"<th[^>]*>(.*?)</th>", tr, re.S)
        if not thm:
            continue
        station = strip_tags(thm.group(1)).strip()
        if station not in cols and station not in ("博多",):
            continue
        tds = re.findall(r"<td[^>]*?(class=\"bnone\")?[^>]*>(.*?)</td>", tr, re.S)
        # first td is km, rest are fares (skip bnone empties)
        fare_cells = []
        first = True
        for cls, body in tds:
            if first:
                first = False
                continue  # km cell
            if cls:  # bnone placeholder (empty span)
                continue
            fare_cells.append(body)
        if fare_cells:
            if station not in rows or len(fare_cells) > len(rows[station]):
                rows[station] = fare_cells
    return cols, rows


def nums(cell):
    """Return (list_of_numbers, italic_flags) from a multi-line fare cell."""
    parts = re.split(r"<br\s*/?>", cell)
    out = []
    for p in parts:
        italic = "italic" in p
        t = strip_tags(p)
        t = t.replace("*", "").replace(",", "").replace(".", "").strip()
        # note: source has stray '.' typos like 10.480 meaning 10,480
        m = re.search(r"\d+", t)
        if m:
            out.append((int(m.group(0)), italic))
    return out


HIKARI_COLS = ["東京","品川","新横浜","小田原","熱海","三島","新富士","静岡","掛川",
    "浜松","豊橋","三河安城","名古屋","岐阜羽島","米原","京都","新大阪","新神戸",
    "西明石","姫路","相生","岡山","新倉敷","福山","新尾道","三原","東広島","広島",
    "新岩国","徳山","新山口","厚狭","新下関","小倉"]

NOZOMI_COLS = ["東京","品川","新横浜","名古屋","京都","新大阪","新神戸","姫路",
    "岡山","福山","広島","徳山","新山口","小倉"]

# JR東海 旅客営業規則 別表第2号ツ「新幹線指定席特急料金」の駅順（公式・正）
OFFICIAL_ORDER = ["東京","品川","新横浜","小田原","熱海","三島","新富士","静岡",
    "掛川","浜松","豊橋","三河安城","名古屋","岐阜羽島","米原","京都","新大阪",
    "新神戸","西明石","姫路","相生","岡山","新倉敷","福山","新尾道","三原",
    "東広島","広島","新岩国","徳山","新山口","厚狭","新下関","小倉","博多"]


# 距離別特急料金（指定席・基準額）。公式表の値がこれより安い区間＝指定席特定。
BANDS = [(100, 2290), (200, 3060), (300, 3930), (400, 4710), (500, 5150),
    (600, 5490), (700, 5920), (800, 6460), (900, 7030), (1000, 7570),
    (1100, 8130), (1200, 8670)]


def band_fare(km):
    for d, f in BANDS:
        if km <= d:
            return f
    return BANDS[-1][1]


PAGE1 = UP + r"\23e41393-page_1.html"
PAGE3 = UP + r"\904564a4-page_3.html"
PAGE1_COLS = [["東京", "品川"], ["新横浜"], ["名古屋"], ["京都"], ["新大阪"]]
PAGE3_COLS = [["新大阪"], ["新神戸"], ["岡山"], ["広島"], ["小倉"], ["博多"]]


def _stations_of(label):
    t = re.sub(r"<[^>]+>", "", label)
    t = re.sub(r"[\s　/]+", "", t)
    if "東京" in t and "品川" in t:
        return ["東京", "品川"]
    return [t] if t in set(OFFICIAL_ORDER) else []


def extract_tokutei(path, page_cols):
    """jr-shinkansen 料金表の斜字（<i>…※ = 自由席特定料金）セルから特定区間を抽出。"""
    txt = read(path)
    idx = {s: i for i, s in enumerate(OFFICIAL_ORDER)}
    found = set()
    for tr in re.findall(r"<tr>(.*?)</tr>", txt, re.S):
        thm = re.search(r"<th[^>]*>(.*?)</th>", tr, re.S)
        if not thm:
            continue
        rows = _stations_of(thm.group(1))
        if not rows:
            continue
        cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        for i, cell in enumerate(cells):
            if i >= len(page_cols):
                break
            if "<i" in cell or "※" in cell:
                for rs in rows:
                    for cs in page_cols[i]:
                        if rs == cs:
                            continue
                        a, b = sorted([rs, cs], key=lambda s: idx[s])
                        found.add(a + "|" + b)
    return found


def parse_official(path=r"K:\scripts\2026\tokaido-shinkansen\table.txt"):
    """別表第2号ツ（pdftotext -table 出力）から指定席特急料金マトリクスを読む。
    返り値: {(駅A,駅B): 指定席特急料金}（A,B は OFFICIAL_ORDER 上の順）"""
    idx = {s: i for i, s in enumerate(OFFICIAL_ORDER)}
    shitei = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^(\S+)\s+((?:[\d,]+\s*)+)$", line.strip())
        if not m:
            continue
        row = m.group(1)
        if row not in idx:
            continue
        r = idx[row]
        vals = [int(x.replace(",", "")) for x in m.group(2).split()]
        # 行 row は列 OFFICIAL_ORDER[0..r-1] への料金を持つ（下三角）
        if len(vals) != r:
            raise ValueError(f"{row}: 期待{r}個, 実際{len(vals)}個 -> {vals}")
        for c, v in enumerate(vals):
            shitei[(OFFICIAL_ORDER[c], row)] = v
    return shitei


def main():
    km, order = parse_km()
    txt = read(RYOUKIN)

    # The two tables are duplicated; parse_fare_table dedupes by station keeping
    # the row with the most cells. のぞみ cells have 3 numbers, ひかり 2.
    _, all_rows = parse_fare_table(txt, HIKARI_COLS, 34)

    # classify rows by cell arity: collect both nozomi(3) & hikari(2) variants.
    # Because dedupe keeps the longest list, a station appearing in both tables
    # keeps whichever has more cells. We must parse separately. Re-scan.
    nozomi_rows, hikari_rows = {}, {}
    eigyo = {"東京": 0.0}  # 東京からの営業キロ（料金計算用。実キロとは異なる）
    for tr in re.findall(r"<tr>(.*?)</tr>", txt, re.S):
        thm = re.search(r"<th[^>]*>(.*?)</th>", tr, re.S)
        if not thm:
            continue
        station = strip_tags(thm.group(1)).strip()
        tds = re.findall(r"<td([^>]*)>(.*?)</td>", tr, re.S)
        fares = []
        first = True
        for attrs, body in tds:
            if first:
                first = False
                # 営業キロ列は "612.3" のような単純な数値のみ。料金の複数段セル
                # (例: 西明石の特別表 "9,610<br>6,330<br>5,290") を誤って拾わない
                km_txt = strip_tags(body).strip()
                if ("<br" not in body) and ("," not in body) \
                        and re.match(r"^\d+(?:\.\d+)?$", km_txt) \
                        and float(km_txt) <= 1300 and station not in eigyo:
                    eigyo[station] = float(km_txt)
                continue
            if "bnone" in attrs:
                continue
            fares.append(body)
        if not fares:
            continue
        sample = nums(fares[0])
        arity = len(sample)
        if arity >= 3:
            tgt = nozomi_rows
        elif arity == 2:
            tgt = hikari_rows
        else:
            continue
        if station not in tgt or len(fares) > len(tgt[station]):
            tgt[station] = fares

    # Build pair data
    pairs = {}  # "A|B" sorted by index -> dict

    def setpair(a, b, **kw):
        key = a + "|" + b
        d = pairs.setdefault(key, {})
        for k, v in kw.items():
            if v is not None:
                d[k] = v

    # ひかり: cols order HIKARI_COLS, rows from 品川..博多
    for station, fares in hikari_rows.items():
        for i, cell in enumerate(fares):
            if i >= len(HIKARI_COLS):
                break
            col = HIKARI_COLS[i]
            vals = nums(cell)
            if len(vals) < 2:
                continue
            unchin = vals[0][0]
            shitei_val, shitei_italic = vals[1]
            if shitei_italic:
                jiyu = shitei_val
                # note: italic(*) = 自由席特定特急料金. ひかり/こだま指定席は一律2,250円
                hikari_shitei = 2250
            else:
                hikari_shitei = shitei_val
                jiyu = shitei_val - 520
            setpair(col, station, unchin=unchin,
                    hikari_shitei=hikari_shitei, jiyu=jiyu)

    # のぞみ: cols NOZOMI_COLS, 上段 unchin, 中段 指定, 下段 自由(特定)
    for station, fares in nozomi_rows.items():
        for i, cell in enumerate(fares):
            if i >= len(NOZOMI_COLS):
                break
            col = NOZOMI_COLS[i]
            vals = nums(cell)
            if len(vals) < 3:
                continue
            # 運賃は ひかり表(上段)を正とする。のぞみ表には誤植(例: 小倉-博多
            # 11,410)があるため unchin は上書きしない。
            nozomi_shitei = vals[1][0]
            jiyu = vals[2][0]
            setpair(col, station, nozomi_shitei=nozomi_shitei, jiyu=jiyu)

    # --- 指定席特急料金は公式表（別表第2号ツ）を正とし、自由席=指定席-530円 ---
    # 運賃(unchin)は情報新幹線データを流用。指定席/自由席は公式表で確定する。
    official = parse_official()
    final = {}
    idx = {s: i for i, s in enumerate(OFFICIAL_ORDER)}
    shitei_tok = set()  # 指定席特定（長距離・競争区間。自由席は指定-530のまま）
    for (a, b), shitei in official.items():
        key = a + "|" + b
        unchin = (pairs.get(key) or pairs.get(b + "|" + a) or {}).get("unchin")
        final[key] = {
            "unchin": unchin,
            "shitei": shitei,
            "jiyu": shitei - 530,
        }
        # 指定席特定：公式表の額が営業キロの距離帯標準額より安い区間
        ek = abs(eigyo[a] - eigyo[b])
        if shitei < band_fare(ek):
            shitei_tok.add(key)
    missing_unchin = [k for k, v in final.items() if v["unchin"] is None]

    # 自由席特定（短距離の斜字※区間）。自由席を990円とみなす対象。
    jiyu_tok = extract_tokutei(PAGE1, PAGE1_COLS) | extract_tokutei(PAGE3, PAGE3_COLS)
    jiyu_tok.add("東京|品川")  # 表で同一列扱いのため漏れるが自由席特定区間
    jiyu_tok = {k for k in jiyu_tok if k in final}

    tokutei = sorted(k for k in (shitei_tok | jiyu_tok) if k in final)
    tokutei_jiyu = sorted(jiyu_tok)

    out = {
        "km": km,            # 実キロ（appendix2）
        "eigyo": eigyo,      # 営業キロ（料金計算用）
        "stations": OFFICIAL_ORDER,
        "pairs": final,
        "tokutei": tokutei,        # 特定特急料金が設定されている区間（🚩表示用）
        "tokutei_jiyu": tokutei_jiyu,  # 自由席特定（990円とみなす短距離区間）
    }
    json.dump(out, open(r"K:\scripts\2026\tokaido-shinkansen\data.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("pairs (official):", len(final))
    print("missing unchin:", len(missing_unchin), missing_unchin[:10])
    print("tokutei:", len(tokutei), " tokutei_jiyu:", len(tokutei_jiyu))
    print("jiyu_tok sample (with 営業キロ):")
    for k in tokutei_jiyu[:30]:
        a, b = k.split("|")
        print(f"   {k}  {abs(eigyo[a]-eigyo[b]):.1f}km")


if __name__ == "__main__":
    main()
