import os
#!/usr/bin/env python3
"""LING'S NOTES 靜態網站產生器。
用法：python3 build.py   → 產生 docs/（GitHub Pages 從 docs/ 發布）
內容來源：content/reading/*.md（照 Ling 的心得格式）
"""
import hashlib, html, re, shutil
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
SITE = "LING'S NOTES"
NAV = [("閱讀", "reading/"), ("文章", "essays/"), ("關於", "about/")]
CARDS_URL = ""  # 公開站不連到私人區（Ling 決定）
TAGLINE = "閱讀和累積的過程"
INTRO = "帶著過往的一切，走向你的下一個旅途"

LOCK = ('<svg aria-hidden="true" width="11" height="11" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.2"><rect x="5" y="11" width="14" height="10" rx="2"/>'
        '<path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>')
CAPS = ["#D8C9EE", "#CFE2F6", "#FBF1D9", "#F8D4A8"]  # 書頭：reflect-lilac / reflect-blue / cream / peach
GRADS = ["#EEE6F8 0%, #E6F0FA 55%, #FBF1D9 100%", "#E6F0FA 0%, #FBF1D9 55%, #F8D4A8 100%",
         "#FBF1D9 0%, #EEE6F8 100%", "#F8D4A8 0%, #FBF1D9 50%, #E6F0FA 100%"]
md = lambda s: markdown.markdown(s.strip(), extensions=["sane_lists"])
esc = html.escape
CSSV = hashlib.md5((ROOT / "assets/style.css").read_bytes()).hexdigest()[:8]


def parse(path):
    text = path.read_text(encoding="utf-8")
    text = re.split(r"\n---\s*\n\s*## 〔給 Ling 確認〕", text)[0]
    text = re.sub(r"(?m)^(?!\d+\. )([^\s#>\-|].*)\n(?=- |\d+\. )", r"\1\n\n", text)  # 清單前補空行
    text = re.sub(r"(?m)^ {2}(?=- |\d+\. )", "    ", text)  # 兩格縮排的子清單改四格
    m = re.match(r"#\s*(\w\d{3})\s*《(.+?)》", text)
    bid, full = m.group(1), m.group(2)
    title, _, sub = full.partition("：")
    secs, cur = {}, None
    for line in text.splitlines()[1:]:
        h = re.match(r"##\s+(.+)", line)
        if h:
            cur = h.group(1).strip(); secs[cur] = []
        elif cur:
            secs[cur].append(line)
    secs = {k: "\n".join(v).strip() for k, v in secs.items()}
    info = dict(re.findall(r"-\s*\*\*(.+?)\*\*：(.+)", secs.get("基本資訊", "")))
    one = re.sub(r"^>\s*", "", secs.get("一句話總結", ""), flags=re.M).strip()
    if one in ("", "待補"):
        one = ""
    return dict(id=bid, title=title, sub=sub, info=info, one=one, secs=secs)


SITE_URL = "https://firenzeul-glitch.github.io/note/"
DEFAULT_DESC = "閱讀和累積的過程"


def plain(t, n=90):
    t = re.sub(r"<[^>]+>|\*\*|\[\[|\]\]|^#+\s*|^[->]\s*", "", t or "", flags=re.M)
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= n else t[:n] + "…"


def page(title, body, depth, active="", desc=""):
    up = "../" * depth
    nav = "".join(
        f'<a href="{up}{u}" class="pill{" on" if n == active else ""}"'
        f'{" aria-current=page" if n == active else ""}>{n}</a>' for n, u in NAV)
    cards = ''  # 公開站不放想法卡入口
    return f"""<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc or DEFAULT_DESC)}">
<meta property="og:site_name" content="{SITE}"><meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc or DEFAULT_DESC)}">
<meta property="og:image" content="{SITE_URL}assets/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&family=Noto+Serif+TC:wght@500;700&display=swap">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml"><link rel="icon" href="{up}assets/favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{up}assets/style.css?v={CSSV}"></head><body><div class="wrap">
<header class="top"><a class="logo" href="{up}">{SITE}</a><nav aria-label="網站">{nav}{cards}</nav></header>
{body}
<footer class="foot"><span>{SITE}・閱讀和累積的過程</span><span>© 2026 Ling</span></footer>
</div></body></html>"""


def cover(b, up, h=176):
    f = ROOT / "assets/covers" / f"{b['id']}.jpg"
    if f.exists():
        return f'<img src="{up}assets/covers/{b["id"]}.jpg" alt="{esc(b["title"])} 封面" style="height:{h}px">'
    return f'<span class="nocover" style="height:{h}px;width:{round(h*0.7)}px">封面待補</span>'


