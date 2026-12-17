import json, sys, os, re, html, time, subprocess, urllib.parse
D = sys.argv[1]
rows = json.load(open(os.path.join(D, 'data.json')))
files = [r['credit'] for r in rows if r.get('credit')]
out = {}
for i in range(0, len(files), 25):
    chunk = ['File:' + f.replace('_', ' ') for f in files[i:i+25]]
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'extmetadata', 'iiextmetadatafilter': 'Artist|LicenseShortName', 'titles': '|'.join(chunk)})
    for a in range(4):
        p = subprocess.run(['curl', '-s', '-L', '--max-time', '40', '-A', 'safari-field-guide/1.0 (personal offline use)', 'https://en.wikipedia.org/w/api.php?' + q], capture_output=True)
        try:
            d = json.loads(p.stdout)['query']; break
        except Exception:
            d = None; time.sleep(10 * (a + 1))
    if not d: print('FAIL', i, file=sys.stderr); continue
    back = {n['to']: n['from'] for n in d.get('normalized', [])}
    for pg in d['pages'].values():
        t = back.get(pg['title'], pg['title'])[5:].replace(' ', '_')
        m = (pg.get('imageinfo') or [{}])[0].get('extmetadata', {})
        artist = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m.get('Artist', {}).get('value', '')))).strip()[:80]
        out[t] = [artist, m.get('LicenseShortName', {}).get('value', '')]
    time.sleep(3)
json.dump(out, open(os.path.join(D, 'credits.json'), 'w'), ensure_ascii=False)
print(len(out), 'of', len(files), 'credits;', sum(1 for v in out.values() if v[0] and v[1]), 'complete')
