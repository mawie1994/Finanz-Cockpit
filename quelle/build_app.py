#!/usr/bin/env python3
"""Baut die eigenständige iPhone-App (PWA) aus index.html nach app/.
Aufruf: python3 build_app.py  – danach den Ordner app/ hochladen."""
import re, shutil, hashlib, json, pathlib
root = pathlib.Path(__file__).parent
# im Repository liegt die Quelle in quelle/, die fertige App im Hauptordner
app = root.parent if root.name == 'quelle' else root / 'app'
s = (root / 'index.html').read_text(encoding='utf-8')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
rep('<meta name="viewport" content="width=device-width, initial-scale=1">',
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="theme-color" content="#081416">\n<meta name="color-scheme" content="dark">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
    '<meta name="apple-mobile-web-app-title" content="Finanzen">\n<meta name="robots" content="noindex, nofollow">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
    '<link rel="icon" type="image/png" href="icon-192.png">')
s = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', s)
s = re.sub(r'<link rel="preconnect"[^>]*>\n?', '', s)
s = re.sub(r'<link href="https://fonts\.googleapis\.com/[^"]*" rel="stylesheet">', '<link rel="stylesheet" href="fonts.css">', s)
import datetime
from zoneinfo import ZoneInfo
ver = datetime.datetime.now(ZoneInfo('Europe/Berlin')).strftime('%d.%m.%Y %H:%M')
s = re.sub(r'(<p class="hint" id="iohint">.*?</p>)', r'\1\n<p class="mut" style="font-size:12px;margin:6px 0 0">App-Version vom ' + ver + '</p>', s, count=1, flags=re.S)
s = s.replace('</body>', "<script>if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));</script>\n</body>", 1)
(app / 'index.html').write_text(s, encoding='utf-8')
shutil.copy(root / 'puffi.webp', app / 'puffi.webp')
(app / 'manifest.webmanifest').write_text(json.dumps({
  "name": "Finanz-Cockpit", "short_name": "Finanzen", "lang": "de", "start_url": "./", "scope": "./",
  "display": "standalone", "orientation": "portrait", "background_color": "#081416", "theme_color": "#081416",
  "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]
}, ensure_ascii=False, indent=1), encoding='utf-8')
files = ['./', 'index.html', 'fonts.css', 'puffi.webp', 'manifest.webmanifest', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png'] + \
        ['fonts/' + f.name for f in sorted((app / 'fonts').glob('*.woff2'))]
h = hashlib.sha1(b''.join((app / f).read_bytes() for f in files if f != './')).hexdigest()[:10]
(app / 'sw.js').write_text(f"""const C='fc-{h}',F={json.dumps(files)};
self.addEventListener('install',e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){{e.respondWith(fetch(r,{{cache:'no-cache'}}).then(x=>{{const y=x.clone();caches.open(C).then(c=>c.put('index.html',y));return x}}).catch(()=>caches.match('index.html')));return}}
 e.respondWith(caches.match(r).then(m=>m||fetch(r).then(x=>{{const y=x.clone();caches.open(C).then(c=>c.put(r,y));return x}})))}});
""", encoding='utf-8')
print('app/ gebaut, Cache', h)
