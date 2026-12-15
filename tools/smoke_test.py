#!/usr/bin/env python3
"""Smoke test for all 16 languages of The Visible Bible.

Usage:
  python3 -I tools/smoke_test.py                       # live site
  python3 -I tools/smoke_test.py http://localhost:8771 # local server
  python3 -I tools/smoke_test.py URL --browser         # also run headless Chrome checks (needs playwright)

Checks (each failure is printed; exit code 1 if any):
  - every language page returns 200 and has og:title / og:description / twitter:title
  - og:description does not start with the site name (title and description would repeat on WeChat)
  - the word "undefined" never appears in the page HTML
  - story data loads (data/<l>/story.json, or stories.json + modern.json for zh/zht), at least 7 stories in English, UI keys complete
  - og-<lang>.png exists
  - with --browser: no page errors, the search type selector has three real labels, the home story shows
Turns lessons L2 (test every control in every language) and L9 (card text) into a check.
"""
import json, re, sys, urllib.request

LANGS = ['en', 'zh', 'zht', 'fr', 'es', 'de', 'pt', 'ru', 'ja', 'ko', 'it', 'el', 'tr', 'he', 'ar', 'sw']
args = [a for a in sys.argv[1:] if not a.startswith('--')]
BASE = (args[0] if args else 'https://visiblebible.org').rstrip('/')
BROWSER = '--browser' in sys.argv
fails = []


def get(path):
    try:
        with urllib.request.urlopen(BASE + path, timeout=30) as r:
            return r.status, r.read()
    except Exception as e:  # noqa
        return getattr(e, 'code', 0), b''


def fail(msg):
    fails.append(msg)
    print('FAIL', msg)


def meta(html, key):
    m = re.search(r'<meta[^>]+(?:property|name)="%s"[^>]+content="([^"]*)"' % re.escape(key), html)
    return m.group(1) if m else None


# the English UI key set is the reference for other languages' story ui
ref_ui = None
code, body = get('/data/fr/story.json')
if code == 200:
    ref_ui = set(json.loads(body)['ui'])

for l in LANGS:
    path = '/' if l == 'en' else '/%s/' % l
    code, body = get(path)
    if code != 200:
        fail('%s: page %s -> %s' % (l, path, code))
        continue
    html = body.decode('utf8', 'replace')
    title, desc, tw = meta(html, 'og:title'), meta(html, 'og:description'), meta(html, 'twitter:title')
    if not title: fail('%s: missing og:title' % l)
    if not desc: fail('%s: missing og:description' % l)
    if not tw: fail('%s: missing twitter:title' % l)
    if title and desc:
        brand = re.split(r'[:：]', title)[0].strip()
        if len(brand) > 2 and desc.startswith(brand):
            fail('%s: og:description starts with the site name "%s" (repeats the title)' % (l, brand))
    # "undefined" must not be in the static HTML text (ignore script code)
    text = re.sub(r'<script.*?</script>', '', html, flags=re.S)
    if 'undefined' in text:
        fail('%s: the word "undefined" appears in the page HTML' % l)
    c, _ = get('/og-%s.png' % ('en' if l == 'en' else l)) if l != 'en' else get('/og.png')
    if c != 200:
        fail('%s: card image -> %s' % (l, c))
    # story data
    if l == 'en':
        c, b = get('/data/stories.json')
        if c != 200 or len(json.loads(b)) < 7: fail('en: data/stories.json bad (%s)' % c)
    elif l in ('zh', 'zht'):
        for f in ('stories.json', 'modern.json'):
            c, b = get('/data/%s/%s' % (l, f))
            if c != 200: fail('%s: data/%s/%s -> %s' % (l, l, f, c))
    else:
        c, b = get('/data/%s/story.json' % l)
        if c != 200:
            fail('%s: story.json -> %s' % (l, c)); continue
        d = json.loads(b)
        if len(d.get('stories', [])) != 7: fail('%s: expected 7 stories, got %d' % (l, len(d.get('stories', []))))
        if ref_ui and set(d.get('ui', {})) != ref_ui:
            fail('%s: ui keys differ from fr (missing %s, extra %s)' % (
                l, sorted(ref_ui - set(d['ui']))[:5], sorted(set(d['ui']) - ref_ui)[:5]))
        if len(d.get('modern', [])) != 23: fail('%s: expected 23 modern names' % l)
        for s in d['stories']:
            for k in ('title', 'text', 'note', 'refLabel', 'when', 'where'):
                if not str(s.get(k, '')).strip(): fail('%s: story %s has empty %s' % (l, s.get('id', '?'), k))

