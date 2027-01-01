"""Builds every page of proviewstudio.com.

  python3 _studio/build.py            build the pages
  python3 _studio/build.py --preview  build, then open them at http://localhost:8797

Words and projects live in _studio/. The .html files in the main folder are made
by this script, so edit _studio/ and not the .html files. See _studio/HOW-TO.md.
"""
import hashlib, html, json, re, shutil, struct, subprocess, sys
from pathlib import Path

S = Path(__file__).resolve().parent
R = S.parent
SITE = 'https://www.proviewstudio.com'
MAIL = 'proviewmediaco@gmail.com'
CALL = '<a href="tel:+17025271837">{}</a>'  # never show the number itself, only a linked word
CITIES = ['College Station', 'Houston', 'Austin', 'San Antonio', 'Waco', 'Dallas']
KINDS = {'photo': 'Photography', 'web': 'Websites', 'brand': 'Branding', 'soft': 'Software'}
problems, made = [], []

def svg(d, fill='none'):
    return f'<svg width="22" height="22" viewBox="0 0 24 24" fill="{fill}" stroke="{"none" if fill != "none" else "currentColor"}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
NX = svg('<path d="M5 12h14M13 6l6 6-6 6"/>')
TRI = svg('<path d="M8 5l11 7-11 7z"/>', 'currentColor')
e = lambda t: html.escape(str(t), quote=True).replace("'", '’').replace('&#x27;', '’')

def load(name):
    f = S / name
    try:
        return json.loads(f.read_text())
    except json.JSONDecodeError as x:
        sys.exit(f'STOPPED. {f.relative_to(R)} has a typing mistake near line {x.lineno}: {x.msg}')

# ---------- pictures ----------
def size(f):
    b = f.read_bytes()
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF: i += 1; continue
            m = b[i + 1]
            if m in (0xC0, 0xC1, 0xC2): return struct.unpack('>HH', b[i + 5:i + 9])[::-1]
            i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0] if not (m == 0xFF or 0xD0 <= m <= 0xD8) else (1 if m == 0xFF else 2)
    return None

seen = {}
def img(src, alt='', cls='', sizes='100vw', eager=False, w=None):
    sw = 900 if src.startswith('img/photos/') else 1200  # width of the lighter copy
    a = f' class="{cls}"' if cls else ''
    load_ = ' fetchpriority="high"' if eager else ' loading="lazy"'
    if src.startswith('http'):
        return f'<img{a} src="{e(src)}" alt="{e(alt)}"{load_}>'
    f = R / src
    if not f.exists():
        problems.append(f'Picture not found: {src}')
        return ''
    if src not in seen:
        d = size(f); small = ''
        if d and d[0] > sw * 1.25 and f.suffix.lower() in ('.jpg', '.jpeg'):
            small = 'img/small/' + src.removeprefix('img/')
            t = R / small
            if (not t.exists() or t.stat().st_mtime < f.stat().st_mtime) and shutil.which('sips'):
                t.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(['sips', '--resampleWidth', str(sw), '-s', 'formatOptions', '80', str(f), '--out', str(t)], capture_output=True)
            if not t.exists(): small = ''
            if f.stat().st_size > 1_500_000: problems.append(f'NOTE {src} is {f.stat().st_size/1e6:.1f} MB. Export it at 2400px wide so the page stays fast.')
        seen[src] = (d, small)
    d, small = seen[src]
    dim = f' width="{w}"' if w else (f' width="{d[0]}" height="{d[1]}"' if d else '')
    ss = f' srcset="/{small} {sw}w, /{src} {d[0]}w" sizes="{sizes}"' if small else ''
    return f'<img{a} src="/{src}"{ss} alt="{e(alt)}"{dim}{load_}>'
FULL = '(max-width:860px) 180vw, 100vw'
HALF = '(max-width:860px) 100vw, 50vw'
THIRD = '(max-width:860px) 100vw, 33vw'

# ---------- the page around every page ----------
def ver(p): return hashlib.md5((R / p).read_bytes()).hexdigest()[:8]
def page(path, title, desc, body, solid=False, scripts=(), share='img/share.jpg', index=True, ld=''):
    """path: '' for home, 'about', 'work/' for a folder's front page, 'work/solrise'."""
    f = R / (path + 'index.html' if path == '' or path.endswith('/') else path + '.html')
    f.parent.mkdir(parents=True, exist_ok=True)
    url = f'{SITE}/{path}'
    here = path.split('/')[0]
    cur = lambda k: ' aria-current="page"' if here == k else ''
    nav = ''.join(f'<a href="{u}"{cur(k)}>{t}</a>' for k, u, t in (('work', '/work/', 'Work'), ('services', '/services/', 'Services'), ('packages', '/packages', 'Packages'), ('about', '/about', 'About')))
    cta = '#start' if path in ('', 'contact') else '/contact'
    js = ''.join(f'<script src="/js/{s}.js?v={ver(f"js/{s}.js")}"></script>' for s in ('site', *scripts))
    f.write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{'index, follow' if index else 'noindex'}">
