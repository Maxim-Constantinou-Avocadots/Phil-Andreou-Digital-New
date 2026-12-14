# Shared layout, helpers and image pipeline for the Phil-Andreou static site.
import os, posixpath, json, html
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('SITE_OUT', os.path.join(ROOT, '..', 'public'))
# Original photo folders. Optional: without them the build reuses the WebP files already in public/assets/img.
B = os.environ.get('BRAND_MEDIA', '/home/claude/brand/media') + '/'
S6 = os.environ.get('SITE_IMG', '/home/claude/site6/img') + '/'
_DIMS = json.load(open(os.path.join(ROOT, 'image-dims.json')))

# key -> source file. Every photo is the client's own job photography.
SRC = {
 'hero-facade': B+'image35.jpg', 'facility': S6+'facility.jpg',
 't-signs': S6+'t-signs.jpg', 't-vehicles': S6+'t-vehicles.jpg', 't-construction': S6+'t-construction.jpg',
 't-retail': S6+'t-retail.jpg', 't-events': S6+'t-events.jpg', 't-interiors': S6+'t-interiors.jpg',
 'hoarding-w': S6+'hoarding-w.jpg', 'truck': B+'image34.jpeg', 'stand2': B+'image60.jpg', 'floralink': B+'image64.jpg',
 'van': B+'image32.jpg', 'hoarding': B+'image56.jpeg', 'hoarding-big': B+'image58.JPG', 'sales-suite': B+'image57.jpg',
 'seafront-mesh': B+'image59.JPG', 'event-building': B+'image26.jpg', 'event-flags': B+'image27.jpg',
 'rollup': B+'image28.jpeg', 'shelf-units': B+'image29.jpeg', 'totem': B+'image31.jpg', 'bus': B+'image33.jpeg',
 'frosted': B+'image36.jpeg', 'lightboxes': B+'image40.jpg', 'stand-kit': B+'image41.jpeg', 'acrylic-shelves': B+'image43.jpeg',
 'office-sign': B+'image44.jpg', 'acrylic-boxes': B+'image45.jpeg', 'event-hall': B+'image47.jpg', 'cutout': B+'image48.jpeg',
 'bottle': B+'image49.jpeg', 'kiosk': B+'image50.JPG', 'display-unit': B+'image51.jpg', 'photo-frame': B+'image52.jpg',
 'aisle': B+'image53.jpg', 'shelf-wobblers': B+'image55.jpeg', 'expo-telecom': B+'image61.jpeg', 'expo-hall': B+'image62.JPG',
 'letters-3d': B+'image63.jpeg', 'cnc': S6+'cnc.jpg',
}
WIDTHS = (640, 1280, 1920)
_dims = {}

def build_images():
    d = os.path.join(OUT, 'assets', 'img'); os.makedirs(d, exist_ok=True)
    for k, src in SRC.items():
        if not os.path.exists(src): continue
        im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        w, h = im.size; _dims[k] = (w, h)
        tws = [tw for tw in WIDTHS if tw <= w] + [tw for tw in WIDTHS if tw > w][:1]
        for tw in tws:
            tw2 = min(tw, w)
            p = os.path.join(d, f'{k}-{tw}.webp')
            if not os.path.exists(p):
                im.resize((tw2, round(h * tw2 / w)), Image.LANCZOS).save(p, 'WEBP', quality=74, method=6)
    for f in ('logo.png', 'logo-w.png'):
        if not os.path.exists(S6 + f): continue
        im = Image.open(S6 + f); im.save(os.path.join(d, f.replace('.png', '.webp')), 'WEBP', quality=90, method=6)

def dims(k):
    if k not in _dims and k in _DIMS: _dims[k] = tuple(_DIMS[k])
    if k not in _dims:
        im = ImageOps.exif_transpose(Image.open(SRC[k])); _dims[k] = im.size
    return _dims[k]

