"""The helper against a pretend AnkiConnect. With AUDIOPRIME_TEST_ANKI=http://127.0.0.1:<port> also against a real one:
use a separate, empty Anki on another port for that (README.md), never the learner's."""
import base64, hashlib, http.server, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time, unittest, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); SERVER = os.path.join(HERE, '..', 'server.py')
REAL = os.environ.get('AUDIOPRIME_TEST_ANKI'); assert not REAL or ':8765' not in REAL, "that's the learner's own Anki"

class Fake(http.server.BaseHTTPRequestHandler):
    notes, media, lose, slow, crash, imports = {}, set(), set(), 0, False, 0
    def log_message(self, *a): pass
    def do_POST(self):
        m = json.loads(self.rfile.read(int(self.headers['Content-Length']))); a, p, F = m['action'], m['params'], Fake; r = e = None
        if a == 'version': r = 6
        elif a == 'findNotes': k = re.search(r'"Key:(.+)"', p['query'])[1].replace('\\_', '_'); r = [F.notes[k][0]] if k in F.notes else []
        elif a == 'notesInfo': r = [{'noteId': n, 'fields': {'Key': {'value': k}, 'Audio': {'value': f'[sound:{s}]'}}} for k, (n, s) in F.notes.items() if n in p['notes']]
        elif a == 'getMediaFilesNames': r = [x for x in F.media if x == p['pattern']]
        elif a == 'importPackage':
            time.sleep(F.slow); F.imports += 1; import sqlite3
            z = zipfile.ZipFile(p['path']); db = sqlite3.connect(':memory:'); db.deserialize(z.read('collection.anki2'))
            for i, flds in db.execute('select id, flds from notes').fetchall():
                f = flds.split('\x1f')
                if f[2] not in F.lose: F.notes.setdefault(f[2], (i, f[4][7:-1]))
            F.media |= set(json.loads(z.read('media')).values())
            if F.crash: e = 'boom'
        b = json.dumps({'result': r, 'error': e}).encode(); self.send_response(200); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