<link rel="icon" type="image/jpeg" href="/favicon.jpg">
<link rel="apple-touch-icon" href="/favicon.jpg">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Proview Studio">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/{share}">
{'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Proview Studio. We make businesses look their best.">' if share == 'img/share.jpg' else ''}
<meta name="twitter:card" content="summary_large_image">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-DY4F84XLV0"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-DY4F84XLV0');</script>
<link rel="stylesheet" href="/site.css?v={ver('site.css')}">{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav{' on keep' if solid else ''}"><div class="wrap"><a class="brand" href="/">Proview Studio</a><nav id="menu" aria-label="Main">{nav}</nav><a class="cta" href="{cta}">Start a project</a><button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menu"><i></i><i></i></button></div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap"><b>Proview Studio</b>
<nav class="cols" aria-label="Footer"><div><a href="/work/">Work</a><a href="/services/">Services</a><a href="/packages">Packages</a><a href="/about">About</a><a href="/contact">Contact</a></div><div><a href="/services/commercial-photography">Photography</a><a href="/services/websites">Websites</a><a href="/services/brand">Branding</a><a href="/services/custom-software">Custom software</a></div><div><a href="/industries/">Industries</a><a href="https://www.theinqpress.com">The INQ Press</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="/accessibility">Accessibility</a></div><div>{CALL.format("Call us")}<a href="mailto:{MAIL}">Email us</a><p>Bryan, Texas</p></div></nav></div></footer>
{js}
</body>
</html>
''')
    made.append((url, index))

def moved(old, new):
    f = R / f'{old}.html'
    f.write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>This page moved | Proview Studio</title>
<link rel="canonical" href="{SITE}{new}">
<meta http-equiv="refresh" content="0; url={new}">
</head>
<body><p>This page moved to <a href="{new}">{SITE}{new}</a>.</p></body>
</html>
''')

# ---------- building blocks a project or service page can use ----------
pic = lambda s, a='', z=HALF: f'<div class="pic">{img(s, a, sizes=z)}</div>'
def facts(items, cls='facts'):
    return f'<section class="wrap {cls}">' + ''.join(f'<div><h2>{e(a)}</h2><p>{e(b)}</p></div>' for a, b in items) + '</section>'
def film(x):
    return f'<figure class="film" data-src="{e(x["embed"])}" data-title="{e(x["title"])}"><div class="pic">{img(x["poster"], sizes=FULL)}<button class="play" type="button" aria-label="{e(x["button"])}: {e(x["title"])}">{TRI if x["button"] in ("Play", "Watch the film") else ""}{e(x["button"])}</button></div><figcaption>{e(x["title"])}</figcaption></figure>'
def films(b):
    n = len(b['items'])
    return f'<section class="wrap films{" one" if n == 1 else ""}">' + ''.join(map(film, b['items'])) + '</section>'
def board(b):
    def t(c, x, cap): return f'<div class="{c}" style="background:{x["background"]};color:{"#fff" if x.get("light") else "#1d1d1f"}">{img(x["image"], x.get("alt", ""))}<span>{e(cap)}</span></div>'
    pal = ''.join(f'<i style="background:{h};color:{"#fff" if l else "#1d1d1f"}">{e(n)}<br>{h}</i>' for n, h, l in b['colors'])
    ic = ''.join(img(b['icon'], w=w) for w in (120, 76, 48, 28))
    return f'<section class="wrap"><div class="board">{t("b1", b["logo"], "The logo")}{t("b2", b["mark"], "The mark")}{t("b2", b["second"], b["second"]["label"])}<div class="b3">{pal}</div><div class="b4" style="background:#f5f5f7">{ic}<span>Clear at every size</span></div><div class="b5" style="background:#f5f5f7">{img(b["in_use"]["image"], b["in_use"]["alt"])}<span>In use</span></div></div></section>'
def credit(b):
    t, u = b['link']
    return f'<p class="wrap credit">{e(b["text"])} <a href="{e(u)}">{e(t)}</a>{e(b.get("after", ""))}</p>'
def video(b):
    if not (R / b['file']).exists(): problems.append(f'Video not found: {b["file"]}'); return ''
    if not b.get('words'): problems.append(f'{b["file"]}: add "words", a short description for people who cannot see or hear it')
    told = f'<details class="told"><summary>What the video shows</summary><p>{e(b.get("words", ""))}</p></details>'
    return f'<section class="wrap watch"><div class="vid"><video src="/{b["file"]}" poster="/{b["poster"]}" preload="none" playsinline width="1920" height="1080" aria-label="{e(b["title"])}"></video><button type="button" data-play aria-label="Play {e(b["title"])}">{svg('<path d="M8 5l11 7-11 7z" fill="currentColor"/>')}<span>Watch the video</span></button></div>{told}</section>'
