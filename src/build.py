import os, shutil, re
from core import *
from content import *
import pages as P

def css():
    src = open(os.path.join(ROOT,'base.html')).read()
    base = src[src.index('<style>')+7:src.index('</style>')]
    out = base + open(os.path.join(ROOT,'extra.css')).read()
    out = re.sub(r'/\*.*?\*/', '', out, flags=re.S)
    out = re.sub(r'\n\s*\n', '\n', out)
    open(os.path.join(OUT,'assets','site.css'),'w').write(out)

def main():
    os.makedirs(os.path.join(OUT,'assets'), exist_ok=True)
    build_images(); css()
    shutil.copy(os.path.join(ROOT,'site.js'), os.path.join(OUT,'assets','site.js'))
    open(os.path.join(OUT,'assets','favicon.svg'),'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#111"/><path d="M11 8v16l13-8z" fill="#ED1C24"/></svg>')
    routes = []
    for lang in ('en','el'):
        def go(path, fn, *a):
            p = Page(lang, path); write(p, fn(p, *a)); routes.append(p.file)
        go('index.html', P.home); go('about.html', P.about); go('services.html', P.services)
        for s in SERVICES: go(f"services/{s['slug']}.html", P.service, s)
        go('work.html', P.work)
        for pr in PROJECTS: go(f"work/{pr['slug']}.html", P.project, pr)
        go('news.html', P.news)
        for po in POSTS: go(f"news/{po['slug']}.html", P.post, po)
        go('contact.html', P.contact)
        go('thank-you.html', P.utility, 'thanks'); go('404.html', P.utility, '404')
        for k in ('privacy','terms','cookies'): go(f'{k}.html', P.legal, k)
    base = 'https://www.philandreoudigital.com/'
    sm = ''.join(f'<url><loc>{base}{r}</loc></url>' for r in routes if 'thank-you' not in r and '404' not in r)
    open(os.path.join(OUT,'sitemap.xml'),'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    open(os.path.join(OUT,'robots.txt'),'w').write(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')
    print(len(routes), 'pages')
main()
