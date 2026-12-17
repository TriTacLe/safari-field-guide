import json, csv, os, hashlib, time, base64, subprocess
D = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(D, 'data.json')))
extra = {r['name']: r for r in csv.DictReader(open(os.path.join(D, 'extra.tsv'), encoding='utf-8'), delimiter='\t')}
credits = json.load(open(os.path.join(D, 'credits.json')))
keep = ['name', 'sw', 'group', 'parks', 'lik', 'id', 'where', 'extract', 'page', 'img']
SM = os.path.join(D, '.small'); os.makedirs(SM, exist_ok=True)
def small(uri):
    if not uri: return ''
    raw = base64.b64decode(uri.split(',', 1)[1]); fn = os.path.join(SM, hashlib.sha1(raw).hexdigest() + '.jpg')
    if not os.path.exists(fn):
        subprocess.run(['magick', 'jpeg:-', '-resize', '280x210', '-quality', '50', '-strip', '-sampling-factor', '4:2:0', fn], input=raw, check=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(open(fn, 'rb').read()).decode()
data = []
for r in rows:
    d = {k: r.get(k, '') for k in keep}
    d['img'] = small(d['img'])
    e = extra.get(r['name'], {})
    for k in ('tell', 'sexes', 'young', 'sound'):
        if e.get(k): d[k] = e[k]
    c = credits.get(r.get('credit', ''))
    if c: d['by'], d['lic'] = c[0], c[1]
    data.append(d)
missing = [r['name'] for r in rows if r['name'] not in extra]
js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
html = open(os.path.join(D, 'app.html'), encoding='utf-8').read().replace('/*DATA*/', js)
html = html.replace('/*VERSION*/', time.strftime('%-d %b %Y %H:%M') + ', ' + str(len(data)) + ' animals')
S = os.path.join(D, 'docs')
open(os.path.join(S, 'index.html'), 'w', encoding='utf-8').write(html)
ver = hashlib.sha1(html.encode()).hexdigest()[:10]
sw = open(os.path.join(D, 'sw.src.js')).read().replace('__VER__', ver)
open(os.path.join(S, 'sw.js'), 'w').write(sw)
print(len(data), 'species;', 'no extra for:', missing, ';', round(len(html.encode()) / 1e6, 2), 'MB; cache', ver)