BLOCKS = {
    'statement': lambda b: f'<section class="wrap state"><p>{e(b["text"])}</p></section>',
    'full': lambda b: f'<section class="bleed">{img(b["image"], b["alt"], sizes=FULL)}</section>',
    'band': lambda b: f'<section class="band" style="background:{b["background"]}">{img(b["image"], b["alt"])}</section>',
    'pair': lambda b: '<section class="wrap pair">' + ''.join(pic(i, a) for i, a in b['items']) + '</section>',
    'facts': lambda b: facts(b['items']),
    'numbers': lambda b: '<section class="wrap nums">' + ''.join(f'<div><b>{e(n)}</b><p>{e(t)}</p></div>' for n, t in b['items']) + '</section>',
    'video': video, 'films': films, 'brand-board': board, 'credit': credit,
    'logos': lambda b: '<section class="logos">' + ''.join(f'<div style="background:{c}">{img(i, a)}</div>' for i, a, c in b['items']) + '</section>',
    'screen': lambda b: f'<section class="dark"><div class="wrap"><h2>{e(b["title"])}</h2><p class="lead">{e(b["text"])}</p><div class="screen">{img(b["image"], b["alt"])}</div></div></section>',
    'loyalty-card': lambda b: '<section class="dark"><div class="wrap try"><div><h2>Try it.</h2><p class="lead">Ring up a sale and the card stamps itself.</p><div class="shops" id="shops" role="group" aria-label="Sample shop"></div><button class="btn" type="button" id="sale">Ring up a sale</button></div><div class="pass" id="pass"></div></div></section>',
}
def blocks(items, where):
    out = ''
    for b in items:
        if b.get('type') not in BLOCKS:
            problems.append(f'{where}: unknown block "{b.get("type")}". Pick from: {", ".join(BLOCKS)}'); continue
        try: out += BLOCKS[b['type']](b)
        except KeyError as x: problems.append(f'{where}: the "{b["type"]}" block is missing {x}')
    return out
CTA = '<section class="cta-band"><div class="wrap"><h2>Tell us what you’re making.</h2><a class="btn" href="/contact">Start a project</a></div></section>'
BOOK = '<section class="book" id="start"><div class="wrap"><div class="pick"><div class="sheet" id="steps"><noscript><h2>Start a project</h2><p>' + CALL.format('Call us') + f' or email <a href="mailto:{MAIL}">{MAIL}</a>.</p></noscript></div><aside class="bag" id="bag" aria-label="Your project"></aside></div></div></section>'

# ---------- projects ----------
projects = []
for f in sorted((S / 'projects').glob('*.json')):
    if f.stem.startswith('_'): continue
    p = load(f'projects/{f.name}'); p['slug'] = f.stem
    miss = [k for k in ('name', 'line', 'tag', 'services', 'order', 'description', 'cover', 'cover_alt', 'opening', 'blocks') if k not in p]
    if miss: problems.append(f'projects/{f.name} is missing: {", ".join(miss)}'); continue
    bad = set(p['services']) - set(KINDS)
    if bad or not p['services']: problems.append(f'projects/{f.name}: services must be from {", ".join(KINDS)}')
    if p.get('draft'): continue
    projects.append(p)
projects.sort(key=lambda p: p['order'])
by = {p['slug']: p for p in projects}

def layout(ps):
    """A single half-width project left alone in a row becomes full width, so there is never a gap."""
    out, run = [], []
    def flush():
        if len(run) % 2: run[-1] = (run[-1][0], True)
        out.extend(run); run.clear()
    for p in ps:
        if p.get('size') == 'wide': flush(); out.append((p, True))
        else: run.append((p, False))
    flush(); return out
def card_art(p, z=HALF):
    """One clean picture for a card: a photo, a website on a laptop, or a logo on a color."""
    c = p.get('card', {'style': 'picture', 'image': p['cover']})
    if c['style'] == 'laptop': return f'<div class="pic onlap" style="background:{c["background"]}"><div class="lap">{img(c["image"], p["cover_alt"], sizes=z)}</div></div>'
    if c['style'] == 'logo': return f'<div class="pic mark" style="background:{c["background"]}">{img(c["image"], p["name"] + " logo")}</div>'
    if c['style'] == 'product': return f'<div class="pic cut" style="background:{c["background"]}">{img(c["image"], p["cover_alt"], sizes=z)}</div>'
    if c['style'] == 'whole': return f'<div class="pic whole" style="background:{c["background"]}">{img(c["image"], p["cover_alt"], sizes=z)}</div>'
    return pic(c['image'], p['cover_alt'], z)
def card(p, h="h2"):
    if p.get('gallery'):
        f = shots_in['food'][0]
        art, name, line, tag = pic(str(f.relative_to(R)), alt_of(f), THIRD), 'Photography', GAL['line'], f'{total} photos'
    else: art, name, line, tag = card_art(p, THIRD), p['name'], p['line'], p['tag']
    return f'<a data-kind="{" ".join(p["services"])}" href="/work/{p["slug"]}">{art}<{h}>{e(name)}</{h}><p>{e(line)}</p><small>{e(tag)}</small></a>'
def tile(p, wide, home=False):
    if p.get('gallery'): return photo_tile()
    if p.get('tiles') and wide:
        art = '<div class="pic sys">' + ''.join(f'<div style="background:{t["background"]}">{img(t["image"], t["alt"], "scr" if t.get("screen") else "")}</div>' for t in p['tiles']) + '</div>'
    elif not wide: art = card_art(p)
    elif p.get('card', {}).get('style') == 'product': art = card_art(p, FULL)
    else: art = pic(p['cover'], p['cover_alt'], '(max-width:860px) 100vw, 95vw')
    if p.get('cover_focus'): art = art.replace('<img', f'<img style="object-position:{e(p["cover_focus"])}"', 1)
    line, src = (p['home_line'], f'<small>{e(p["home_source"])}</small>') if home and p.get('home_line') else (p['line'], '')
    return f'<a{" class=wide" if wide else ""} data-kind="{" ".join(p["services"])}" data-size="{p.get("size", "half")}" href="/work/{p["slug"]}">{art}<div class="meta"><div><h3>{e(p["name"])}</h3><p>{e(line)}{src}</p></div><span>{e(p["tag"])}</span></div></a>'