def card(b, up, i, show_one=True):
    meta = "・".join(x for x in (b["id"], b["info"].get("類型", ""), b["info"].get("閱讀日期", "")) if x)
    extra = (f'<p>{esc(b["one"])}</p>' if show_one and b["one"]
             else f'<span class="muted">{esc(b["info"].get("作者", ""))}</span>')
    return (f'<a class="card" href="{up}reading/{b["id"]}/" data-type="{esc(b["info"].get("類型", ""))}">'
            f'<div class="cv" style="background:linear-gradient(135deg,{GRADS[i % 4]})">{cover(b, up)}</div>'
            f'<div class="cb"><span class="meta"><span class="mid">{b["id"]}</span>'
            f'<span class="mrest">{"・".join(esc(x) for x in (b["info"].get("類型", ""), b["info"].get("閱讀日期", "")) if x)}</span></span>'
            f'<b>{esc(b["title"])}</b>{extra}</div></a>')


def notes_html(raw):
    lines = raw.splitlines()
    label = ""
    if lines and not lines[0].startswith(("#", "-", "1")):
        label = lines.pop(0).strip().rstrip("。")
    parts = re.split(r"^###\s+(.+)$", "\n".join(lines), flags=re.M)
    intro, cards = parts[0].strip(), []
    for i in range(1, len(parts), 2):
        cards.append(f'<div class="note"><b>{esc(parts[i])}</b>{md(parts[i+1])}</div>')
    body = (md(intro) if intro else "") + (f'<div class="notes">{"".join(cards)}</div>' if cards else "")
    return label, body


def video(url, label):
    m = re.search(r"(?:v=|youtu\.be/)([\w-]{11})", url)
    img = (f'<img src="https://i.ytimg.com/vi/{m.group(1)}/hqdefault.jpg" alt="" loading="lazy" onerror="this.remove()">'
           if m else "")
    return (f'<a class="vthumb" href="{url}" target="_blank" rel="noopener"><span class="vimg">{img}'
            f'<span class="vplay" aria-hidden="true">▶</span></span><span class="vlab">{esc(label)} ↗</span></a>')


def related(raw, books, up):
    out = []
    for item in re.findall(r"^-\s*(.+)$", raw, flags=re.M):
        m = re.match(r"(\w\d{3})", item)
        url = re.search(r"https?://\S+", item)
        if m and m.group(1) in books:
            out.append(f'<a class="chip" href="{up}reading/{m.group(1)}/">{esc(item)}</a>')
        elif url:
            lab = item[:url.start()].strip(" ：:") or "連結"
            out.append(video(url.group(0), lab))
        else:
            out.append(f'<span class="chip">{esc(item)}</span>')
    return out


def rel_html(rel):
    chips = [r for r in rel if not r.startswith('<a class="vthumb"')]
    vids = [r for r in rel if r.startswith('<a class="vthumb"')]
    return ((f'<div class="chips"><span class="muted">相關</span>{"".join(chips)}</div>' if chips else "")
            + (f'<div class="vgrid">{"".join(vids)}</div>' if vids else ""))


def prose_md(raw):
    """心得內文：一般段落照 md；「:::改變框」那段改成 ChangedBox 漸層框（換行保留）。"""
    out, buf = [], []
    for para in re.split(r"\n\s*\n", raw.strip()):
        if para.startswith(":::改變框"):
            if buf: out.append(md("\n\n".join(buf))); buf = []
            out.append(f'<section class="echg">{markdown.markdown(para.split(chr(10), 1)[1], extensions=["sane_lists", "nl2br"])}</section>')
        else:
            buf.append(para)
    if buf: out.append(md("\n\n".join(buf)))
    return re.sub(r"<p>(<img [^>]+>)</p>", r'<figure class="pimg">\1<figcaption>點圖放大</figcaption></figure>', "".join(out))


ZOOM = """<dialog class="zoom" id="zoom" aria-label="放大圖片"><button type="button" class="zclose" aria-label="關閉">×</button><div class="zwrap"><img alt=""></div></dialog>
<script>(()=>{const d=document.getElementById('zoom'),im=d.querySelector('img');
document.querySelectorAll('.art .prose img').forEach(i=>{i.tabIndex=0;i.setAttribute('role','button');i.title='點一下放大';
const o=()=>{im.src=i.src;im.alt=i.alt;d.showModal()};i.onclick=o;i.onkeydown=e=>{if(e.key==='Enter')o()}});
d.querySelector('.zclose').onclick=()=>d.close();d.onclick=e=>{if(e.target===d)d.close()}})()</script>"""


