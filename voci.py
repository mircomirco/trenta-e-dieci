"""Crea i file audio dei coach con la voce italiana del Mac (comandi say e afconvert)."""
import subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RATE = {'mo': 200, 'es': 178, 'pr': 188}
FRASI = {
 'mo': {  # motivatore
  'steady': ['Stai andando alla grande, continua così!', 'La parte più difficile era uscire di casa. Fatto!', 'Un passo alla volta, sei più forte di quanto pensi.', 'Sorridi! Stai facendo qualcosa per te.', 'Senti la musica, lasciati portare.', 'Ogni passo conta, e questo conta doppio.', 'Pensa a come ti sentirai alla fine. Ne vale la pena!', 'Nessuno ti può togliere questa corsa.'],
  'fast': ['Dai, dai, dai! Spingi adesso!', 'Non mollare proprio ora!', 'Fai vedere di che pasta sei!', 'Le gambe bruciano? Vuol dire che funziona!', 'Ancora un po\', ce la fai!'],
  'recover': ['Grande! Adesso respira, te lo sei meritato.', 'Recupera bene, la prossima sarà ancora meglio.', 'Scuoti le braccia e goditi il momento.'],
  'warm': ['Si comincia! Parti con calma, il bello deve arrivare.', 'Oggi è una bella giornata per correre.'],
  'cool': ['Ci sei quasi, goditi questi ultimi passi.', 'Che lavoro! Rallenta e respira.'],
  'ok': ['Il cuore è perfetto, continua così!', 'Ritmo giusto, sei una macchina!'],
  'alto': ['Il cuore corre troppo, rallenta un attimo.', 'Piano, piano! Respira e abbassa il ritmo.'],
  'basso': ['Hai ancora energia, prova a spingere un po\'!', 'Il cuore è tranquillo: accelera!'],
  'fine': ['Ce l\'hai fatta! Sono orgogliosa di te.']},
 'es': {  # esperto: tecnica
  'steady': ['Spalle basse e rilassate, lontano dalle orecchie.', 'Passi brevi e frequenti: il piede atterra sotto il corpo, non davanti.', 'Guarda una ventina di metri avanti, non i piedi.', 'Braccia piegate a novanta gradi, le mani non superano il centro del petto.', 'Prova a dire una frase intera. Se non ci riesci, stai andando troppo forte.', 'Inspira per tre passi, espira per due.', 'Busto leggermente inclinato in avanti, partendo dalle caviglie.', 'Mani morbide, come se tenessi un foglio senza stropicciarlo.', 'Appoggi leggeri: se senti rumore, accorcia il passo.'],
  'fast': ['Aumenta la frequenza dei passi, non la lunghezza.', 'Spingi indietro il terreno e usa le braccia.', 'Tieni il viso e la mascella rilassati, anche se spingi.', 'Distribuisci lo sforzo: devi finire forte quanto hai iniziato.', 'Ginocchia alte e bacino stabile.'],
  'recover': ['Non fermarti: corsetta lenta o camminata, il recupero è attivo.', 'Espira a lungo, così il battito scende prima.', 'Controlla la postura e preparati alla prossima.'],
  'warm': ['Parti piano: i muscoli hanno bisogno di qualche minuto.', 'In riscaldamento devi riuscire a parlare senza fatica.'],
  'cool': ['Rallenta poco alla volta, non fermarti di colpo.', 'Dopo la corsa bevi e fai un po\' di allungamento leggero.'],
  'ok': ['Sei nella zona giusta per questa tratta.', 'Battito corretto, mantieni questo sforzo.'],
  'alto': ['È alto per questa tratta: accorcia il passo e rallenta.', 'Sopra la zona. Espira a fondo e cala il ritmo.'],
  'basso': ['Sei sotto la zona: aumenta un po\' la frequenza dei passi.', 'Puoi salire gradualmente di ritmo.'],
  'fine': ['Ottimo allenamento. Ora cammina qualche minuto.']},
 'pr': {  # professionista: essenziale ed esigente
  'steady': ['Ritmo costante. Niente strappi.', 'La resistenza si costruisce qui, nei minuti noiosi.', 'Controlla: respiro, spalle, appoggio. Correggi adesso.', 'Economia di corsa. Nessun movimento inutile.', 'La disciplina vale più del talento.', 'Resta nel presente. Conta solo questo chilometro.', 'Se è facile, tieni il ritmo lo stesso. Il piano è il piano.', 'Concentrazione. È qui che si vede la differenza.'],
  'fast': ['Qualità, non furia. Tecnica pulita.', 'Questo è il lavoro che conta. Tieni.', 'Nessun cedimento fino alla fine.', 'La fatica è informazione, non un ordine.', 'Stesso ritmo dall\'inizio alla fine.'],
  'recover': ['Il recupero fa parte del lavoro. Fallo bene.', 'Abbassa il battito. Serve lucidità per la prossima.', 'Riparti solo quando scatta il segnale.'],
  'warm': ['Riscaldamento: sforzo minimo, massima attenzione.', 'Attiva le caviglie e sciogli le anche.'],
  'cool': ['Defaticamento. Non saltarlo mai.', 'Scendi di ritmo con controllo.'],
  'ok': ['In zona. Mantieni.', 'Valore corretto. Avanti così.'],
  'alto': ['Fuori zona. Rallenta subito.', 'Troppo alto. Abbassa il ritmo.'],
  'basso': ['Sotto l\'obiettivo. Aumenta.', 'Margine disponibile. Sali di ritmo.'],
  'fine': ['Lavoro completato. Registralo e recupera.']}}
