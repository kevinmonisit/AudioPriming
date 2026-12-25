import json, os, subprocess, sys, tempfile, unittest
from unittest import mock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import sync

def git(cwd, *a): return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()
def card(state='known'): return {'state': state, 'kind': 'front_back', 'deck': 'Mine', 'text': {'front': 'hola'}}

class Sync(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); t = self.t.name; self.f = t + '/clone'
        git(t, 'init', '-q', '--bare', '-b', 'main', 'hub.git'); git(t, 'clone', '-q', 'hub.git', 'clone')
        for k, v in (('user.email', 'a@example.com'), ('user.name', 'a')): git(self.f, 'config', k, v)
        self.write({str(i): card() for i in range(10)}); git(self.f, 'add', '-A'); git(self.f, 'commit', '-qm', 'x'); git(self.f, 'push', '-q', 'origin', 'HEAD:main')
    def tearDown(self): self.t.cleanup()
    def write(self, cards): json.dump(cards, open(self.f + '/cards.json', 'w'))
    def hub(self, name): return json.loads(git(self.t.name + '/hub.git', 'show', 'main:' + name))
    def go(self, cards):
        def run(*cmd, cwd=None, real=sync.run):
            if 'anki_export.py' in cmd[1]: return self.write(cards)
            if 'known_list.py' in cmd[1]: return '{"entries": 1}'
            return real(*cmd, cwd=cwd)
        with mock.patch.object(sync, 'run', run): return sync.git_run(self.f, '/none')

    def test_sends_only_when_something_changed(self):
        new = {str(i): card('learning' if i == 0 else 'known') for i in range(10)}
        self.assertTrue(self.go(new).startswith('sent')); self.assertEqual(self.hub('cards.json')['0']['state'], 'learning')
        self.assertEqual(self.go(new), 'nothing new')

    def test_a_broken_copy_is_refused_and_reported_once(self):
        self.go({str(i): card() for i in range(11)})
        self.assertIn('stopped counting', self.go({'0': card()})); self.assertEqual(len(self.hub('cards.json')), 11)
        self.assertIn('stopped counting', self.hub('status.json')['error'])
        n = git(self.f, 'rev-list', '--count', 'HEAD'); self.go({'0': card()}); self.assertEqual(git(self.f, 'rev-list', '--count', 'HEAD'), n)

    def test_keeps_what_claude_pushed(self):
        t = self.t.name; git(t, 'clone', '-q', 'hub.git', 'claude'); c = t + '/claude'
        open(c + '/card-terms.json', 'w').write('{"1": 1}'); git(c, 'add', '-A')
        git(c, '-c', 'user.email=b@example.com', '-c', 'user.name=b', 'commit', '-qm', 'y'); git(c, 'push', '-q', 'origin', 'HEAD:main')
        self.go({str(i): card() for i in range(11)}); self.assertEqual(self.hub('card-terms.json'), {'1': 1})

    def test_waits_for_anki(self):
        p = self.t.name + '/c'; open(p, 'w').close(); now = os.path.getmtime(p)
        self.assertEqual([sync.ready(p, now + 5, True), sync.ready(p, now + 5, False), sync.ready(p, now + sync.QUIET + 1, True)], [False, True, True])

if __name__ == '__main__': unittest.main()