def book_page(b, books):
    up, s, info = "../../", b["secs"], b["info"]
    rows = "".join(f"<dt>{k if k != '閱讀日期' else '閱讀'}</dt><dd>{esc(info[k])}</dd>"
                   for k in ("作者", "原書名", "閱讀日期", "來源") if k in info)
    rel = related(s.get("相關連結", ""), books, up)
    art = []
    if b["one"]:
        art.append(f'<blockquote class="one"><span aria-hidden="true">“</span><p>{esc(b["one"])}</p></blockquote>')
    if s.get("適合誰"):
        art.append(f'<p class="who"><span>適合誰</span>{esc(s["適合誰"])}</p>')
    if s.get("心得"):
        art.append(f'<section class="prose"><h2>心得</h2>{prose_md(s["心得"])}</section>')
    if s.get("這本書改變了我什麼"):
        art.append(f'<section class="changed"><h2>這本書改變了我什麼</h2>{md(s["這本書改變了我什麼"])}</section>')
    if s.get("重點筆記"):
        label, body = notes_html(s["重點筆記"])
        art.append('<div class="rule" aria-hidden="true"></div>')
        art.append(f'<section class="prose"><div class="h2row"><h2>重點筆記</h2>'
                   f'<span class="muted small">{esc(label)}</span></div>{body}</section>')
    quotes = re.findall(r"^-\s*(.+)$", s.get("書中的幾句話", ""), flags=re.M)
    if quotes:
        qs = "".join(f'<blockquote class="q">{esc(q)}</blockquote>' for q in quotes)
        art.append(f'<section class="prose"><h2>書中的幾句話</h2>{qs}'
                   f'<span class="muted small">— {esc(info.get("作者", ""))}《{esc(b["title"])}》</span></section>')
    body = f"""<section class="head"><a class="back" href="{up}reading/"><span aria-hidden="true">←</span>回到閱讀</a>
<span class="meta">{b["id"]} · {esc(info.get("類型", ""))}</span><h1>{esc(b["title"])}</h1>
{f'<p class="muted">{esc(b["sub"])}</p>' if b["sub"] else ""}</section>
<div class="cols"><aside class="side"><div class="cvbig" style="background:linear-gradient(135deg,{GRADS[0]})">{cover(b, up, 184)}</div>
<dl class="info">{rows}</dl>{rel_html(rel)}</aside>
<article class="art">{"".join(art)}</article></div>{ZOOM if "<img" in "".join(art) else ""}"""
    return page(f"{b['title']}｜{SITE}", body, 2, "閱讀", plain(b["one"] or b["secs"].get("心得", "")))


RDESC = {"閱讀心得": "讀過的書和收穫，和轉成行動的部分。",
         "一日一書櫃": "在圖書館挑一個書櫃、一本書，讀 30 分鐘，用說的記下感興趣的部分，再交給 AI 整理。",
         "影音心得": "從影片裡學到的東西，和我後來怎麼用上它。"}
RTITLE = {"閱讀心得": "閱讀", "一日一書櫃": "一日一書櫃", "影音心得": "影音"}


def rhead(active, up, counts):
    tabs = [("閱讀心得", "reading/"), ("一日一書櫃", "reading/shelf/"), ("影音心得", "reading/video/")]
    t = "".join(f'<a class="rtab{" on" if n == active else ""}" href="{up}{u}"'
                f'{" aria-current=page" if n == active else ""}>{RTITLE[n]} <span>{counts[n]}</span></a>' for n, u in tabs)
    return f'<section class="rhead"><nav class="rtabs" aria-label="閱讀分類">{t}</nav><div class="rtitle"><h1>{RTITLE[active]}</h1><p>{RDESC[active]}</p></div></section>'


def unwiki(s):
    return re.sub(r"\[\[(.+?)\]\]", r"\1", s)


def parse_simple(path):
    text = unwiki(path.read_text(encoding="utf-8"))
    text = re.sub(r"(?m)^([^\s#>\-].*)\n(?=- )", r"\1\n\n", text)  # 清單前補空行，避免黏進上一段
    m = re.match(r"#\s*(\w\d{3})\s*《?(.+?)》?\s*\n", text)
    bid, title = m.group(1), m.group(2).strip()
    secs, cur = {}, None
    for line in text.splitlines()[1:]:
        h = re.match(r"##\s+(.+)", line)
        if h:
            cur = h.group(1).strip(); secs[cur] = []
        elif cur:
            secs[cur].append(line)
    secs = {k: "\n".join(v).strip() for k, v in secs.items()}
    info = dict(re.findall(r"-\s*\*\*(.+?)\*\*：(.+)", secs.get("基本資訊", "")))
    vids = re.findall(r"^\s+-\s*(.+?)：(https?://\S+)", secs.get("基本資訊", ""), flags=re.M)
    return dict(id=bid, title=title, secs=secs, info=info, vids=vids)


def chips_plain(raw):
    items = re.findall(r"^-\s*(.+)$", raw, flags=re.M)
    return (f'<div class="chips"><span class="muted">相關</span>{"".join(f"<span class=chip>{esc(x)}</span>" for x in items)}</div>'
            if items else "")


def spine(row, i, linked, up):
    bid, title, author, date = row
    short = re.split(r"[：:，,？?。]", title)[0] if len(title) > 12 else title
    h = 150 + min(len(short), 12) * 8
    inner = (f'<span class="sp-t">{esc(short)}</span><span class="sp-id">{bid[1:]}</span>')
    style = f'height:{h}px;--cap:{CAPS[i % 4]}'
    tip = esc(f"{bid} {title}" + (f"・{author}" if author else ""))
    if linked:
        return f'<a class="spine" href="{up}reading/shelf/{bid}/" style="{style}" title="{tip}">{inner}</a>'
    return f'<span class="spine" style="{style}" title="{tip}">{inner}</span>'