if BROWSER:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        import shutil
        chrome = shutil.which('google-chrome') or shutil.which('chromium')
        kw = {'executable_path': chrome} if chrome else {}
        b = p.chromium.launch(args=['--no-sandbox'], **kw)
        for l in LANGS:
            pg = b.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script("try{localStorage.setItem('bs-lang','%s')}catch(e){}" % l)
            pg.goto(BASE + '/'); pg.wait_for_timeout(3500)
            if errs: fail('%s: page errors %s' % (l, errs[:2]))
            try:
                pg.click('#gsb'); pg.wait_for_timeout(300)
                opts = pg.evaluate("[...document.getElementById('gtype').options].map(o=>o.text)")
                if len(opts) < 3 or any((not o) or 'undefined' in o for o in opts):
                    fail('%s: search selector labels %s' % (l, opts))
            except Exception as e:  # noqa
                fail('%s: selector check failed: %s' % (l, str(e)[:80]))
            label = pg.locator('#story .streading')
            if not label.is_visible() or not label.inner_text().strip():
                fail('%s: reading-time label missing' % l)
            if 'undefined' in pg.inner_text('body'):
                fail('%s: "undefined" visible on the page' % l)
            # The initial reader render must not invent a saved position.
            resume = pg.locator('#continue-reading')
            if resume.is_visible() or any(c['name'] == 'vbpos' for c in pg.context.cookies()):
                fail('%s: first visit has a saved position' % l)
            pg.close()
        # Saved-position regression checks on mobile, including both RTL languages.
        from urllib.parse import quote
        for l in ['en', 'he', 'ja', 'ar']:
            for value, visible in [(quote(json.dumps({'b': 8, 'c': {'8': 17}})), True),
                                   ('%E0%A4%A', False),
                                   (quote(json.dumps({'b': 8, 'c': {'8': 99}})), False)]:
                ctx = b.new_context(viewport={'width': 390, 'height': 844})
                ctx.add_cookies([{'name': 'vbpos', 'value': value, 'url': BASE + '/'}])
                pg = ctx.new_page(); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                try:
                    pg.goto(BASE + ('/' if l == 'en' else '/' + l + '/'))
                    pg.locator('#story .streading').wait_for(state='visible')
                    resume = pg.locator('#continue-reading')
                    if resume.is_visible() != visible:
                        fail('%s: saved-position visibility incorrect' % l)
                    if pg.evaluate('document.documentElement.scrollWidth > innerWidth'):
                        fail('%s: mobile horizontal overflow' % l)
                    if visible:
                        chapter = resume.inner_text().split(' · ', 1)[1]
                        resume.locator('button').click()
                        pg.wait_for_function("location.hash === '#read' && document.querySelector('#text h3')?.textContent === " + json.dumps(chapter))
                    if errs: fail('%s: saved-position page errors %s' % (l, errs[:2]))
                except Exception as e:  # noqa
                    fail('%s: saved-position check failed: %s' % (l, str(e)[:120]))
                finally:
                    ctx.close()
        b.close()

print('\n%d language(s) checked against %s: %s' % (len(LANGS), BASE, 'OK' if not fails else '%d failure(s)' % len(fails)))
sys.exit(1 if fails else 0)