# ---------- photo gallery: every .jpg in img/photos/<group>/ shows up, in name order ----------
GAL = load('gallery.json')
shots_in = {k: sorted((R / 'img/photos' / k).glob('*.jpg')) for k, _ in GAL['groups']}
total = sum(map(len, shots_in.values()))
def alt_of(f): return re.sub(r'^\d+[a-z]?-', '', f.stem).replace('-', ' ').capitalize()
def rows(fs, want=3.0):
    """Split photos into rows of about the same height, keeping their order and never cropping."""
    a = [(lambda s: s[0] / s[1])(size(f)) for f in fs]; best = [(0, 0)]
    for j in range(1, len(a) + 1):
        best.append(min((best[i][0] + (sum(a[i:j]) - want) ** 2, i) for i in range(max(0, j - 6), j)))
    cut, j = [], len(a)
    while j: cut.append((best[j][1], j)); j = best[j][1]
    return [list(zip(fs[i:j], a[i:j])) for i, j in reversed(cut)]
def gallery(k, fs=None, link=False, want=3.0):
    fs = fs or shots_in[k]
    out = ''; tall = [f for f in fs if (lambda s: s[0] / s[1])(size(f)) <= 1.2]
    solo = tall[-1] if len(tall) % 2 else None  # on phones, a vertical photo with no partner fills the row
    for row in rows(fs, want):
        s = sum(x for _, x in row)
        out += '<div class="grow">'
        for f, x in row:
            c = 'shot' + (' land' if x > 1.2 else ' solo' if f == solo else ''); st = f'style="flex:{x:.4f} 1 0;aspect-ratio:{x:.4f}"'
            im = img(str(f.relative_to(R)), alt_of(f), sizes=f'(max-width:860px) {100 if x > 1.2 else 50}vw, {x / s * 95:.0f}vw')
            out += f'<a class="{c}" {st} href="/work/photography?show={f.parent.name}">{im}</a>' if link else f'<button type="button" class="{c}" {st} aria-label="Open photo: {e(alt_of(f))}">{im}</button>'
        out += '</div>'
    return out
def photo_tile():
    pick = [next(f for f in shots_in[g.split('/')[0]] if f.stem.startswith(g.split('/')[1])) for g in GAL['tile']]
    art = '<div class="pic sys">' + ''.join(f'<div>{img(str(f.relative_to(R)), alt_of(f), "fill", HALF)}</div>' for f in pick) + '</div>'
    return f'<a class=wide data-kind="photo" data-size="wide" href="/work/photography">{art}<div class="meta"><div><h3>Photography</h3><p>{e(GAL["line"])}</p></div><span>{total} photos</span></div></a>'
if total: projects.append({'slug': 'photography', 'order': GAL['order'], 'home': True, 'size': 'wide', 'gallery': True, 'services': ['photo']}); projects.sort(key=lambda p: p['order'])
real = [p for p in projects if not p.get('gallery')]
grid = lambda ps, home=False: '<div class="proj">' + ''.join(tile(p, w, home) for p, w in layout(ps)) + '</div>'

if total:
    tabs = [(k, n) for k, n in GAL['groups'] if shots_in[k]]
    page('work/photography', 'Photography | Proview Studio', GAL['description'],
         f'<section class="top wrap">{"<a class=crumb href=/work/>Work</a>"}<h1 class="mid">{e(GAL["title"])}</h1><p class="lead">{e(GAL["line"])}</p><div class="filter" role="group" aria-label="Show"><button type="button" data-f="" aria-pressed="true">All</button>'
         + ''.join(f'<button type="button" data-f="{k}" aria-pressed="false">{e(n)}</button>' for k, n in tabs) + '</div></section>'
         + ''.join(f'<section class="wrap shots" id="{k}"><h2>{e(n)}.</h2>{gallery(k)}</section>' for k, n in tabs)
         + '<dialog class="box" id="box" aria-label="Photo"><img id="boximg" src="data:," alt=""><p id="boxcap" aria-live="polite"></p><button type="button" class="bx" data-m="close" aria-label="Close">' + svg('<path d="M6 6l12 12M18 6L6 18"/>') + '</button><button type="button" class="bp" data-m="-1" aria-label="Previous photo">' + svg('<path d="M19 12H5M11 6l-6 6 6 6"/>') + '</button><button type="button" class="bn" data-m="1" aria-label="Next photo">' + NX + '</button></dialog>'
         + '<section class="cta-band"><div class="wrap"><h2>Need photos like these?</h2><a class="btn" href="/contact?service=photo">Start a project</a></div></section>',
         solid=True, scripts=('gallery',), share=str(shots_in[tabs[0][0]][0].relative_to(R)))