def shelf_page(b, counts):
    up, s, info = "../../../", b["secs"], b["info"]
    meta = "・".join(x for x in (info.get("作者", ""), info.get("閱讀日期", ""), info.get("類型", "")) if x)
    parts = []
    if s.get("開場"):
        parts.append(f'<div class="opening">{md(s["開場"])}</div>')
    if s.get("我的聯想"):
        parts.append(f'<section class="changed"><h2>我的聯想</h2>{md(s["我的聯想"])}</section>')
    if s.get("這次讀到"):
        segs = re.split(r"^###\s+(.+)$", s["這次讀到"], flags=re.M)
        cards = "".join(f'<div class="note"><b>{esc(segs[i])}</b>{md(segs[i+1])}</div>' for i in range(1, len(segs), 2))
        parts.append(f'<section class="prose"><div class="h2row"><h2>這次讀到</h2><span class="muted small">口說內容由 AI 整理</span></div>'
                     f'<div class="notes two">{cards}</div></section>')
    body = f"""<section class="head narrow"><a class="back" href="{up}reading/shelf/"><span aria-hidden="true">←</span>回到一日一書櫃</a>
<span class="meta">{b["id"]}</span><h1>{esc(b["title"])}</h1>
<div class="bmeta"><span class="btag">一日一書櫃・30 分鐘選讀</span><span class="muted">{esc(meta)}</span></div></section>
<article class="art narrow">{"".join(parts)}</article>"""
    return page(f"{b['title']}｜{SITE}", body, 3, "閱讀", plain(s.get("開場", "")))


def video_page(c):
    up, s, info = "../../../", c["secs"], c["info"]
    vids = "".join(video(u, n) for n, u in c["vids"])
    art = []
    if s.get("心得"):
        art.append(f'<section class="prose"><h2>心得</h2>{prose_md(s["心得"])}</section>')
    if s.get("影片重點整理"):
        label, body = notes_html(s["影片重點整理"])
        art.append('<div class="rule" aria-hidden="true"></div>')
        art.append(f'<section class="prose"><h2>影片重點整理</h2>{body}</section>')
    rows = f'<dt>頻道</dt><dd>{esc(info.get("頻道", ""))}</dd><dt>影片</dt><dd>{len(c["vids"])} 支</dd>'
    body = f"""<section class="head"><a class="back" href="{up}reading/video/"><span aria-hidden="true">←</span>回到影音心得</a>
<span class="meta">{c["id"]} · 影音心得</span><h1>{esc(c["title"])}</h1></section>
<div class="cols"><aside class="side"><dl class="info">{rows}</dl><div class="vgrid single">{vids}</div>{chips_plain(s.get("相關連結", ""))}</aside>
<article class="art">{"".join(art)}</article></div>{ZOOM if "<img" in "".join(art) else ""}"""
    return page(f"{c['title']}｜{SITE}", body, 3, "閱讀", plain(s.get("心得", "")))


def video_card(c, up, i):
    m = re.search(r"(?:v=|youtu\.be/)([\w-]{11})", c["vids"][0][1]) if c["vids"] else None
    img = f'<img src="https://i.ytimg.com/vi/{m.group(1)}/hqdefault.jpg" alt="" loading="lazy" onerror="this.remove()">' if m else ""
    meta = f'{c["id"]}・{c["info"].get("頻道", "")}・{len(c["vids"])} 支影片'
    return (f'<a class="card" href="{up}reading/video/{c["id"]}/"><div class="cv vcv" style="background:linear-gradient(135deg,{GRADS[i % 4]})">'
            f'<span class="vimg">{img}<span class="vplay" aria-hidden="true">▶</span></span></div>'
            f'<div class="cb"><span class="meta">{esc(meta)}</span><b>{esc(c["title"])}</b></div></a>')


ESSAYS = {}


def parse_essay(path):
    text = path.read_text(encoding="utf-8")
    title = re.match(r"#\s*(.+)", text).group(1).strip()
    head, body = text.split("\n\n", 1)
    meta = dict(re.findall(r"^-\s*\*\*(.+?)\*\*：(.+)$", head, flags=re.M))
    m = re.search(r"\n## (.+)\n", "\n" + body)
    vtitle, extra = "", ""
    if m:
        vtitle = m.group(1).strip(); body, extra = body.split("## " + vtitle, 1)
    body, _, sidetxt = body.partition("\n%%側欄\n")
    paras = [x.strip() for x in re.split(r"\n\s*\n", body.strip()) if x.strip()]
    lead = paras.pop(0) if paras and not paras[0].startswith((">", "==", ":::")) else ""
    return dict(slug=path.stem, title=title, date=meta.get("日期", ""), summary=meta.get("摘要", ""),
                kind=meta.get("類別", ""), mark=meta.get("標記", ""),
                books=[x.strip() for x in re.split(r"[、,]", meta.get("串起的書", "")) if x.strip()],
                lead=lead, paras=paras, vtitle=vtitle,
                side=[x.strip() for x in re.split(r"\n\s*\n", sidetxt.strip()) if x.strip()],
                videos=re.findall(r"^-\s*(.+?)：(https?://\S+)", extra, flags=re.M))