class Page:
    """Current page context: language, output path and helpers for links and text."""
    def __init__(self, lang, path):
        self.lang, self.path = lang, path      # path like 'services/acrylic.html'
        self.file = path if lang == 'en' else 'el/' + path
    def x(self, en, el):
        return en if self.lang == 'en' else el
    def u(self, target, lang=None):
        lang = lang or self.lang
        t = target if lang == 'en' else 'el/' + target
        r = posixpath.relpath(t, posixpath.dirname(self.file) or '.')
        return r
    def a(self, rel):  # asset path
        return posixpath.relpath('assets/' + rel, posixpath.dirname(self.file) or '.')
    def img(self, k, alt, sizes='100vw', cls='', eager=False, style=''):
        w, h = dims(k)
        ws = [tw for tw in WIDTHS if tw <= w] or [WIDTHS[0]]
        if w > ws[-1] and ws[-1] != WIDTHS[-1]:
            nxt = [tw for tw in WIDTHS if tw > ws[-1]]
            if nxt and os.path.exists(os.path.join(OUT, 'assets/img', f'{k}-{nxt[0]}.webp')): ws.append(nxt[0])
        srcset = ', '.join(f"{self.a(f'img/{k}-{tw}.webp')} {min(tw, w)}w" for tw in ws)
        mid = ws[min(1, len(ws) - 1)]
        ld = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
        c = f' class="{cls}"' if cls else ''
        st = f' style="{style}"' if style else ''
        return (f'<img src="{self.a(f"img/{k}-{mid}.webp")}" srcset="{srcset}" sizes="{sizes}" '
                f'width="{w}" height="{h}" alt="{html.escape(alt)}" {ld}{c}{st}>')

E = html.escape
ICON = lambda i, cls='ic': f'<svg class="{cls}"><use href="#i-{i}"/></svg>'

def btn(href, label, kind='r', icon='corner', after=False, extra=''):
    bi = f'<span class="bi"{" style=\"margin:0 0 0 3px\"" if after else ""}>{ICON(icon)}</span>'
    bt = f'<span class="bt">{label}</span>'
    return f'<a class="btn btn-{kind}" href="{href}"{extra}>{bt+bi if after else bi+bt}</a>'

SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
 <symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></symbol>
 <symbol id="i-arrow-l" viewBox="0 0 24 24"><path d="m12 19-7-7 7-7"/><path d="M19 12H5"/></symbol>
 <symbol id="i-corner" viewBox="0 0 24 24"><path d="m15 10 5 5-5 5"/><path d="M4 4v7a4 4 0 0 0 4 4h12"/></symbol>
 <symbol id="i-chat" viewBox="0 0 24 24"><path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/></symbol>
 <symbol id="i-phone" viewBox="0 0 24 24"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.920z"/></symbol>
 <symbol id="i-plus" viewBox="0 0 24 24"><path d="M5 12h14"/><path d="M12 5v14"/></symbol>
 <symbol id="i-menu" viewBox="0 0 24 24"><line x1="4" x2="20" y1="9" y2="9"/><line x1="4" x2="20" y1="15" y2="15"/></symbol>
 <symbol id="i-upload" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" x2="12" y1="3" y2="15"/></symbol>
 <symbol id="i-ur" viewBox="0 0 24 24"><path d="M7 7h10v10"/><path d="M7 17 17 7"/></symbol>
 <symbol id="i-up" viewBox="0 0 24 24"><path d="m5 12 7-7 7 7"/><path d="M12 19V5"/></symbol>
 <symbol id="i-mail" viewBox="0 0 24 24"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></symbol>
 <symbol id="i-pin" viewBox="0 0 24 24"><path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/></symbol>
 <symbol id="i-star" viewBox="0 0 24 24"><path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.123 2.123 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.123 2.123 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.122 2.122 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.122 2.122 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.122 2.122 0 0 0 1.597-1.16z"/></symbol>
 <symbol id="i-check" viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></symbol>
 <symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></symbol>
 <symbol id="i-down" viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></symbol>
