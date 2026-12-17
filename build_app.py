import json, csv, os, sys, shutil, hashlib
D = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(D, 'data.json')))
extra = {r['name']: r for r in csv.DictReader(open(os.path.join(D, 'extra.tsv'), encoding='utf-8'), delimiter='\t')}
credits = json.load(open(os.path.join(D, 'credits.json')))
keep = ['name', 'sw', 'group', 'parks', 'lik', 'id', 'where', 'extract', 'page', 'img']
data = []
for r in rows:
    d = {k: r.get(k, '') for k in keep}
    e = extra.get(r['name'], {})
    for k in ('tell', 'sexes', 'young', 'sound'):
        if e.get(k): d[k] = e[k]
    c = credits.get(r.get('credit', ''))
    if c: d['by'], d['lic'] = c[0], c[1]
    data.append(d)
missing = [r['name'] for r in rows if r['name'] not in extra]
js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
html = open(os.path.join(D, 'app.html'), encoding='utf-8').read().replace('/*DATA*/', js)
S = os.path.join(D, 'docs')
open(os.path.join(S, 'index.html'), 'w', encoding='utf-8').write(html)
for f in ('ah-400.woff2', 'ah-700.woff2'): shutil.copy(os.path.join(D, f), S)
ver = hashlib.sha1(html.encode()).hexdigest()[:10]
sw = open(os.path.join(D, 'sw.src.js')).read().replace('__VER__', ver)
open(os.path.join(S, 'sw.js'), 'w').write(sw)
print(len(data), 'species;', 'no extra for:', missing, ';', round(len(html.encode()) / 1e6, 2), 'MB; cache', ver)