for i, p in enumerate(real):
    o = p['opening']; q = real[(i + 1) % len(real)]
    links = ''.join(f'<a href="{e(u)}">{e(t)}</a>' for t, u in p.get('links', []))
    copy = f'<div class="ctitle"><h1>{e(p["name"])}</h1><p>{e(p["line"])}</p><div class="cl"><span>{e(p["tag"])}</span>{links}</div></div>'
    if o['style'] == 'photo': h = f'<section class="case photo">{img(o["image"], cls="cover", sizes=FULL, eager=True)}{copy}</section>'
    elif o['style'] == 'product': h = f'<section class="case color" style="background:{o["background"]}">{img(o["image"], p["cover_alt"], cls="art prod", eager=True)}{copy}</section>'
    elif o['style'] == 'logo': h = f'<section class="case color" style="background:{o["background"]}">{img(o["image"], cls="art", eager=True)}{copy}</section>'
    else: h = f'<section class="case device" style="background:{o["background"]}">{copy}{img(o["image"], eager=True)}</section>'
    nxt = f'<section class="next"><div class="wrap"><a class="big" href="/work/{q["slug"]}"><span>Next project</span><b>{e(q["name"])} {NX}</b></a><a class="go" href="/work/">See all work</a></div></section>'
    page('work/' + p['slug'], f'{p["name"]} | Proview Studio', p['description'], h + blocks(p['blocks'], f'projects/{p["slug"]}.json') + nxt + CTA,
         scripts=('pass',) if any(b.get('type') == 'loyalty-card' for b in p['blocks']) else (), share=p['cover'])
    for old in p.get('old_addresses', []): moved('work/' + old, '/work/' + p['slug'])
gap = -len(projects) % 3  # empty spots in the last row of three
nextup = f'<div class="nextup" style="grid-column:span {gap}"><h2>Your project could be next.</h2><a class="btn" href="/contact">Start a project</a></div>' if gap else ''
filters = '<div class="filter" role="group" aria-label="Show">' + ''.join(f'<button type="button" data-f="{k}" aria-pressed="{str(not k).lower()}">{t}</button>' for k, t in (('', 'All'), *KINDS.items())) + '</div>'
page('work/', 'Work | Proview Studio', 'Selected photography, websites, and branding by Proview Studio.',
     f'<section class="top wrap small"><h1>Our work.</h1>{filters}</section><section class="wrap"><div class="cards">{"".join(map(card, projects))}{nextup}</div><p class="credit" id="count" role="status"></p></section>' + CTA, solid=True, scripts=('work',))

# ---------- monthly photo packages (words and prices in packages.json) ----------
PK = load('packages.json')
PLANS = f'<section class="wrap"><div class="press plansband"><div><h2>Photos every month.</h2><p>Monthly photo plans for local businesses start at {e(PK["plans"][0]["price"])} a month.</p></div><a class="btn" href="/packages">See the packages</a></div></section>'

# ---------- services ----------
services = load('services.json'); sv = {s['slug']: s for s in services}
MAIN = [('photo', 'commercial-photography', 'Photography', 'photography'), ('web', 'websites', 'Websites', 'a website'), ('brand', 'brand', 'Branding', 'branding')]
short = {'websites': 'Websites', 'brand': 'Branding'}
def crumb(u, t): return f'<a class="crumb" href="{u}">{t}</a>'
for s in services:
    rel = [by[x] for x in s['projects'] if x in by]
    others = ''.join(f'<li><a href="/services/{o["slug"]}">{e(short.get(o["slug"], o["name"]))}{NX}</a></li>' for o in services if o is not s)
    b = f'<section class="top wrap">{crumb("/services/", "Services")}<h1 class="mid">{e(s["name"])}.</h1><p class="lead">{e(s["line"])}</p><div class="more"><a class="btn" href="/contact?service={s["form"]}">Start a project</a></div></section>'
    b += blocks(s['blocks'], f'services.json, {s["slug"]}') + facts(s['facts'])
    b += f'<section class="wrap"><div class="price"><div><p>Projects start around</p><strong>{e(s["price"])}</strong><p>{e(s["price_for"])}</p></div><div><p>That is a ballpark. Every project is different, so tell us about yours and we will send you a quote.</p><a class="btn" href="/contact?service={s["form"]}">Get a quote</a></div></div></section>'
    if s['slug'] == 'commercial-photography': b += PLANS
    if s['slug'] in ('commercial-photography', 'portraits') and total:
        g = 'portraits' if s['slug'] == 'portraits' else 'food'
        b += f'<section class="wrap shots"><h2>From the gallery.</h2>{gallery(g, link=True) if g == "portraits" else gallery(g, shots_in[g][:3], True)}<a class="go" href="/work/photography">See all {total} photos</a></section>'
    if rel: b += f'<section class="wrap rel"><h2>See it in use.</h2>{grid([{**p, "size": "half"} for p in rel])}</section>'
    if s.get('questions'): b += '<section class="wrap rel"><h2>Questions.</h2><div class="faq">' + ''.join(f'<details><summary>{e(q)}<i></i></summary><p>{e(a)}</p></details>' for q, a in s['questions']) + '</div></section>'
    b += f'<section class="wrap also"><h2>More services.</h2><ul>{others}</ul></section>' + CTA
    page('services/' + s['slug'], s['title'], s['description'], b, solid=True)