</svg>'''

GOOGLE_G = '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.570-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.090-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>'

TEL = '+357 25 865 000'; TELH = 'tel:+35725865000'; MAIL = 'info@phil-andreou.com'
# DRAFT, confirm with client: WhatsApp number and reply time promise
WA = '35725865000'
def WAH(p, svc=''):
    from urllib.parse import quote
    t = p.x('Hi, I would like a quote' + (f' for {svc}' if svc else '') + '.', 'Γεια σας, θα ήθελα μια προσφορά' + (f' για {svc}' if svc else '') + '.')
    return f'https://wa.me/{WA}?text={quote(t)}'
def NOTE(p, cls=''):
    return f'<p class="qn{(" "+cls) if cls else ""}">{p.x("Free quote, no obligation. We reply within one working day.","Δωρεάν προσφορά, χωρίς δέσμευση. Απαντάμε μέσα σε μία εργάσιμη ημέρα.")}</p>'
def CALL(p):
    return p.x('Call 25 865 000', 'Καλέστε 25 865 000')
MAPS = 'https://www.google.com/maps/search/?api=1&amp;query=Phil.+Andreou+Digital+Printing+Services+Ltd+Limassol'

def services_menu(p):
    from content import SERVICES
    return [(s['slug'], p.x(*s['name']), p.x(*s['short']), s['img']) for s in SERVICES]

ON = ' class="on"'

def header(p, active):
    x = p.x
    sv = services_menu(p)
    rows = ''.join(f'<a href="{p.u("services/"+sl+".html")}" data-i="{i}"{ON if i==0 else ""}><span class="t">{n}</span><span class="s">{sh}</span></a>' for i,(sl, n, sh, im) in enumerate(sv))
    pv = ''.join(f'<div class="dd-im{" on" if i==0 else ""}">{p.img(im, "", "(max-width:1480px) 36vw, 520px")}</div>' for i,(sl, n, sh, im) in enumerate(sv))
    dd = (f'<div class="wrap dd-g"><div class="dd-l"><p class="label">{x("Services","Υπηρεσίες")}</p>'
          f'<p class="dd-in">{x("Four specialist services, one team from file to fitting.","Τέσσερις εξειδικευμένες υπηρεσίες, μία ομάδα από το αρχείο μέχρι την τοποθέτηση.")}</p>'
          f'<a class="dd-all" href="{p.u("services.html")}">{x("All services","Όλες οι υπηρεσίες")}</a></div>'
          f'<div class="dd-list">{rows}</div><div class="dd-v">{pv}</div></div>')
    def L(key, href, label):
        return f'<a href="{href}"{" class=\"on\" aria-current=\"page\"" if key == active else ""}>{label}</a>'
    other = 'el' if p.lang == 'en' else 'en'
    lang = (f'<div class="lang" role="group" aria-label="{x("Language","Γλώσσα")}">'
            f'<a href="{p.u(p.path,"en")}" hreflang="en" lang="en"{" class=\"on\" aria-current=\"true\"" if p.lang=="en" else ""}>EN</a>'
            f'<span aria-hidden="true">/</span><a href="{p.u(p.path,"el")}" hreflang="el" lang="el"{" class=\"on\" aria-current=\"true\"" if p.lang=="el" else ""}>ΕΛ</a></div>')
    drawer_sv = ''.join(f'<a href="{p.u("services/"+sl+".html")}">{n}</a>' for sl, n, sh, im in sv)
    drawer_sv = f'<a href="{p.u("services.html")}">{x("All services","Όλες οι υπηρεσίες")}</a>' + drawer_sv
    drawer_rest = ''.join(f'<a href="{h}">{l}</a>' for h, l in [
        (p.u('about.html'), x('About','Η εταιρεία')), (p.u('work.html'), x('Work','Έργα')),
        (p.u('news.html'), x('News','Νέα')), (p.u('contact.html'), x('Contact','Επικοινωνία'))])
    drawer = (f'<nav class="dr-main" aria-label="{x("Mobile","Κινητό μενού")}">'
              f'<button type="button" class="dr-acc" aria-expanded="false" aria-controls="dr-sv">{x("Services","Υπηρεσίες")}{ICON("down","ic dr-c")}</button>'
              f'<div class="dr-sv" id="dr-sv"><div class="dr-sv-in">{drawer_sv}</div></div>{drawer_rest}</nav>'
              f'<div class="dr-foot"><a class="nav-cta dr-cta" href="{p.u("contact.html")}">{x("Get a quote","Ζητήστε προσφορά")}</a>'
              f'<a class="dr-tel" href="{TELH}">{x("or call","ή καλέστε")} {TEL}</a>{NOTE(p, "dr-qn")}</div>')
    return f'''<header class="nav" id="nav">
 <div class="wrap">
  <div class="nav-in">
   <a href="{p.u('index.html')}" class="logo" aria-label="{x('Phil-Andreou Signs and Digital Printing Solutions, home','Phil-Andreou Signs and Digital Printing Solutions, αρχική')}"><img src="{p.a('img/logo.webp')}" alt="Phil. Andreou, Signs and Digital Printing Solutions" width="600" height="144"></a>
   <nav class="links" aria-label="{x('Main','Κύριο μενού')}">
    <div class="dd">{L('services', p.u('services.html'), x('Services','Υπηρεσίες')+ICON('down','ic dd-c'))}<div class="dd-p">{dd}</div></div>
    {L('about', p.u('about.html'), x('About','Η εταιρεία'))}{L('work', p.u('work.html'), x('Work','Έργα'))}{L('news', p.u('news.html'), x('News','Νέα'))}{L('contact', p.u('contact.html'), x('Contact','Επικοινωνία'))}
   </nav>
   <div class="nav-r">
    {lang}
    <a class="nav-tel" href="{TELH}">{TEL}</a>
    <a class="nav-cta" href="{p.u('contact.html')}">{x('Get a quote','Ζητήστε προσφορά')}</a>
    <button class="burger" type="button" aria-label="{x('Open menu','Άνοιγμα μενού')}" data-close="{x('Close menu','Κλείσιμο μενού')}" aria-expanded="false" aria-controls="drawer"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><line x1="4" x2="20" y1="9" y2="9"/><line x1="4" x2="20" y1="15" y2="15"/></svg></button>
   </div>
  </div>
  <div class="drawer" id="drawer">{drawer}</div>
 </div>
