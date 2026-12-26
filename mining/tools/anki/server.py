"""audioprime-anki: lets the cards website, open in the Claude app on this Mac, add its cards to Anki.

website -> this server (stdio MCP, started by the Claude app) -> AnkiConnect -> Anki. Python only, nothing to install.
The package comes inside the call, or as a file that Claude put in INBOX (then the call has its name and sha256). A file is deleted once its cards are in.
Two tools, agreed with the website (README.md): anki_status and anki_add. It adds the website's own cards and can't delete anything or touch other
cards: a package may hold only the two audioPrime note types, with note ids (guids) that start with "ap-", in the deck it was sent for.
Whether a card arrived is read from Anki afterwards, never from the import's own answer. Jobs are kept in STATE, so they survive a restart.

    python3 server.py --install    copy it to STATE and add it to the Claude app's local servers (needs the learner's yes, then a restart of the app)
    python3 server.py --remove     take it out again
"""
import base64, binascii, datetime, fcntl, glob, hashlib, io, json, os, re, shutil, socket, sqlite3, stat, subprocess, sys, tempfile, threading, time, urllib.request, zipfile
URL = os.environ.get('AUDIOPRIME_ANKI_URL', 'http://127.0.0.1:8765')
STATE = os.environ.get('AUDIOPRIME_ANKI_STATE', os.path.expanduser('~/Library/Application Support/audioprime-anki'))
INBOX = os.environ.get('AUDIOPRIME_ANKI_INBOX', os.path.expanduser('~/audioprime-anki-inbox')); FILE = re.compile(r'u[0-9]{1,20}\.apkg'); SHA = re.compile(r'[0-9a-f]{64}')
TYPES = ('audioPrime listening', 'audioPrime chunk'); MB = 1024 * 1024; LIMIT = 80 * MB; KEEP = 200
KEY = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}'); JOB = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}'); BUSY = 'Still adding the last cards.'

class Refused(Exception): '''A plain sentence for the learner.'''

# ---- AnkiConnect
def anki(action, timeout=20, **params):
    body = json.dumps({'action': action, 'version': 6, 'params': params}).encode()
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(URL, body, {'Content-Type': 'application/json'}), timeout=timeout) as r: a = json.load(r)
    if a.get('error'): raise RuntimeError(str(a['error']))
    return a['result']

def listening():
    host, port = URL.split('//')[1].split(':')
    try: socket.create_connection((host, int(port)), 1).close(); return True
    except OSError: return False

def check():
    '''(AnkiConnect answered just now, why not)'''
    try: anki('version', 2); return True, ''
    except RuntimeError: return False, 'error'
    except Exception:
        if listening(): return False, 'addon'
        return False, 'addon' if subprocess.run(['pgrep', '-x', 'Anki'], capture_output=True).returncode == 0 else 'closed'
WHY = {'closed': 'Anki is closed.', 'addon': "Anki is open, but AnkiConnect doesn't answer.", 'error': 'AnkiConnect answered with an error.'}