PICS = {'photo': pic('img/photos/food/01-chef-plating-a-dish-on-wood.jpg', 'Chef plating a dish on wood', THIRD),
        'web': pic('img/work/dardanos.jpg', 'Dardano’s Shoes store on a laptop', THIRD),
        'brand': pic('img/work/solrise-branding.webp', 'Solrise branding on a letterhead, notebook, cards, and app icon', THIRD)}
# small picture beside each other service
THUMB = {'aerial': 'img/hero-2.jpg', 'video': 'img/work/poolside-adventures/01-tower-in-pool.jpg', 'portraits': 'img/photos/portraits/01-professional-portrait-in-an-office.jpg',
         '3d-scenes': 'img/work/lennar-centennial-heights/04-rows-and-common-area.jpg', '360-tours': 'img/photos/property/10-white-kitchen-open-to-a-living-room.jpg',
         'construction-documentation': 'img/card-property.jpg', 'custom-software': 'img/work/marcavo-screens.webp', 'digital-products': 'img/work/solrise-hero.jpg', 'print': 'img/inq-logo-white.png'}
hub = ''
for k, slug, name, start in MAIN:
    s = sv[slug]
    hub += f'<section class="serv" id="{k}"><a href="/services/{slug}" tabindex="-1" aria-hidden="true">{PICS[k]}</a><h2>{name}</h2><p>{e(s["line"])}</p><p class="from">From around {e(s["price"])}</p><div class="more"><a class="btn" href="/contact?service={k}">Get a quote</a><a class="go" href="/services/{slug}" aria-label="Learn more about {name.lower()}">Learn more</a></div></section>'
rest = ''
for s in services:
    if s['slug'] in {m[1] for m in MAIN}: continue
    if s['slug'] not in THUMB: problems.append(f'build.py: add a small picture for {s["slug"]} to THUMB'); continue
    rest += f'<li><a href="/services/{s["slug"]}"><div class="pic{" dk" if s["slug"] == "print" else ""}">{img(THUMB[s["slug"]], sizes="112px")}</div><div><h3>{e(s["name"])}</h3><p>{e(s["line"])}</p></div></a></li>'
# The INQ Press banner, shown on Services and About.
PRESS = f'<section class="wrap"><div class="press">{img("img/inq-logo-white.png", "The INQ Press")}<div><h2>Need it printed?</h2><p>Shirts, hats, signs, and prints come from our sister shop.</p></div><a class="btn" href="https://www.theinqpress.com">Visit The INQ Press</a></div></section>'
# Repass Connect, our own product. Price comes from repassconnect.com/pricing: change it here when it changes there.
REPASS = f'<section class="wrap"><div class="press repass"><div><h2>Bring your customers back.</h2><p>Repass Connect is our digital loyalty card. It lives in your customer’s phone, so there’s nothing to stamp or lose.</p><p>First month free, then from $24.99 a month per location.</p><a class="btn" href="https://repassconnect.com">See Repass Connect</a></div>{img("img/work/repass-cards.webp", "Loyalty cards for a coffee shop, a gym, and a flower shop, one of them on a phone")}</div></section>'
page('services/', 'Services | Proview Studio', 'Photography, websites, and branding from one team, plus video, aerial, 3D, and custom software.',
     f'<section class="top wrap small"><h1>What we do.</h1></section><div class="wrap three">{hub}</div><section class="wrap extra"><h2>We also do</h2><ul>{rest}</ul></section>' + PLANS + REPASS + PRESS + CTA, solid=True)
moved('services/site-documentation', '/services/construction-documentation')

# ---------- industries ----------
ind = load('industries.json')
for d in ind:
    others = ''.join(f'<li><a href="/industries/{o["slug"]}">{e(o["name"])}{NX}</a></li>' for o in ind if o is not d)
    page('industries/' + d['slug'], d['title'], d['description'],
         f'<section class="top wrap">{crumb("/industries/", "Industries")}<h1 class="mid">{e(d["name"])}.</h1><p class="lead">{e(d["line"])}</p><div class="more"><a class="btn" href="/contact">Start a project</a><a class="go" href="/work/">See the work</a></div></section>'
         + BLOCKS['full']({'image': d['image'], 'alt': d['alt']}) + facts(d['facts']) + (PLANS if d['slug'] == 'retail' else '') + f'<section class="wrap also"><h2>More industries.</h2><ul>{others}</ul></section>' + CTA, solid=True, share=d['image'])
page('industries/', 'Industries | Proview Studio', 'Photography, websites, and branding for six kinds of business.',
     '<section class="top wrap"><h1>Industries.</h1><p class="lead">Six kinds of business we can help.</p></section><section class="wrap"><div class="proj">'
     + ''.join(f'<a href="/industries/{d["slug"]}">{pic(d["image"], d["alt"])}<div class="meta"><div><h2>{e(d["name"])}</h2><p>{e(d["line"])}</p></div></div></a>' for d in ind) + '</div></section>' + CTA, solid=True)

# ---------- packages ----------
def plan_card(p):
    inc = ''.join(f'<li>{e(x)}</li>' for x in p['includes'])
    tag = '<p class="tag">Our pick</p>' if p.get('pick') else ''
    return f'<div class="plan{" pick" if p.get("pick") else ""}">{tag}<h2>{e(p["name"])}</h2><p class="amt"><strong>{e(p["price"])}</strong> {e(p["per"])}</p><p>{e(p["for"])}</p><ul>{inc}</ul><a class="btn" href="/contact?plan={p["key"]}" aria-label="Book the {e(p["name"])} plan">Book this plan</a></div>'
