"""Scrive in app/playlist/ l'elenco dei brani delle playlist indicate in playlist.txt (un ID per riga)."""
import json
from pathlib import Path
from server import read_playlist
out = Path(__file__).parent / 'app' / 'playlist'; out.mkdir(exist_ok=True)
for list_id in Path(__file__).with_name('playlist.txt').read_text().split():
    try: data = read_playlist(list_id)
    except Exception as e: data = {'ids': []}; print(list_id, repr(e))
    if data['ids']: (out / f'{list_id}.json').write_text(json.dumps(data)); print(data['title'], len(data['ids']), 'brani')
    else: print(list_id, 'non letta: tengo la versione precedente')
