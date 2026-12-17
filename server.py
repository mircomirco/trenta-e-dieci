"""Serve l'app e legge l'elenco dei brani di una playlist YouTube pubblica o non in elenco.

Alcune playlist non si possono incorporare intere nel lettore (errore 150), i singoli brani sì.
Online, al posto di questa lettura della pagina, conviene la YouTube Data API ufficiale.
"""
import json, re, sys, time, urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

cache = {}

def find(node, key):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == key: yield v
            else: yield from find(v, key)
    elif isinstance(node, list):
        for v in node: yield from find(v, key)

def read_playlist(list_id):
    hit = cache.get(list_id)
    if hit and time.time() - hit[0] < 60: return hit[1]
    req = urllib.request.Request('https://www.youtube.com/playlist?list=' + list_id + '&hl=it&gl=IT',
                                 headers={'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'it', 'Cookie': 'SOCS=CAI'})
    html = urllib.request.urlopen(req, timeout=10).read().decode('utf-8', 'replace')
    start = re.search(r'ytInitialData\s*=\s*', html)
    data, _ = json.JSONDecoder().raw_decode(html, start.end())
    contents = data.get('contents', {})
    ids = [r['videoId'] for r in find(contents, 'playlistVideoRenderer') if 'videoId' in r]
    ids += [r['contentId'] for r in find(contents, 'lockupViewModel') if re.fullmatch(r'[\w-]{11}', r.get('contentId', ''))]
    ids = list(dict.fromkeys(ids))
    title = next((m.get('title') for m in find(data.get('metadata', {}), 'playlistMetadataRenderer')), None)
    cache[list_id] = (time.time(), {'title': title, 'ids': ids})
    return cache[list_id][1]

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path != '/api/playlist': return super().do_GET()
        list_id = parse_qs(url.query).get('list', [''])[0]
        if not re.fullmatch(r'[\w-]{10,80}', list_id): return self.reply(400, {'ids': []})
        try: self.reply(200, read_playlist(list_id))
        except Exception as e:
            print('playlist:', repr(e), file=sys.stderr); self.reply(502, {'ids': []})

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache'); super().end_headers()

if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', 4173), partial(Handler, directory=str(Path(__file__).parent / 'app'))).serve_forever()
