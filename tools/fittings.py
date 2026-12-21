"""CPVC, uPVC and SWR pipes & fittings: names and pictures from the manufacturer's fitting lists
(saved pages in data/sources/pipes/, gitignored) -> data/fittings.json + img/fittings/*.webp.
No company is named on the site for these; cards are labelled by system only. No prices."""
import json, os, re, sys, html, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'imgkit'))
ROOT = os.path.join(os.path.dirname(__file__), '..')
SRC = os.path.join(ROOT, 'data', 'sources', 'pipes')
DL = os.path.join(SRC, 'fit'); os.makedirs(DL, exist_ok=True)
OUT = os.path.join(ROOT, 'img', 'fittings'); os.makedirs(OUT, exist_ok=True)
HOST = 'https://www.finolexpipes.com'

PAGES = {'cpvc': 'f-cpvc-pipes-and-fittings.html', 'upvc': 'f-astm-pipes-fittings.html', 'swr': 'f-swr-pipes-fittings.html'}
RX = [re.compile(r'<a href="([^"]+)">\s*<div class="range-card">\s*<div class="range-card-image">\s*<img src="([^"]+)" alt="[^"]*">\s*</div>\s*<div class="slide-title">\s*<p>\s*(.*?)\s*</p>', re.S),
      re.compile(r'<a href="([^"]+)">\s*<div class="fit-img-wrp"><img src="([^"]+)"\s*alt="[^"]*">\s*</div>\s*<div[^>]*>\s*(.*?)\s*</div>', re.S)]
PIPES = {
    'cpvc': [('CPVC Pipe', '/site/assets/files/2073/cpvc-pipe-366x366-1.png', 'Hot and cold water pipe for bathrooms, kitchens and geyser lines.')],
    'upvc': [('uPVC Pipe – Schedule 40 &amp; 80', '/site/assets/files/1929/pvc-u-astm-sch-40-_-80-finolex.jpg', 'Lead-free cold water pipe for tank lines, taps and drinking water.'),
             ('uPVC Heavy Pressure Pipe', '/site/assets/files/1841/heavy-pressure-plumbing-pipes-finolex.jpg', 'Thicker pressure pipe for main lines and pump outlets.')],
    'swr': [('SWR Pipe – Selfit (solvent joint)', '/site/assets/files/2013/swr-selfit-pvc-pipes-finolex-2.jpg', 'Drainage pipe joined with solvent cement – for soil, waste and rain water.'),
            ('SWR Pipe – Ring Fit (rubber ring joint)', '/site/assets/files/1854/swr-pipes-with-integrated-rings-finolex-2.jpg', 'Drainage pipe with a rubber-ring joint – quick to fit, allows for movement.')],
}
SKIP = re.compile(r'^SCH \d0|FLANGE|ACCESSOR|CONVERTER COUPLER UPVC – AGRI|PIPES$|Y STRAINER|NAHANI TRAP JALI', re.I)
CATS = [  # key, label, colour, test
    ('pipes', 'Pipes', '#0E7C86', None),
    ('elbows', 'Elbows &amp; bends', '#C49A3A', r'ELBOW|BEND'),
    ('tees', 'Tees &amp; Y joints', '#5B4BA8', r'TEE|\bY\b|Y –|Y-'),
    ('traps', 'Traps &amp; floor drains', '#8A5A35', r'TRAP|RISER|JALI'),
    ('joints', 'Couplers, reducers &amp; unions', '#2E7C78', r'COUPLER|REDUC|BUSH|UNION|NIPPLE|CONNECTOR'),
    ('threads', 'Threaded adapters', '#B5523B', r'ADAPT|M\.T\.A|F\.T\.A|MTA|FTA|THREADED|PLUG'),
    ('valves', 'Valves &amp; mixers', '#3BA6C9', r'VALVE|MIXER'),
    ('fix', 'Caps, clips &amp; accessories', '#6B7280', r'.'),
]
USE = {
    'elbows': 'Turns the line round a corner.', 'tees': 'Splits one line into two or joins two lines into one.',
    'traps': 'Keeps drain smells out and collects floor water.', 'joints': 'Joins two pipes, or a bigger pipe to a smaller one.',
    'threads': 'Connects the pipe to taps, valves and threaded fittings.', 'valves': 'Controls or shuts off the water.',
    'fix': 'Closes, holds or finishes the line.',
}
SYS = {'cpvc': 'CPVC', 'upvc': 'uPVC', 'swr': 'SWR'}