# ---- jobs: one small file each, and a lock that macOS lets go of if this server dies
def job_path(i): return os.path.join(STATE, 'jobs', i + '.json')
def save(job):
    job['at'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    os.makedirs(os.path.dirname(p := job_path(job['id'])), exist_ok=True)
    with open(p + '.tmp', 'w') as f: json.dump(job, f, ensure_ascii=False)
    os.replace(p + '.tmp', p)
    for old in sorted(glob.glob(os.path.join(STATE, 'jobs', '*.json')), key=os.path.getmtime)[:-KEEP]: os.remove(old)
    return job

def lock():
    os.makedirs(STATE, exist_ok=True); f = open(os.path.join(STATE, 'lock'), 'a+')
    try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
    except OSError: f.close(); return None

def busy():
    if f := lock(): f.close(); return None
    try:
        with open(os.path.join(STATE, 'lock')) as f: return f.read().strip() or None
    except OSError: return None

def load(i):
    try:
        with open(job_path(i)) as f: job = json.load(f)
    except (OSError, ValueError): return None
    if job['state'] == 'adding' and busy() != i: job.update(state='failed', error='It stopped halfway. Send the cards again: none will be added twice.')
    return job

# ---- the package
def unpack(package):
    if len(package) > LIMIT * 4 // 3 + 4: raise Refused('The file is over 80 MB.')
    try: data = base64.b64decode(package, validate=True)
    except (binascii.Error, ValueError): raise Refused("The file didn't arrive whole.")
    return data

def fetch(name, sha):
    '''A file from INBOX: a plain one, no link, and exactly the bytes that were sent.'''
    try: fd = os.open(os.path.join(INBOX, name), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError: raise Refused("The file isn't on the Mac yet.")
    except OSError: raise Refused("The file on the Mac can't be opened.")
    with os.fdopen(fd, 'rb') as f:
        if not stat.S_ISREG(os.fstat(fd).st_mode): raise Refused("The file on the Mac can't be opened.")
        data = f.read(LIMIT + 1)
    if len(data) <= LIMIT and hashlib.sha256(data).hexdigest() != sha: raise Refused("The file didn't arrive whole.")
    return data

def inspect(data, deck, cards):
    '''Refuses everything that isn't exactly the website's cards.'''
    if len(data) > LIMIT: raise Refused('The file is over 80 MB.')
    try:
        z = zipfile.ZipFile(io.BytesIO(data)); names = z.namelist()
        if sum(i.file_size for i in z.infolist()) > 2 * LIMIT: raise Refused('The file is over 80 MB.')
        if [n for n in names if n.startswith('collection.')] != ['collection.anki2'] or z.testzip(): raise Refused("This isn't a file made by the cards website.")
        db = sqlite3.connect(':memory:'); db.deserialize(z.read('collection.anki2'))
        models, decks = (json.loads(x) for x in db.execute('select models, decks from col').fetchone())
        notes = db.execute('select guid, mid, flds from notes').fetchall(); used = {str(d) for d, in db.execute('select distinct did from cards')}
    except Refused: raise
    except Exception: raise Refused("This isn't a file made by the cards website.")
    if not models or any(m['name'] not in TYPES for m in models.values()): raise Refused('The file has another kind of card in it.')
    if any(d['name'] not in ('Default', deck) for d in decks.values()) or any(decks.get(d, {}).get('name') != deck for d in used): raise Refused('The file is for another deck.')
    have = set()
    for guid, mid, flds in notes:
        m = models.get(str(mid)); at = next((f['ord'] for f in m['flds'] if f['name'] == 'Key'), None) if m else None
        if at is None or not str(guid).startswith('ap-'): raise Refused('The file has a card in it that is not from the cards website.')
        have.add((flds.split('\x1f')[at], m['name']))
    if have != {(c['key'], c['type']) for c in cards}: raise Refused("The cards in the file aren't the cards that were asked for.")

# ---- adding
def look_up(cards):
    '''What is in Anki right now, one answer per card.'''
    out = []
    for c in cards:
        r = {'key': c['key'], 'ok': False, 'new': False, 'note': None, 'why': ''}; out.append(r)
        notes = anki('notesInfo', notes=anki('findNotes', query='"note:%s" "Key:%s"' % (c['type'], c['key'].replace('_', '\\_'))))
        if not notes: r['why'] = "It isn't in Anki."; continue
        r['note'] = notes[0]['noteId']
        sounds = [s for f in notes[0]['fields'].values() for s in re.findall(r'\[sound:([^\]]+)\]', f['value'])]
        if any(s not in anki('getMediaFilesNames', pattern=glob.escape(s)) for s in sounds): r['why'] = 'The card is there, but its sound is missing.'; continue
        r['ok'] = True
    return out

def finish(job, found, before, error=''):
    for r in found: r['new'] = r['note'] is not None and r['key'] not in before
    n = sum(r['ok'] for r in found); state = 'done' if n == len(found) else 'part' if n else 'failed'
    said = '' if state == 'done' else error or (f"{len(found) - n} of {len(found)} cards didn't get into Anki.")
    return save({**job, 'state': state, 'done': n, 'error': said, 'cards': found})

def failed(i, cards, why, note=False):
    job = {'id': i, 'state': 'failed', 'done': 0, 'total': len(cards), 'at': '', 'error': why, 'cards': [{'key': c['key'], 'ok': False, 'new': False, 'note': None, 'why': why} for c in cards]}
    return save(job) if note else {**job, 'at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}

def add(a):
    i, deck, cards, package = a.get('job'), a.get('deck'), a.get('cards'), a.get('package'); name, sha = a.get('file'), a.get('sha256')
    if not isinstance(i, str) or not JOB.fullmatch(i) or not isinstance(deck, str) or not deck.strip() or (package is None) == (name is None): raise ValueError('needs job, deck, cards, and either package or file')
    if not isinstance(package, str) if name is None else not (isinstance(name, str) and FILE.fullmatch(name) and isinstance(sha, str) and SHA.fullmatch(sha)): raise ValueError('package is base64; file is a bare name like u123.apkg, with its sha256')
    if not isinstance(cards, list) or not cards or not all(isinstance(c, dict) and isinstance(c.get('key'), str) and KEY.fullmatch(c['key']) and c.get('type') in TYPES for c in cards): raise ValueError('each card needs a key and an audioPrime type')
    cards = [{'key': c['key'], 'type': c['type']} for c in cards]
    if len({(c['key'], c['type']) for c in cards}) != len(cards): raise ValueError('a card is listed twice')
    held = lock()
    for _ in range(20):                                                                   # a status check holds the lock for an instant: that isn't another job
        if held or busy(): break
        time.sleep(.05); held = lock()
    if not held: return load(i) if busy() == i else failed(i, cards, BUSY)               # not saved: this must not hide the job that is running
    try:
        held.truncate(0); held.write(i); held.flush()
        last = load(i)
        if name and last and last['state'] == 'done' and {c['key'] for c in last['cards']} == {c['key'] for c in cards} and not os.path.lexists(os.path.join(INBOX, name)): return last      # its answer got lost
        try: data = fetch(name, sha) if name else unpack(package); inspect(data, deck, cards)
        except Refused as e: return failed(i, cards, str(e), last is None)
        ok, why = check()
        if not ok: return failed(i, cards, WHY[why], last is None)                        # an earlier result stays: those cards may well be in Anki
        try: found = look_up(cards)
        except Exception as e: return failed(i, cards, f"Anki didn't answer: {e}", last is None)
        was_new = {r['key'] for r in (last or {}).get('cards', []) if r['new']}; before = {r['key'] for r in found if r['note'] is not None} - was_new
        job = {'id': i, 'state': 'adding', 'done': 0, 'total': len(cards), 'error': '', 'cards': []}
        def end(*x):
            j = finish(job, *x)
            if name and j['state'] == 'done':                                             # until then a second try needs the file
                try: os.remove(os.path.join(INBOX, name))
                except OSError: pass
            return j
        if last and all(r['ok'] for r in found): return end(found, before)
        save(job); error = ''
        fd, path = tempfile.mkstemp(suffix='.apkg', prefix='audioprime-')
        try:
            with os.fdopen(fd, 'wb') as f: f.write(data)
            anki('importPackage', 300, path=path)
        except Exception as e: error = f'Anki stopped the import: {e}'
        finally: os.remove(path)
        try: return end(look_up(cards), before, error)
        except Exception as e: return save({**failed(i, cards, "Anki stopped answering, so I can't tell which cards arrived. Send them again: none will be added twice."), 'cards': []})
    finally: held.truncate(0); held.close()

def status(a):
    i = a.get('job')
    now = busy(); ok, why = check()
    if not ok and now and listening(): ok, why = True, ''                                # Anki answers nothing else during our own import
    return {'v': 1, 'anki': ok, 'why': why, 'busy': now, 'job': load(i) if isinstance(i, str) and JOB.fullmatch(i) else None}

# ---- MCP over stdin and stdout, one JSON message a line
CARD = {'type': 'object', 'properties': {'key': {'type': 'string'}, 'type': {'type': 'string', 'enum': list(TYPES)}}, 'required': ['key', 'type'], 'additionalProperties': False}
TOOLS = [
    {'name': 'anki_status', 'title': 'Is Anki connected?', 'description': 'Says whether Anki on this Mac answers right now, and how an earlier anki_add job went. Changes nothing.',
     'inputSchema': {'type': 'object', 'properties': {'job': {'type': 'string'}}, 'additionalProperties': False}, 'annotations': {'readOnlyHint': True, 'openWorldHint': False}},
    {'name': 'anki_add', 'title': 'Add cards to Anki', 'description': "Adds the audioPrime website's own cards to Anki on this Mac, from an .apkg the website made, then checks each one. Never deletes. The same card twice stays one card.",
     'inputSchema': {'type': 'object', 'properties': {'job': {'type': 'string'}, 'deck': {'type': 'string'}, 'cards': {'type': 'array', 'items': CARD, 'minItems': 1}, 'package': {'type': 'string', 'description': 'the .apkg, base64. Either this, or file and sha256'},
         'file': {'type': 'string', 'pattern': r'^u[0-9]{1,20}\.apkg$', 'description': f'the name of the .apkg in {INBOX}'}, 'sha256': {'type': 'string', 'pattern': '^[0-9a-f]{64}$'}}, 'required': ['job', 'deck', 'cards'], 'additionalProperties': False},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'idempotentHint': True, 'openWorldHint': False}}]

def answer(m):
    method, p = m.get('method'), m.get('params') or {}
    if method == 'initialize': return {'protocolVersion': p.get('protocolVersion', '2025-06-18'), 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'audioprime-anki', 'version': '1'}}
    if method == 'ping': return {}
    if method == 'tools/list': return {'tools': TOOLS}
    if method == 'tools/call':
        do = {'anki_status': status, 'anki_add': lambda a: {'v': 1, 'job': add(a)}}.get(p.get('name'))
        if not do: raise KeyError('no such tool')
        try: return {'content': [{'type': 'text', 'text': json.dumps(do(p.get('arguments') or {}), ensure_ascii=False)}]}
        except Exception as e: return {'content': [{'type': 'text', 'text': f'{type(e).__name__}: {e}'}], 'isError': True}
    raise KeyError(f'unknown method {method}')

APP = os.path.expanduser('~/Library/Application Support/Claude/claude_desktop_config.json')
def register(on, config=APP):
    with open(config) as f: c = json.load(f)
    servers = c.setdefault('mcpServers', {})
    if 'audioprime-anki' not in servers: shutil.copyfile(config, config + '.before-audioprime')      # keep the copy from before the helper
    servers.pop('audioprime-anki', None)
    if on:
        os.makedirs(STATE, exist_ok=True); os.makedirs(INBOX, 0o700, exist_ok=True); shutil.copyfile(os.path.abspath(__file__), os.path.join(STATE, 'server.py'))
        servers['audioprime-anki'] = {'command': shutil.which('python3'), 'args': [os.path.join(STATE, 'server.py')]}
    if not servers: del c['mcpServers']
    with open(config + '.tmp', 'w') as f: json.dump(c, f, indent=2, ensure_ascii=False)
    os.replace(config + '.tmp', config)

def main():
    if sys.argv[1:] in (['--install'], ['--remove']): register(sys.argv[1] == '--install'); print('Done. Restart the Claude app.'); return
    out = threading.Lock()
    def handle(m):
        try: r = {'result': answer(m)}
        except KeyError as e: r = {'error': {'code': -32601, 'message': str(e)}}
        except Exception as e: r = {'error': {'code': -32603, 'message': str(e)}}
        with out: sys.stdout.write(json.dumps({'jsonrpc': '2.0', 'id': m['id'], **r}, ensure_ascii=False) + '\n'); sys.stdout.flush()
    work = []
    for l in sys.stdin:                                                                    # a thread each, so that status answers while cards are added
        try: m = json.loads(l)
        except ValueError: continue
        if isinstance(m, dict) and 'id' in m and 'method' in m: t = threading.Thread(target=handle, args=(m,)); t.start(); work.append(t)
    for t in work: t.join()

if __name__ == '__main__': main()
