import csv, json, sys, os, urllib.request, urllib.parse, urllib.error, base64, time, subprocess
D = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(D,'species.tsv')), delimiter='\t'))
os.makedirs(os.path.join(D,'img'), exist_ok=True)
UA = {'User-Agent': 'safari-field-guide/1.0 (personal offline use)'}
def get(url, tries=4):
    for a in range(tries):
        p = subprocess.run(['curl','-s','-L','--max-time','40','-A',UA['User-Agent'],'-w','\n%{http_code}','-o','-',url], capture_output=True)
        body, _, code = p.stdout.rpartition(b'\n')
        if code == b'200' and body:
            return body
        print('HTTP', code, 'try', a, file=sys.stderr); time.sleep(20*(a+1))
    return None
info = {}
titles = [r['wiki'] for r in rows]
for i in range(0, len(titles), 20):
    chunk = titles[i:i+20]
    q = urllib.parse.urlencode({'action':'query','format':'json','prop':'extracts|pageimages','exintro':1,'explaintext':1,'exsentences':3,'exlimit':20,'piprop':'thumbnail|name','pithumbsize':320,'pilimit':50,'redirects':1,'titles':'|'.join(chunk)})
    raw = get('https://en.wikipedia.org/w/api.php?' + q)
    if not raw:
        print('BATCHFAIL', i, file=sys.stderr); continue
    d = json.loads(raw)['query']
    back = {}
    for n in d.get('normalized', []): back[n['to']] = n['from']
    for n in d.get('redirects', []): back[n['to']] = back.get(n['from'], n['from'])
    for p in d['pages'].values():
        info[back.get(p['title'], p['title'])] = p
    time.sleep(4)
out = []
for r in rows:
    p = info.get(r['wiki'], {})
    r['extract'] = p.get('extract', '')
    r['page'] = 'https://en.wikipedia.org/wiki/' + urllib.parse.quote(p.get('title', r['wiki']).replace(' ', '_'))
    r['credit'] = p.get('pageimage', '')
    r['img'] = ''
    th = (p.get('thumbnail') or {}).get('source')
    fn = os.path.join(D, 'img', r['wiki'].replace(' ', '_').replace('/', '_') + '.jpg')
    if th and not os.path.exists(fn):
        raw = get(th)
        if raw:
            src = fn + '.src'; open(src, 'wb').write(raw)
            try:
                subprocess.run(['magick', src + '[0]', '-auto-orient', '-resize', '320x240^', '-gravity', 'center', '-extent', '320x240', '-strip', '-quality', '58', fn], check=True)
            except Exception as e:
                print('CONVFAIL', r['wiki'], e, file=sys.stderr)
        time.sleep(3)
    if os.path.exists(fn):
        r['img'] = 'data:image/jpeg;base64,' + base64.b64encode(open(fn, 'rb').read()).decode()
    print(('ok ' if r['img'] else 'NOIMG ') + r['wiki'], len(r['extract']), file=sys.stderr)
    out.append(r)
json.dump(out, open(os.path.join(D, 'data.json'), 'w'))
print('DONE', sum(1 for r in out if r['img']), 'img', sum(1 for r in out if r['extract']), 'extract of', len(out))