def clean(n, s):
    n = html.unescape(n).strip()
    n = re.sub(r'(?i)\bfinolex\b|\bselfit\b|\bringfit\b|\(ASTM[^)]*\)|\bASTM\b|for (CPVC|ASTM) Pipes?|Fitting for ASTM Pipes|SWR (Selfit )?Pipe ?-?|CPVC Pipe ?-?|^SWR |Fitting$', '', n).strip(' -–')
    n = re.sub(r'\s+', ' ', n).replace(' - ', ' – ')
    if n.isupper() or sum(c.isupper() for c in n) > len(n) * .6:
        n = ' '.join(w if re.fullmatch(r'[A-Z]\.[A-Z]\.[A-Z]\.?|\(?[A-Z]\.[A-Z]\.[A-Z]\.\)?|WC|SWR|CPVC|UPVC|SQ\.', w) else w.capitalize() for w in n.split())
    n = n.replace('Upvc', 'uPVC').replace('Cpvc', 'CPVC').replace('W/o', 'w/o').replace('W/O', 'w/o').replace('Sq.', 'Square').replace('With / w/o', 'with / w/o')
    return n


def tidy(n):
    n = html.unescape(n)
    n = re.sub(r'\(m\.t\.a\.\)', '(M.T.A.)', n)
    n = re.sub(r'\bMta\b', 'MTA', n).replace('(plain / Threaded)', '(plain / threaded)').replace('UPVC', 'uPVC')
    n = re.sub(r'(\S)-\s', r'\1 – ', n); n = re.sub(r'\s-(\S)', r' – \1', n); n = re.sub(r'(?<=Tee)-(?=\w)', ' – ', n)
    n = n.replace('– double', '– Double').replace('Bend 45° Plain', 'Bend 45° – Plain').replace('Bend 87.5 –', 'Bend 87.5° –').replace('SQ. ', 'Square ')
    n = n.replace('Brass FTA', 'Female Threaded Adapter (F.T.A.) – Brass').replace('Brass MTA', 'Reducing Male Threaded Adapter (M.T.A.) – Brass')
    n = n.replace('Male Threaded Adapter (M.T.A.) – Brass Insert', 'Male Threaded Adapter (M.T.A.) – Brass Insert')
    return n


def get(url):
    f = os.path.join(DL, re.sub(r'[^a-z0-9.]+', '-', url.lower()).strip('-'))
    if not os.path.exists(f):
        req = urllib.request.Request(HOST + url, headers={'User-Agent': 'Mozilla/5.0'})
        open(f, 'wb').write(urllib.request.urlopen(req, timeout=60).read())
    return f


def main():
    from studio import studio
    data = {}
    for k, page in PAGES.items():
        t = open(os.path.join(SRC, page), encoding='utf-8').read()
        seen, items = set(), []
        for nm, src, use in PIPES[k]:
            items.append(dict(name=nm, src=src, cat='pipes', use=use))
        for rx in RX:
            for h, src, nm in rx.findall(t):
                if h in seen: continue
                seen.add(h)
                raw = html.unescape(nm).strip()
                if SKIP.search(raw): continue
                n = clean(raw, k)
                if not n or n.lower() in {x['name'].lower() for x in items}: continue
                cat = next(c for c, _, _, r in CATS if r and re.search(r, raw.upper()))
                items.append(dict(name=n, src=src, cat=cat, use=USE[cat]))
        out = []
        for i, x in enumerate(items):
            slug = re.sub(r'[^a-z0-9]+', '-', x['name'].lower()).strip('-')[:48]
            iid = f'{k}-{slug}'
            dst = os.path.join(OUT, iid + '.webp')
            if not os.path.exists(dst):
                f = get(x['src'])
                studio(f, dst, W=900, H=900, fill=0.72, model="srvgg")
            nm = tidy(x['name']); cat = x['cat']
            if re.search(r'ADAPTER|ADAPTOR', nm.upper()): cat = 'threads'
            if 'Lip Seal' in nm: cat = 'fix'
            if 'Trap Without a Jali' in nm or nm.lower() in {o['name'].lower() for o in out}: continue
            out.append(dict(id=iid, name=nm, cat=cat, use=USE.get(cat, x['use']) if cat != 'pipes' else x['use'], image=f'/img/fittings/{iid}.webp'))
            print(k, x['cat'], x['name'])
        data[k] = out
    json.dump(data, open(os.path.join(ROOT, 'data', 'fittings.json'), 'w'), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in data.items()})


if __name__ == '__main__':
    main()