</header>'''

def footer(p):
    x = p.x
    sv = services_menu(p)
    return f'''<footer>
 <div class="ft-glow" aria-hidden="true"></div><div class="ft-grain" aria-hidden="true"></div>
 <div class="wrap">
  <div class="f-top">
   <div><p class="label rv">{x('Get a quote','Ζητήστε προσφορά')}</p><h2 class="rv d1">{x('Just picture it.','Κάντο εικόνα.')}<br><span class="mute">{x('We will make it real.','Εμείς το κάνουμε πραγματικότητα.')}</span></h2></div>
   <div class="f-acts rv d2"><div class="f-btns">{btn(p.u('contact.html'), x('Get a quote','Ζητήστε προσφορά'))}{btn(TELH, CALL(p), 'd', 'phone')}</div>{NOTE(p, 'dk')}</div>
  </div>
  <div class="fgrid" data-st>
   <div class="brand"><img src="{p.a('img/logo-w.webp')}" alt="Phil-Andreou Signs &amp; Digital Printing Solutions" width="600" height="144" loading="lazy"><p>{x('Signs, displays and large-format print, designed, made and installed in Limassol. Part of the Phil-Andreou Group since 1987.','Πινακίδες, συστήματα προβολής και εκτυπώσεις μεγάλου μεγέθους, με σχεδιασμό, παραγωγή και τοποθέτηση στη Λεμεσό. Μέλος του Ομίλου Phil-Andreou από το 1987.')}</p><a class="totop" href="#top"><span class="ri">{ICON('up')}</span>{x('Back to top','Επιστροφή στην κορυφή')}</a></div>
   <div><h4>{x('Services','Υπηρεσίες')}</h4><ul>{''.join(f'<li><a href="{p.u("services/"+sl+".html")}">{n}</a></li>' for sl,n,sh,im in sv)}</ul></div>
   <div><h4>{x('Company','Εταιρεία')}</h4><ul><li><a href="{p.u('about.html')}">{x('About us','Η εταιρεία')}</a></li><li><a href="{p.u('work.html')}">{x('Our work','Έργα')}</a></li><li><a href="{p.u('news.html')}">{x('News','Νέα')}</a></li><li><a href="{p.u('contact.html')}">{x('Contact','Επικοινωνία')}</a></li></ul></div>
   <div><h4>{x('Contact','Επικοινωνία')}</h4><ul><li><a href="{TELH}">{TEL}</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li><li>{x('Alpeon 4, Agios Sylas','Αλπέων 4, Άγιος Σύλλας')}</li><li>{x('4193 Limassol, Cyprus','4193 Λεμεσός, Κύπρος')}</li></ul></div>
  </div>
  <p class="ft-mark rv-m" aria-hidden="true"><span>Phil-Andreou</span></p>
  <div class="legal"><span>© 2026 Phil-Andreou Signs &amp; Digital Printing Solutions</span><span>{x('Just picture it','Κάντο Εικόνα')}</span><span><a href="{p.u('privacy.html')}">{x('Privacy','Απόρρητο')}</a> · <a href="{p.u('terms.html')}">{x('Terms','Όροι')}</a> · <a href="{p.u('cookies.html')}">Cookies</a></span></div>
 </div>