class Client:
    def __init__(self, url, state):
        self.p = subprocess.Popen([sys.executable, SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env={**os.environ, 'AUDIOPRIME_ANKI_URL': url, 'AUDIOPRIME_ANKI_STATE': state, 'AUDIOPRIME_ANKI_INBOX': state + '/inbox'}); self.n = 0
        self.ask('initialize', protocolVersion='2025-06-18', capabilities={}, clientInfo={'name': 't', 'version': '1'})
    def send(self, method, **params): self.n += 1; self.p.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': self.n, 'method': method, 'params': params}) + '\n'); self.p.stdin.flush()
    def read(self): return json.loads(self.p.stdout.readline())
    def ask(self, method, **params): self.send(method, **params); return self.read()['result']
    def tool(self, name, **a): r = self.ask('tools/call', name=name, arguments=a); return r if r.get('isError') else json.loads(r['content'][0]['text'])
    def close(self, kill=False):
        if kill: self.p.kill()
        self.p.stdin.close(); self.p.wait(); self.p.stdout.close()

@unittest.skipUnless(shutil.which('node'), 'needs node')
class Server(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); Fake.notes, Fake.media, Fake.lose, Fake.slow, Fake.crash, Fake.imports = {}, set(), set(), 0, False, 0
        self.web = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Fake); threading.Thread(target=self.web.serve_forever, daemon=True).start()
        self.url = f'http://127.0.0.1:{self.web.server_port}'; self.c = Client(self.url, self.t.name)
    def tearDown(self): self.c.close(); self.web.shutdown(); self.web.server_close(); self.t.cleanup()
    def file(self, *keys, deck='audioPrime test', change=None):
        p = self.t.name + '/x.apkg'; subprocess.run(['node', HERE + '/make_test.js', p, deck, *keys], check=True)
        with open(p, 'rb') as f: b = f.read()
        return base64.b64encode(change(b) if change else b).decode()
    def add(self, job, *keys, **o):
        a = dict(job=job, deck='audioPrime test', cards=[{'key': k, 'type': 'audioPrime listening'} for k in keys], package=self.file(*keys)); a.update(o); return a

    def test_tools(self):
        self.assertEqual([(t['name'], t['annotations']['readOnlyHint']) for t in self.c.ask('tools/list')['tools']], [('anki_status', True), ('anki_add', False)])
        self.assertEqual(self.c.tool('anki_status'), {'v': 1, 'anki': True, 'why': '', 'busy': None, 'job': None})

    def test_add_then_the_same_again(self):
        j = self.c.tool('anki_add', **self.add('u1', 'test-1', 'test_2'))['job']
        self.assertEqual((j['state'], j['done'], j['total'], j['error'], [c['new'] for c in j['cards']]), ('done', 2, 2, '', [True, True]))
        self.assertEqual(self.c.tool('anki_status', job='u1')['job'], j)
        again = self.c.tool('anki_add', **self.add('u1', 'test-1', 'test_2'))['job']; self.assertEqual((again['state'], Fake.imports), ('done', 1))
        other = self.c.tool('anki_add', **self.add('u2', 'test-1'))['job']; self.assertEqual((other['state'], other['cards'][0]['new'], len(Fake.notes)), ('done', False, 2))

    def test_what_is_really_in_anki_counts(self):
        Fake.lose = {'test-2'}; j = self.c.tool('anki_add', **self.add('u1', 'test-1', 'test-2'))['job']
        self.assertEqual((j['state'], j['done'], j['cards'][1]['why']), ('part', 1, "It isn't in Anki."))
        Fake.lose = set(); j = self.c.tool('anki_add', **self.add('u1', 'test-1', 'test-2'))['job']; self.assertEqual((j['state'], [c['new'] for c in j['cards']]), ('done', [True, True]))
        Fake.crash = True; j = self.c.tool('anki_add', **self.add('u3', 'test-3'))['job']; self.assertEqual(j['state'], 'done')
        Fake.media.clear(); Fake.lose = {'x'}; Fake.notes['test-4'] = (4, 'gone.mp3')
        self.assertIn('sound', self.c.tool('anki_add', **self.add('u4', 'test-4'))['job']['cards'][0]['why'])

    def test_one_at_a_time_and_status_meanwhile(self):
        Fake.slow = 1.5; a, b = self.add('u1', 'test-1'), self.add('u2', 'test-2'); second = Client(self.url, self.t.name)
        self.c.send('tools/call', name='anki_add', arguments=a); time.sleep(.6)
        s = second.tool('anki_status', job='u1'); self.assertEqual((s['anki'], s['busy'], s['job']['state']), (True, 'u1', 'adding'))
        self.assertEqual(second.tool('anki_add', **b)['job']['error'], 'Still adding the last cards.'); self.assertIsNone(second.tool('anki_status', job='u2')['job'])
        self.assertEqual(json.loads(self.c.read()['result']['content'][0]['text'])['job']['state'], 'done'); self.assertIsNone(second.tool('anki_status')['busy']); second.close()

    def test_status_checks_never_look_like_a_job(self):
        a, n = self.add('u0', 'test-1'), 40
        for i in range(n): self.c.send('tools/call', name='anki_status', arguments={}); self.c.send('tools/call', name='anki_add', arguments={**a, 'job': f'u{i}', 'package': 'AAAA'}); self.assertEqual(len([self.c.read(), self.c.read()]), 2)
        for i in range(n): self.assertNotIn('Still adding', (self.c.tool('anki_status', job=f'u{i}')['job'] or {'error': 'Still adding'})['error'])

    def test_a_helper_that_dies_halfway(self):
        Fake.slow = 1.5; d = Client(self.url, self.t.name); d.send('tools/call', name='anki_add', arguments=self.add('u1', 'test-1')); time.sleep(.6); d.close(kill=True)
        s = self.c.tool('anki_status', job='u1'); self.assertEqual((s['busy'], s['job']['state']), (None, 'failed'))

    def test_refuses_anything_else(self):
        ok = self.add('u1', 'test-1')
        def edit(find, put):
            def go(b):
                z, out = zipfile.ZipFile(io.BytesIO(b)), io.BytesIO()
                with zipfile.ZipFile(out, 'w') as n:
                    for i in z.namelist(): n.writestr(i, z.read(i).replace(find, put) if i == 'collection.anki2' else z.read(i))
                return out.getvalue()
            return go
        for bad in ({'package': self.file('test-1', change=edit(b'ap-none', b'zz-none'))}, {'package': self.file('test-1', change=edit(b'audioPrime listening', b'audioPrime listeninX'))},
                    {'package': self.file('test-1', deck='1 Sentence Mining')}, {'package': self.file('test-1', 'test-2')}, {'package': 'AAAA'}, {'package': '!'}):
            j = self.c.tool('anki_add', **{**ok, **bad})['job']; self.assertEqual(j['state'], 'failed', bad.keys()); self.assertTrue(j['error'].endswith('.'))
        self.assertTrue(self.c.tool('anki_add', **{**ok, 'cards': [{'key': 'a" OR deck:*', 'type': 'audioPrime listening'}]})['isError'])
        self.assertTrue(self.c.tool('anki_add', **{**ok, 'job': '../x'})['isError']); self.assertEqual(Fake.imports, 0)

    def inbox(self, name, *keys, **o):
        b = base64.b64decode(self.file(*keys)); os.makedirs(self.t.name + '/inbox', exist_ok=True); p = f'{self.t.name}/inbox/{name}'
        with open(p, 'wb') as f: f.write(b)
        a = {**self.add(name[:-5], *keys), 'file': name, 'sha256': hashlib.sha256(b).hexdigest()}; del a['package']; return p, {**a, **o}

    def test_a_file_from_the_inbox(self):
        p, a = self.inbox('u7.apkg', 'test-1', 'test-2'); Fake.lose = {'test-2'}
        self.assertEqual(self.c.tool('anki_add', **a)['job']['state'], 'part'); self.assertTrue(os.path.exists(p), 'a second try needs it')
        Fake.lose = set(); j = self.c.tool('anki_add', **a)['job']; self.assertEqual((j['state'], j['done']), ('done', 2)); self.assertFalse(os.path.exists(p))
        self.assertEqual((self.c.tool('anki_add', **a)['job'], Fake.imports), (j, 2))      # asked again after its answer got lost
        p, a = self.inbox('u8.apkg', 'test-3'); c = Client('http://127.0.0.1:9', self.t.name); self.assertEqual(c.tool('anki_add', **a)['job']['state'], 'failed'); c.close(); self.assertTrue(os.path.exists(p))

    def test_refuses_other_files(self):
        p, a = self.inbox('u7.apkg', 'test-1'); add = lambda **o: self.c.tool('anki_add', **{**a, **o})
        for bad in ({'file': '../u7.apkg'}, {'file': p}, {'file': 'x.apkg'}, {'file': 'u7.apkg\n'}, {'sha256': 'x'}, {'sha256': None}, {'package': self.file('test-1')}, {'file': None}): self.assertTrue(add(**bad).get('isError'), bad.keys())
        self.assertIn('whole', add(sha256='0' * 64)['job']['error']); self.assertIn('yet', add(file='u9.apkg')['job']['error'])
        os.symlink(p, self.t.name + '/inbox/u5.apkg'); self.assertIn('opened', add(file='u5.apkg')['job']['error'])
        os.mkfifo(self.t.name + '/inbox/u6.apkg'); self.assertIn('opened', add(file='u6.apkg')['job']['error'])
        self.assertIn('asked for', add(cards=[{'key': 'test-2', 'type': 'audioPrime listening'}])['job']['error']); self.assertTrue(os.path.exists(p)); self.assertEqual(Fake.imports, 0)

    def test_register_keeps_the_rest(self):
        sys.path.insert(0, os.path.join(HERE, '..')); import server; server.STATE, server.INBOX = self.t.name + '/s', self.t.name + '/i'; f = self.t.name + '/c.json'
        def now():
            with open(f) as x: return json.load(x)
        with open(f, 'w') as x: x.write('{"preferences": {"a": 1}}')
        server.register(True, f); self.assertEqual(now()['preferences'], {'a': 1}); self.assertTrue(os.path.isdir(server.INBOX)); self.assertTrue(os.path.exists(now()['mcpServers']['audioprime-anki']['args'][0]))
        server.register(False, f); self.assertEqual(now(), {'preferences': {'a': 1}})

    def test_closed(self):
        c = Client('http://127.0.0.1:9', self.t.name); t = time.time(); s = c.tool('anki_status'); self.assertFalse(s['anki']); self.assertIn(s['why'], ('closed', 'addon')); self.assertLess(time.time() - t, 3)
        self.assertEqual(c.tool('anki_add', **self.add('u1', 'test-1'))['job']['state'], 'failed'); c.close()

    @unittest.skipUnless(REAL, 'no separate Anki given')
    def test_real_anki(self):
        import urllib.request
        def ac(action, **p):
            with urllib.request.urlopen(urllib.request.Request(REAL, json.dumps({'action': action, 'version': 6, 'params': p}).encode())) as r: a = json.load(r)
            self.assertIsNone(a['error']); return a['result']
        self.assertIn('/base/', ac('getMediaDirPath')); k = f'test-{int(time.time())}'; c = Client(REAL, self.t.name + '/real'); self.addCleanup(c.close)
        conf = ac('getDeckConfig', deck='Default'); conf['new']['perDay'] = 7; ac('saveDeckConfig', config=conf); decks = ac('deckNames')
        j = c.tool('anki_add', **self.add('r1', k, k + '_b'))['job']; self.assertEqual((j['state'], [x['new'] for x in j['cards']]), ('done', [True, True]), j)
        n = ac('notesInfo', notes=[j['cards'][0]['note']])[0]; self.assertEqual((n['tags'], n['modelName']), (['audioPrime::batch-00'], 'audioPrime listening'))
        self.assertEqual(set(ac('deckNames')) - set(decks) - {'audioPrime test'}, set()); self.assertEqual(ac('getDeckConfig', deck='Default')['new']['perDay'], 7, 'the learner\'s deck options changed')
        card = ac('findCards', query=f'nid:{n["noteId"]}'); ac('setDueDate', cards=card, days='30!'); ac('changeDeck', cards=card, deck='Moved'); before = ac('cardsInfo', cards=card)[0]
        j = c.tool('anki_add', **self.add('r2', k))['job']; self.assertEqual((j['state'], j['cards'][0]['new'], j['cards'][0]['note']), ('done', False, n['noteId']))
        after = ac('cardsInfo', cards=card)[0]; self.assertEqual([after[x] for x in ('interval', 'due', 'deckName')], [before[x] for x in ('interval', 'due', 'deckName')]); self.assertEqual(before['interval'], 30)

if __name__ == '__main__': unittest.main()
