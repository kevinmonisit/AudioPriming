import os, sqlite3, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import anki_export as x

def card(state, **text): return {'state': state, 'text': text, 'deck': 'Mine'}

class Export(unittest.TestCase):
    def test_text(self):
        self.assertEqual(x.text('<p>¿Cómo le[él,pron,] va[ir,verb,]?</p>[sound:a.mp3]'), '¿Cómo le va?')
        self.assertEqual(x.text('<span style="a">Clara <u>llevaba</u> quince</span>', True), 'Clara <u>llevaba</u> quince')

    def test_state(self):
        self.assertEqual([x.state(2, 2, 21), x.state(2, 2, 20), x.state(-1, 2, 90), x.state(1, 3, 40), x.state(0, 0, 0)],
                         ['known', 'learning', 'suspended', 'learning', 'new'])

    def test_compare(self):
        old = {'1': card('learning'), '2': card('known'), '3': card('known'), '4': card('known'), '5': card('known', front='a')}
        new = {'1': card('known'), '2': card('learning'), '3': card('suspended'), '5': card('known', front='b'), '6': card('new')}
        r = x.compare(old, new)
        self.assertEqual(r, {'became_known': ['1'], 'forgotten': ['2'], 'suspended': ['3'], 'deleted_or_moved': ['4'], 'deck_not_chosen': [], 'text_changed': ['5'], 'other': ['6']})

    def test_a_deck_turned_off_is_not_a_deleted_card(self):
        r = x.compare({'1': card('known')}, {}, ['Another'])
        self.assertEqual((r['deck_not_chosen'], r['deleted_or_moved']), (['1'], []))

    def test_read(self):
        with tempfile.TemporaryDirectory() as t:
            f = t + '/c'; db = sqlite3.connect(f)
            db.executescript('''create table decks(id,name); create table notetypes(id,name); create table fields(ntid,name,ord);
              create table notes(id,mid,flds,tags); create table cards(id,nid,did,odid,queue,type,ivl,lapses);
              insert into decks values(1,'Mine'),(2,'Mine\x1fSub'),(3,'Other'); insert into notetypes values(1,'Basic'),(2,'Odd'),(3,'audioPrime listening');
              insert into fields values(1,'Front',0),(1,'Back',1),(2,'A',0),(3,'Key',0);
              insert into notes values(1,1,'uno\x1fone',''),(2,2,'dos',''),(3,3,'c01','');
              insert into cards values(10,1,1,0,2,2,30,0),(11,2,2,0,2,2,30,0),(12,1,3,0,2,2,30,0),(13,3,3,0,2,2,5,0),(14,1,3,1,2,2,30,0);''')
            db.commit(); db.close()
            cards, odd, decks = x.read(f, ['1'])
            self.assertEqual(set(cards), {'10', '11', '13', '14'})      # subdeck, website card anywhere, card lent to a filtered deck
            self.assertEqual(odd, {'Odd': 1}); self.assertEqual(cards['10']['text'], {'front': 'uno', 'back': 'one'})
            mine = next(d for d in decks if d['name'] == 'Mine')
            self.assertEqual((mine['id'], mine['cards'], mine['known'], mine['chosen'], mine['new_formats']), ('1', 3, 3, True, ['Odd']))
            with self.assertRaises(SystemExit): x.read(f, ['Renamed'])

if __name__ == '__main__': unittest.main()