BASE = {'battito': 'Battito', 'chilometro': 'Chilometro', 'intempo': 'in', 'passomedio': 'Passo medio', 'minuto1': 'un minuto', 'minuti': 'minuti', 'e': 'e', 'secondi': 'secondi', 'alkm': 'al chilometro',
        'pericolo': 'Attenzione, battito molto alto. Rallenta e cammina.'}

# Esercizi del circuito: la chiave è anche il nome del file (x-chiave), il testo è quello mostrato e letto
ESERCIZI = {'squat': 'Squat', 'affondi': 'Affondi', 'flessioni': 'Flessioni', 'plank': 'Plank', 'addominali': 'Addominali', 'burpee': 'Burpee',
 'jumpingjack': 'Jumping jack', 'mountain': 'Mountain climber', 'ponte': 'Ponte glutei', 'skip': 'Ginocchia alte', 'corsa': 'Corsa sul posto',
 'planklat': 'Plank laterale', 'superman': 'Superman', 'dip': 'Dip alla sedia', 'squatjump': 'Squat con salto', 'affondilat': 'Affondi laterali',
 'polpacci': 'Polpacci', 'twist': 'Russian twist', 'bicicletta': 'Bicicletta', 'gambe': 'Sollevamento gambe', 'sedia': 'Sedia al muro',
 'corda': 'Salto con la corda', 'boxe': 'Boxe a vuoto', 'calciata': 'Calciata dietro', 'sumo': 'Squat sumo', 'pike': 'Flessioni a V',
 'strette': 'Flessioni strette', 'birddog': 'Bird dog', 'granchio': 'Camminata del granchio', 'stepup': 'Salita sulla sedia', 'barchetta': 'Barchetta',
 'stretching': 'Stretching', 'swing': 'Swing con kettlebell', 'curl': 'Curl con manubri', 'spinte': 'Spinte sopra la testa', 'rematore': 'Rematore',
 'stacchi': 'Stacchi', 'trazioni': 'Trazioni', 'riposo': 'Riposo attivo'}

def elenco():
    for c, gruppi in FRASI.items():
        for g, frasi in gruppi.items():
            for i, f in enumerate(frasi, 1): yield f'{c}-{g}-{i}', f, RATE[c]
    for k, t in BASE.items(): yield k, t, 190
    for n in range(1, 221): yield f'n{n}', str(n), 190
    yield 'prossimo', 'Prossimo:', 190
    for k, t in ESERCIZI.items(): yield f'x-{k}', t, 185

def crea(voce):
    nome, testo, vel = voce
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['say', '-v', 'Alice', '-r', str(vel), '-o', f'{d}/a.wav', '--data-format=LEI16@22050', testo], check=True)
        import wave, array
        w = wave.open(f'{d}/a.wav'); a = array.array('h', w.readframes(w.getnframes())); w.close()
        pk = max(map(abs, a)); i = [k for k, x in enumerate(a) if abs(x) > pk * .02]
        b = array.array('h', [int(x * 31000 / pk) for x in a[max(0, i[0] - 200):i[-1] + 900]])
        w = wave.open(f'{d}/b.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(b.tobytes()); w.close()
        subprocess.run(['afconvert', '-f', 'm4af', '-d', 'aac', '-b', '40000', f'{d}/b.wav', str(OUT / f'{nome}.m4a')], check=True)
    return len(b) / 22050

OUT = Path(__file__).parent / 'app' / 'voce'
if __name__ == '__main__':
    import sys
    voci = [v for v in elenco() if 'nuovi' not in sys.argv or not (OUT / f'{v[0]}.m4a').exists()]  # 'nuovi': solo i file che mancano
    with ThreadPoolExecutor(6) as p: durate = list(p.map(crea, voci))
    print(len(voci), 'file, il più lungo', round(max(durate), 1), 's')
    print({c: {g: len(f) for g, f in v.items()} for c, v in FRASI.items()})