ev = PK['event']
ex = ''.join(f'<li><a href="{e(u)}"><div><h3>{e(n)}</h3><p>{e(l)}</p></div>{NX}</a></li>' if u else f'<li><div><div><h3>{e(n)}</h3><p>{e(l)}</p></div></div></li>' for n, l, u in PK['extras'])
page('packages', PK['title'], PK['description'],
     f'<section class="top wrap"><h1 class="mid">{e(PK["headline"])}</h1><p class="lead">{e(PK["line"])}</p></section>'
     + '<section class="wrap"><div class="plans">' + ''.join(map(plan_card, PK['plans'])) + f'</div><p class="credit">{e(PK["all"])}</p></section>'
     + f'<section class="wrap"><div class="price"><div><p>{e(ev["name"])}</p><strong>{e(ev["price"])}</strong><p>{e(ev["line"])}</p></div><div><ul class="inc">' + ''.join(f'<li>{e(x)}</li>' for x in ev['includes']) + '</ul><a class="btn" href="/contact?plan=event">Book an event</a></div></div></section>'
     + f'<section class="wrap also addons"><h2>Add to any plan.</h2><ul>{ex}</ul></section>'
     + '<section class="wrap rel"><h2>Questions.</h2><div class="faq">' + ''.join(f'<details><summary>{e(q)}<i></i></summary><p>{e(a)}</p></details>' for q, a in PK['questions']) + '</div></section>'
     + CTA, solid=True, share='img/photos/food/01-chef-plating-a-dish-on-wood.jpg')

# ---------- about, contact, legal, 404 ----------
team = load('team.json')
people = '<section class="wrap rel"><h2>The team.</h2><div class="team">' + ''.join(f'<div>{pic(t["photo"], t["name"])}<h3>{e(t["name"])}</h3><p>{e(t["role"])}</p></div>' for t in team) + '</div></section>' if team else ''
BRING = [('photo', pic('img/photos/food/02-salmon-plated-with-a-glass-of-wine.jpg', 'Salmon plated with a glass of wine', THIRD), 'Photographers', 'Food, people, and property.'),
         ('design', card_art(by['solrise'], THIRD), 'Designers', 'Logos, websites, print, and apps.'),
         ('air', pic('img/hero-2.jpg', 'Golf course and clubhouse from the air', THIRD), 'FAA certified', 'Licensed to fly, airspace cleared first.')]
page('about', 'About | Proview Studio', 'Proview Studio is a photography, web, and branding team based in Bryan, Texas, working across the state.',
     f'<section class="top wrap small"><h1>We’re Proview.</h1></section><section class="wrap story">{pic("img/photos/business/05-busy-restaurant-dining-room.jpg", "Busy restaurant dining room", HALF)}<div><h2>One team for the whole picture.</h2><p>We started in 2017 so businesses could get their photos, website, and branding in one place.</p><p>We photograph it, design it, and build it, so everything matches.</p><div class="more"><a class="btn" href="/contact">Start a project</a><a class="go" href="/work/">See the work</a></div></div></section>'
     + '<section class="wrap bring"><h2>What we bring.</h2><div class="three">' + ''.join(f'<div class="serv">{a}<h3>{n}</h3><p>{l}</p></div>' for _, a, n, l in BRING) + '</div></section>'
     + people + '<section class="wrap where"><div><h2>Based in Bryan, Texas.</h2><p>We also work in these cities.</p></div><ul>' + ''.join(f'<li>{c}</li>' for c in CITIES) + '</ul></section>'
     + PRESS + CTA, solid=True)
LD = '\n<script type="application/ld+json">\n' + json.dumps(load('business.json'), indent=1, ensure_ascii=False) + '\n</script>'
page('contact', 'Contact | Proview Studio', 'Start a project with Proview Studio. Same business day reply.',
     f'<section class="top wrap slim"><h1 class="mid">Let’s talk.</h1><p class="lead">{CALL.format("Call us")}</p></section>' + BOOK, solid=True, scripts=('book',), ld=LD)
page('privacy', 'Privacy policy | Proview Studio', 'What Proview Studio collects through this website, how it is used, and your choices.', (S / 'pages/privacy.html').read_text(), solid=True)
page('terms', 'Terms of use | Proview Studio', 'The terms for using the Proview Studio website.', (S / 'pages/terms.html').read_text(), solid=True)
page('accessibility', 'Accessibility | Proview Studio', 'How Proview Studio makes its website and client work easier for everyone to use.', (S / 'pages/accessibility.html').read_text(), solid=True)
# the business card's QR code opens this page. Never rename or remove it.
page('404', 'Page not found | Proview Studio', 'That page is not here.', '<section class="top wrap lost"><h1 class="mid">That page moved.</h1><p class="lead">Try one of these instead.</p><div class="more"><a class="btn" href="/">Home</a><a class="go" href="/work/">See the work</a><a class="go" href="/services/">Services</a></div></section>', solid=True, index=False)
moved('work/peelr', '/work/')