def eblock(para, up):
    """文章裡的區塊：:::時間線／:::對照／:::框／:::圖 說明（下列 路徑｜小字）。"""
    head, *rows = para.splitlines()
    kind, _, cap = head[3:].strip().partition(" ")
    rows = [r.split("｜", 1) + [""] for r in rows if r.strip()]
    capd = f'<figcaption>{esc(cap)}</figcaption>' if cap else ""
    if kind == "時間線":
        li = "".join(f'<li><b>{esc(a)}</b><span>{esc(b)}</span></li>' for a, b, *_ in rows)
        return f'<figure class="etl"><ol>{li}</ol>{capd}</figure>'
    if kind == "對照":
        li = "".join(f'<div><b>{esc(a)}</b><p>{esc(b)}</p></div>' for a, b, *_ in rows)
        return f'<figure class="ecmp"><div>{li}</div>{capd}</figure>'
    if kind == "框":
        inner = "\n".join(r[0] if not r[1] else "｜".join(r[:2]) for r in rows)
        parts = [x for x in re.split(r"\n(?=### )", inner)]
        body = "".join(f'<h3 class="esub">{esc(x[4:].splitlines()[0])}</h3>' + markdown.markdown("\n".join(x.splitlines()[1:]), extensions=["nl2br"]) if x.startswith("### ") else markdown.markdown(x, extensions=["nl2br"]) for x in parts)
        return f'<section class="ebox">{body}</section>'
    imgs = "".join(f'<div><img src="{up}{esc(a)}" alt="{esc(b)}" loading="lazy"><span>{esc(b)}</span></div>' for a, b, *_ in rows)
    return f'<figure class="efig n{len(rows)}"><div>{imgs}</div>{capd}</figure>'


def essay_body(paras, up="../../"):
    out = []
    for para in paras:
        mark = para.strip()
        if mark.startswith(":::欄"):
            out.append('<div class="ecol2"><div>' if mark == ":::欄" else '</div><div>' if mark == ":::欄下一欄" else '</div></div>'); continue
        if para.startswith(":::文章 "):  # 側欄或內文放另一篇文章的圖卡
            e2 = ESSAYS.get(para[6:].strip())
            if e2: out.append(essay_card(e2, up))
            continue
        if para.startswith(":::改變框"):  # ChangedBox 底色（淡紫到淡藍）的框，裡面照一般內文排
            out.append(f'<section class="echg">{markdown.markdown(para.split(chr(10), 1)[1], extensions=["sane_lists", "nl2br"])}</section>'); continue
        if para.startswith(":::"):
            out.append(eblock(para, up)); continue
        if para.startswith("### "):
            out.append(f'<h3 class="esub">{esc(para[4:].strip())}</h3>'); continue
        k = re.match(r">\s*(K-?\d{3})\s+(.+)", para)
        if k:
            out.append(f'<p class="idea">{esc(k.group(2))}</p>')  # 想法：彩色細線＋粗體，不顯示編號
        elif para.startswith("=="):
            out.append(f'<p class="ending">{"<br>".join(esc(x.strip()) for x in para[2:].strip().splitlines())}</p>')
        elif para.startswith(">"):
            out.append(f'<p class="pull">{esc(re.sub(r"^>\s*", "", para, flags=re.M))}</p>')
        else:
            para = re.sub(r"~~(.+?)~~", r"<del>\1</del>", para)  # 刪除線
            out.append(markdown.markdown(para, extensions=["sane_lists", "nl2br"]))
    return "".join(out)


def essay_page(e, books):
    up = "../../"
    chips = []
    for x in e["books"]:
        b = books.get(x)
        chips.append(f'<a class="chip" href="{up}reading/{x}/">{x} {esc(b["title"])}</a>' if b
                     else f'<span class="chip">{esc(x)}</span>')
    vids = "".join(video(u, n) for n, u in e["videos"])
    side = ((f'<div class="sgroup"><b>這篇串起的書</b><div class="chips">{"".join(chips)}</div></div>' if chips else "")
            + (f'<div class="sgroup"><b>{esc(e["vtitle"])}</b><div class="vgrid">{vids}</div></div>' if vids else "")
            + essay_body(e["side"]))
    side = f'<aside class="eside">{side}</aside>' if side else ""
    lead = f'<p class="lead">{esc(e["lead"])}</p>' if e["lead"] else ""
    body = f"""<section class="ehead"><div class="ebar" aria-hidden="true"></div><a class="back" href="{up}essays/"><span aria-hidden="true">←</span>回到文章</a>
<span class="meta">ESSAY・{esc(e["date"])}</span><h1>{esc(e["title"])}</h1>{lead}</section>
<div class="ecols"><article class="essay">{essay_body(e["paras"])}</article>{side}</div>"""
    return page(f"{e['title']}｜{SITE}", body, 2, "文章", plain(e["summary"]))