</footer>'''

FONTS = 'https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;400;500&family=Inter:wght@400;500&family=Geist+Mono:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap'

def layout(p, title, desc, body, active='', mbar=True, preload=None, noindex=False, schema=None):
    x = p.x
    alt_en, alt_el = p.u(p.path, 'en'), p.u(p.path, 'el')
    pl = ''
    if preload:
        ws = [w for w in (640, 1280, 1920) if os.path.exists(os.path.join(OUT, 'assets/img', f'{preload}-{w}.webp'))]
        ss = ', '.join(f"{p.a(f'img/{preload}-{w}.webp')} {min(w, dims(preload)[0])}w" for w in ws)
        pl = f'<link rel="preload" as="image" imagesrcset="{ss}" imagesizes="100vw" fetchpriority="high">'
    sc = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' if schema else ''
    mb = f'<div class="mbar" id="mbar"><a class="mb-cta" href="{p.u("contact.html")}">{x("Get a quote","Ζητήστε προσφορά")}</a><a class="mb-tel" href="{TELH}">{ICON("phone","ic")}{x("Call","Κλήση")}</a></div>' if mbar else ''
    return f'''<!DOCTYPE html>
<html lang="{p.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{E(desc)}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<link rel="alternate" hreflang="en" href="{alt_en}"><link rel="alternate" hreflang="el" href="{alt_el}"><link rel="alternate" hreflang="x-default" href="{alt_en}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:locale" content="{'en_GB' if p.lang=='en' else 'el_GR'}">
<meta name="theme-color" content="#F7F6F3">
<link rel="icon" href="{p.a('favicon.svg')}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS.replace('&','&amp;')}">
<link rel="stylesheet" href="{p.a('site.css')}">
{pl}{sc}
</head>
<body>
<a class="skip" href="#main">{x('Skip to content','Μετάβαση στο περιεχόμενο')}</a>
{SPRITE}
{header(p, active)}
<main id="main"><span id="top"></span>
{body}
</main>
{footer(p)}
{mb}
<script src="{p.a('site.js')}" defer></script>
</body>
</html>'''

def write(p, content):
    f = os.path.join(OUT, p.file); os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w').write(content)

def page_hero(p, crumbs, label, lines, lead, img=None, alt='', acts=''):
    """Inner page hero: breadcrumb, label, large thin title revealed line by line, lead on the right, wide photo below."""
    cr = ''.join(f'<a href="{h}">{t}</a><i>/</i>' for h, t in crumbs)
    h1 = ''.join(f'<span class="ln" style="--n:{i}"><span>{l}</span></span>' for i, l in enumerate(lines))
    media = f'<div class="pg-media" data-px><div class="pg-in"><div class="pg-px">{p.img(img, alt, "100vw", eager=True)}</div></div></div>' if img else ''
    return f'''<section class="pg-hero">
 <div class="wrap">
  <nav class="crumb" aria-label="{p.x('Breadcrumb','Διαδρομή')}">{cr}<span aria-current="page">{label}</span></nav>
  <div class="pg-g">
   <h1 class="lr">{h1}</h1>
   <div class="pg-side"><p class="lead">{lead}</p>{f'<div class="pg-acts">{acts}</div>' if acts else ''}</div>
  </div>
  {media}
 </div>
</section>'''

def cta_band(p, title, text):
    return f'''<section class="sec cta-b">
 <div class="wrap cta-g">
  <h2 class="rv">{title}</h2>
  <div class="rv d1"><p>{text}</p><div class="pg-acts">{btn(p.u('contact.html'), p.x('Get a quote','Ζητήστε προσφορά'))}{btn(TELH, CALL(p), 'l', 'phone')}</div>{NOTE(p)}</div>
 </div>
</section>'''

def faq(p, items, label=None):
    P = ICON('plus')
    rows = ''.join(f'<details class="rv"><summary>{q}{P}</summary><div class="ans"><p>{a}</p></div></details>' for q, a in items)
    return f'''<section class="sec" style="padding-top:0">
 <div class="wrap faq">
  <p class="label rv">{label or p.x('Questions','Συχνές ερωτήσεις')}</p>
  <div>{rows}</div>
 </div>
</section>'''