# ---------- home ----------
H = load('home.json'); slides = ''
for i, s in enumerate(H['slides']):
    on = ' on' if not i else ''
    if s.get('project', 'solrise') not in by: problems.append(f'home.json: no project called {s["project"]}')
    if 'product' in s: slides += f'<div class="slide {s["shape"]}{on}" data-name="{e(s["label"])}" style="background:{s["background"]}">{img(s["product"], cls="m", eager=True)}</div>'
    else: slides += f'<div class="slide photo{on}" data-name="{e(s["label"])}">{img(s["image"], sizes=FULL, eager=not i).replace("<img", "<img style=\"object-position:" + s.get("focus", "50% 50%") + "\"", 1)}</div>'
# different pictures from the project cards above them, so nothing shows twice
OFFER = {'photo': pic('img/photos/food/04-restaurant-dining-room-with-hanging-lights.jpg', 'Restaurant dining room with hanging lights', THIRD),
         'web': card_art(by['thoroughgene-massage'], THIRD),
         'brand': pic('img/work/solrise-branding.webp', 'Solrise branding on a letterhead, notebook, cards, and app icon', THIRD)}
offer = ''.join(f'<div class="serv"><a href="/services/{slug}" tabindex="-1" aria-hidden="true">{OFFER[k]}</a><h3>{name}</h3><p>{e(sv[slug]["line"])}</p><div class="more"><button class="btn" type="button" data-start="{k}">Get a quote</button><a class="go" href="/services/{slug}" aria-label="Learn more about {name.lower()}">Learn more</a></div></div>' for k, slug, name, _ in MAIN)
# The page the business card QR code opens. Never rename or remove it.
hi = ''.join(f'<li><a href="/services/{slug}">{re.sub(chr(32) + 'alt="[^"]*"', ' alt=""', OFFER[k])}<span><b>{name}</b><small>{e(sv[slug]["line"])}</small></span></a></li>' for k, slug, name, _ in MAIN)
page('hi', 'Hi from Proview Studio', 'Nice to meet you. Save our contact, see the work, or start a project.', (S / 'pages/hi.html').read_text().replace('{{services}}', hi), solid=True, index=False)
quotes = load('quotes.json')
quote = ''.join(f'<section class="quote"><div class="wrap"><p>“{e(q["words"])}”</p><small>{e(q["name"])}, {e(q["business"])}</small></div></section>' for q in quotes[:1])
page('', 'Proview Studio | Photography, websites, and branding', 'Photography, websites, and branding for businesses in Bryan, College Station, and across Texas.',
     f'''<section class="hero" aria-label="Our work">{slides}
<div class="say"><div class="wrap"><h1>{e(H["headline"])}</h1><p class="sub">{e(H["line"])}</p><div class="ctrl"><a class="btn" href="#start">Start a project</a><a href="#work">See the work</a><span class="now" id="now"></span><div class="pair"><button type="button" id="hold" aria-label="Pause slideshow"></button><button type="button" id="next" aria-label="Next project">{NX}</button></div></div></div></div></section>
<section class="work" id="work"><div class="wrap"><div class="head"><h2>Our work.</h2><a href="/work/">See all projects</a></div><div class="cards">{"".join(card(p, "h3") for p in projects if p.get("home"))}</div></div></section>
<section class="work" id="services"><div class="wrap"><div class="head"><h2>What we do.</h2><a href="/services/">All services</a></div><div class="three">{offer}</div></div></section>
{quote}<section class="we{"" if quote else " solo"}" id="about"><div class="wrap"><h2>We’re Proview.</h2><div><p>We photograph it, design it, and build it. One team, from the first photo to the finished website.</p><p>We’re based in Bryan and work in College Station, Houston, Austin, San Antonio, Waco, and Dallas.</p><a class="go" href="/about">About us</a></div></div></section>
{BOOK}''', scripts=('home', 'book'), ld=LD)

# ---------- sitemap and checks ----------
(R / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc></url>\n' for u, i in made if i) + '</urlset>\n')
addr = {u.removeprefix(SITE) for u, _ in made}
for f in [*R.glob('*.html'), *(x for d in ('work', 'services', 'industries') for x in (R / d).glob('*.html'))]:
    t = f.read_text(); n = f.relative_to(R)
    if '\u2014' in t: problems.append(f'{n} has a long dash in the copy')
    for u in set(re.findall(r'href="(/[^"?#]*)', t)):
        if u not in addr and not (R / u.lstrip('/')).is_file() and u != '/favicon.jpg': problems.append(f'{n} links to {u}, which does not exist')
print(f'Built {len(made)} pages, {len(real)} projects, {total} photos.')
for x in dict.fromkeys(problems): print(' -', x)
if [x for x in problems if not x.startswith('NOTE')]: sys.exit('Fix these before publishing.')

if '--preview' in sys.argv:
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    class Clean(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=str(R), **k)
        def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
        def log_message(self, *a): pass
        def translate_path(self, p):
            f = Path(super().translate_path(p)); h = Path(str(f) + '.html')
            return str(h if not p.split('?')[0].endswith('/') and not f.is_file() and h.is_file() else f)
    print('Preview: http://localhost:8797  (Control C to stop)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8797), Clean).serve_forever()