def ecover(e, up):
    """文章配圖：assets/img/essays/<slug>.jpg 有放才顯示，沒有就只留漸層。"""
    if (ROOT / f"assets/img/essays/{e['slug']}.jpg").exists():
        return f'<img src="{up}assets/img/essays/{e["slug"]}.jpg" alt="">'
    return ""


def essay_card(e, up):
    ncards = sum(1 for p in e["paras"] if re.match(r">\s*K-?\d{3}", p))
    tags = f'<span class="tag">{len(e["books"])} 本書</span>' if e["books"] else ""
    kind = f'・{esc(e["kind"])}' if e["kind"] else ""
    return (f'<a class="ecard" href="{up}essays/{e["slug"]}/" data-year="{esc(e["date"][:4])}">'
            f'<div class="emark" aria-hidden="true">{ecover(e, up)}</div>'
            f'<div class="ebody"><span class="meta">{esc(e["date"])}{kind}</span><b>{esc(e["title"])}</b>'
            f'<p>{esc(e["summary"])}</p><div class="tags">{tags}</div></div></a>')


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("")
    books = {b["id"]: b for b in map(parse, sorted((ROOT / "content/reading").glob("*.md")))}
    order = sorted(books.values(), key=lambda b: b["id"], reverse=True)

    def write(rel, s):
        p = OUT / rel / "index.html"; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s, encoding="utf-8")

    for b in order:
        write(f"reading/{b['id']}", book_page(b, books))

    types = sorted({b["info"].get("類型", "") for b in order} - {""})
    btns = '<button type="button" aria-pressed="true" data-f="">全部</button>' + "".join(
        f'<button type="button" aria-pressed="false" data-f="{esc(t)}">{esc(t)}</button>' for t in types)
    grid = "".join(card(b, "../", i, False) for i, b in enumerate(order))
    shelf_rows = [l.split("\t") for l in (ROOT / "content/shelf/_list.tsv").read_text(encoding="utf-8").splitlines() if l.strip()]
    shelf = {b["id"]: b for b in map(parse_simple, sorted((ROOT / "content/shelf").glob("B*.md")))}
    vids = sorted(map(parse_simple, (ROOT / "content/video").glob("C*.md")), key=lambda c: c["id"], reverse=True)
    counts = {"閱讀心得": len(order), "一日一書櫃": len(shelf_rows), "影音心得": len(vids)}
    write("reading", page(f"閱讀｜{SITE}", f"""{rhead("閱讀心得", "../", counts)}
<div class="cols"><aside class="side">
<div class="stats"><div><b>{len(order)}</b><span>本書</span></div><div><b>{len(types)}</b><span>個分類</span></div></div>
<div class="filters" role="group" aria-label="分類">{btns}</div></aside>
<div class="lst"><div class="viewbar" role="group" aria-label="顯示方式">
<button type="button" class="vbtn" data-v="grid" aria-pressed="true" aria-label="書封顯示" title="書封顯示"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/></svg></button>
<button type="button" class="vbtn" data-v="list" aria-pressed="false" aria-label="清單顯示" title="清單顯示"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/></svg></button></div>
<div class="grid" id="grid">{grid}</div><nav class="pager" id="pager" aria-label="分頁"></nav></div></div>
<script>(()=>{{const N=20,grid=document.getElementById('grid'),pager=document.getElementById('pager'),cards=[...grid.querySelectorAll('.card')];
let f='',p=+(new URLSearchParams(location.search).get('page'))||1;
function render(scroll){{const m=cards.filter(c=>!f||c.dataset.type===f),n=Math.max(1,Math.ceil(m.length/N));if(p>n)p=n;
cards.forEach(c=>c.hidden=true);m.slice((p-1)*N,p*N).forEach(c=>c.hidden=false);
if(n<2){{pager.innerHTML='';pager.hidden=true;}}else{{pager.hidden=false;let h=`<button type="button" class="pg" data-p="${{p-1}}" ${{p<2?'disabled':''}}>‹ 上一頁</button>`;
for(let i=1;i<=n;i++)h+=`<button type="button" class="pg num" data-p="${{i}}" ${{i===p?'aria-current="page"':''}}>${{i}}</button>`;
h+=`<button type="button" class="pg" data-p="${{p+1}}" ${{p>=n?'disabled':''}}>下一頁 ›</button>`;pager.innerHTML=h;}}
if(scroll)document.querySelector('.lst').scrollIntoView({{behavior:'smooth',block:'start'}});}}
pager.onclick=e=>{{const b=e.target.closest('.pg');if(!b||b.disabled)return;p=+b.dataset.p;const u=new URL(location);p>1?u.searchParams.set('page',p):u.searchParams.delete('page');history.pushState({{p}},'',u);render(true);}};
addEventListener('popstate',()=>{{p=+(new URLSearchParams(location.search).get('page'))||1;render(false);}});
document.querySelectorAll('.vbtn').forEach(b=>b.onclick=()=>{{document.querySelectorAll('.vbtn').forEach(x=>x.setAttribute('aria-pressed',x===b));grid.classList.toggle('listA',b.dataset.v==='list');}});
document.querySelectorAll('.filters button').forEach(b=>b.onclick=()=>{{document.querySelectorAll('.filters button').forEach(x=>x.setAttribute('aria-pressed',x===b));f=b.dataset.f;p=1;const u=new URL(location);u.searchParams.delete('page');history.replaceState(null,'',u);render(false);}});
render(false);}})();</script>""", 1, "閱讀"))

    for b in shelf.values():
        write(f"reading/shelf/{b['id']}", shelf_page(b, counts))
    months = {}
    for r in shelf_rows:
        months.setdefault(r[3], []).append(r)
    yrs = sorted({m[:4] for m in months}, reverse=True)
    groups = ""
    for mo in sorted(months, reverse=True):
        rows = months[mo]
        sp = "".join(spine(r, int(r[0][1:]), r[0] in shelf, "../../") for r in rows)
        groups += (f'<div class="shelfgrp" data-year="{mo[:4]}"><div class="spines">{sp}</div>'
                   f'<div class="plank" aria-hidden="true"></div><span class="mlabel">{mo}・{len(rows)} 本</span></div>')
    ybtn = (f'<button type="button" aria-pressed="true" data-f="">全部</button>'
            + "".join(f'<button type="button" aria-pressed="false" data-f="{y}">{y}</button>' for y in yrs))
    write("reading/shelf", page(f"一日一書櫃｜{SITE}", f"""{rhead("一日一書櫃", "../../", counts)}
<div class="cols"><aside class="side">
<div class="stats"><div><b>{len(shelf_rows)}</b><span>本書</span></div><div><b>{len(months)}</b><span>個月</span></div></div>
<div class="filters" role="group" aria-label="年份">{ybtn}</div></aside>
<div class="shelves" id="shelves">{groups}</div></div>
<script>document.querySelectorAll('.filters button').forEach(b=>b.onclick=()=>{{
document.querySelectorAll('.filters button').forEach(x=>x.setAttribute('aria-pressed',x===b));
document.querySelectorAll('#shelves .shelfgrp').forEach(c=>c.hidden=!!b.dataset.f&&c.dataset.year!==b.dataset.f);}});</script>""", 2, "閱讀"))

    for c in vids:
        write(f"reading/video/{c['id']}", video_page(c))
    nv = sum(len(c["vids"]) for c in vids)
    vgrid = "".join(video_card(c, "../../", i) for i, c in enumerate(vids))
    write("reading/video", page(f"影音心得｜{SITE}", f"""{rhead("影音心得", "../../", counts)}
<div class="cols"><aside class="side">
<div class="stats"><div><b>{len(vids)}</b><span>篇心得</span></div><div><b>{nv}</b><span>支影片</span></div></div></aside>
<div class="grid">{vgrid}</div></div>""", 2, "閱讀"))

    hero_img = (ROOT / "assets/img/hero.jpg").exists()
    hero = ('<img class="hero" src="assets/img/hero.jpg" alt="桌上的書、筆、花與咖啡的水彩插圖">' if hero_img
            else '<div class="hero heroph" aria-hidden="true"></div>')
    essays = sorted(map(parse_essay, (ROOT / "content/essays").glob("*.md")), key=lambda e: e["date"], reverse=True)
    ESSAYS.update((e["slug"], e) for e in essays)
    for e in essays:
        write(f"essays/{e['slug']}", essay_page(e, books))
    latest = "".join(card(b, "", i) for i, b in enumerate(order[:3]))
    def col(title, href, inner):
        return (f'<section class="hcol"><div class="h2row"><h2>{title}</h2><a class="muted small" href="{href}">全部 →</a></div>'
                f'<div class="hbody">{inner}</div></section>')
    recent = sorted(shelf_rows, key=lambda r: r[0], reverse=True)[:6]
    sp = "".join(spine(r, int(r[0][1:]), r[0] in shelf, "") for r in reversed(recent))
    shelf_col = col("一日一書櫃", "reading/shelf/",
                    f'<div class="hshelf"><div class="spines">{sp}</div><div class="plank" aria-hidden="true"></div>'
                    f'<span class="mlabel">最近 {len(recent)} 本・{recent[-1][3]}～{recent[0][3]}</span></div>')
    def emini(e):
        return (f'<a class="hli" href="essays/{e["slug"]}/"><span class="meta">{esc(e["date"])}</span>'
                f'<b>{esc(e["title"])}</b><p>{esc(e["summary"])}</p></a>')
    essay_col = col("文章", "essays/",
                    '<div class="hlist">' + "".join(emini(e) for e in essays[:2]) + '</div>') if essays else ""
    video_col = col("影音", "reading/video/", video_card(vids[0], "", 0)) if vids else ""
    latest_e = f'<div class="hrow">{shelf_col}{essay_col}{video_col}</div>'
    write("", page(SITE, f"""<section class="intro"><div class="introtext">
<span class="kicker">READ · THINK · WRITE</span><h1>{TAGLINE}</h1><p class="muted">{INTRO}</p>
<div class="btns"><a class="btn pearl" href="reading/">看閱讀心得</a><a class="btn" href="essays/">看文章</a></div></div>{hero}</section>
<section class="block"><div class="h2row"><h2>最新閱讀</h2><a class="muted small" href="reading/">全部 →</a></div>
<div class="grid">{latest}</div></section>{latest_e}""", 0))

    years = sorted({e["date"][:4] for e in essays if e["date"]}, reverse=True)
    ebtn = (f'<button type="button" aria-pressed="true" data-f="">全部・{len(essays)}</button>'
            + "".join(f'<button type="button" aria-pressed="false" data-f="{y}">{y}</button>' for y in years))
    elist = "".join(essay_card(e, "../") for e in essays)
    write("essays", page(f"文章｜{SITE}", f"""<section class="ehead"><div class="ebar short" aria-hidden="true"></div>
<h1 class="big">文章</h1><p class="lead">不一定是一本書，不同的書跟經驗放在一起的心得。</p></section>
<div class="filters" role="group" aria-label="年份">{ebtn}</div>
<div class="elist" id="elist">{elist}</div>
<script>document.querySelectorAll('.filters button').forEach(b=>b.onclick=()=>{{
document.querySelectorAll('.filters button').forEach(x=>x.setAttribute('aria-pressed',x===b));
document.querySelectorAll('#elist .ecard').forEach(c=>c.hidden=!!b.dataset.f&&c.dataset.year!==b.dataset.f);}});</script>""", 1, "文章"))
    hero_rel = "../assets/img/hero.jpg"
    av = os.environ.get("ABOUT_V", "C")
    origin = "首頁那句「帶著過往的一切，走向你的下一個旅途」，發想自電影《蜘蛛人：驚奇再起》裡，關的畢業演說。"
    if av == "A":   # 插圖頁首（同閱讀區）
        head = ('<section class="rhead ahead-a"><span class="kicker">ABOUT</span><div class="rtitle"><h1>我是 Ling</h1>'
                '<p>帶著過往的一切，走向你的下一個旅途。</p></div></section>')
        first = '<p class="lead">這句話發想自電影《蜘蛛人：驚奇再起》裡，關的畢業演說。</p>'
    elif av == "B":  # 文字頁首＋金句卡
        head = '<section class="ehead"><span class="kicker">ABOUT</span><h1 class="big">我是 Ling</h1></section>'
        first = ('<figure class="aquote"><blockquote>帶著過往的一切，<br>走向你的下一個旅途</blockquote>'
                 '<figcaption>發想自電影《蜘蛛人：驚奇再起》裡，關的畢業演說。</figcaption></figure>')
    else:           # 漸層細條頁首（同文章頁）
        head = ('<section class="ehead"><div class="ebar" aria-hidden="true"></div><span class="kicker">ABOUT</span>'
                '<h1 class="big aname">我是 Ling</h1><p class="lead">' + origin + '</p></section>')
        first = ""
    about = f"""{head}
<div class="cols acols"><article class="art about">{first}
<section class="prose"><h2>關於我</h2>
<p>2014 年是關注社會的起點。2023 年重新檢視、梳理自己，接下來到 2026 年，都在整頓跟調整。</p>
<p>這幾年，書籍帶給我很深的影響。在此之前大多是讀小說，但也多虧以往十幾萬、甚至到百萬字的閱讀，現在才能維持看書的習慣。</p></section>
<section class="prose"><h2>為什麼有這個網站</h2>
<p>做成網站，最開始是想把自己的閱讀心得做成好看的形式，也包含了想要嘗試 Claude 的功能。做著做著，發現也在觀察自己的軌跡。</p></section>
<p class="ending">看著自己走過的路、擁有的東西，以及想要感謝的一切。</p>
<section class="prose"><h2>這裡有什麼</h2><ul class="asteps">
<li><a href="../reading/"><b>閱讀</b><span>整本讀完的書，寫下心得和轉成行動的部分。</span></a></li>
<li><a href="../reading/shelf/"><b>一日一書櫃</b><span>在圖書館挑一本書讀 30 分鐘，用說的記下來。</span></a></li>
<li><a href="../reading/video/"><b>影音</b><span>從影片裡學到的東西。</span></a></li>
<li><a href="../essays/"><b>文章</b><span>把不同的書和經驗放在一起的心得。</span></a></li></ul></section></article>
<aside class="side aside-about"><img class="ahero" src="{hero_rel}" alt="桌上的書、筆、花與咖啡的水彩插圖">
<div class="astats"><div><b>{len(order)}</b><span>本閱讀心得</span></div><div><b>{len(shelf_rows)}</b><span>本一日一書櫃</span></div>
<div><b>{len(vids)}</b><span>篇影音</span></div><div><b>{len(essays)}</b><span>篇文章</span></div></div></aside></div>"""
    write("about", page(f"關於｜{SITE}", about, 1, "關於"))
    print(f"built {len(order)} books → docs/")


if __name__ == "__main__":
    build()
