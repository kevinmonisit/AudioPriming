import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import known_list as k

def card(state='known', deck='Mine', **text): return {'state': state, 'kind': 'front_back', 'deck': deck, 'text': text or {'front': 'Le duele la mano.'}}
def term(term, meaning, line='Le duele la mano.', type='word'): return {'term': term, 'type': type, 'meaning': meaning, 'line': line}
DECKS = [{'name': 'Mine', 'id': '1'}, {'name': 'Mine::Sub', 'id': '2'}]
HAND, BRO = term('mano', 'hand'), term('mano', 'bro', 'Quizás está suscrito, mano.')

class KnownList(unittest.TestCase):
    def test_one_entry_per_meaning_with_its_cards_and_decks(self):
        r = k.build({'1': card(), '2': card(deck='Mine::Sub'), '3': card()}, {'1': {'terms': [HAND]}, '2': {'terms': [HAND]}, '3': {'terms': [BRO]}}, DECKS)
        self.assertEqual([(e['meaning'], e['cards'], e['decks']) for e in r], [('bro', ['3'], ['1']), ('hand', ['1', '2'], ['1', '2'])])

    def test_a_card_that_stops_counting_only_keeps_what_another_card_has(self):
        terms = {'1': {'terms': [HAND, term('doler', 'to hurt')]}, '2': {'terms': [HAND]}}
        for state in ('learning', 'suspended', 'new'):
            self.assertEqual([e['term'] for e in k.build({'1': card(state), '2': card()}, terms, DECKS)], ['mano'])
        self.assertEqual([e['term'] for e in k.build({'2': card()}, terms, DECKS)], ['mano'])      # card deleted

    def test_i_dont_know_it_wins(self):
        self.assertEqual(k.build({'1': card()}, {'1': {'terms': [HAND, term('¿o no?', 'right?', type='expression')]}}, DECKS, ['Mano', 'o no']), [])

    def test_new_and_changed_cards_are_read(self):
        same, old, new, young = card(), card(front='antes'), card(front='nuevo'), card('learning')
        terms = {'1': {'text': k.fingerprint(same), 'terms': []}, '2': {'text': 'x', 'terms': []}}
        self.assertEqual([(r['card_id'], r['why']) for r in k.to_read({'1': same, '2': old, '3': new, '4': young}, terms)], [('2', 'text changed'), ('3', 'new')])

    def test_check(self):
        good = {'card_id': '1', 'terms': [HAND]}
        self.assertEqual(k.check([good], {'1': card()}), [])
        for bad in ({'card_id': '9', 'terms': [HAND]}, {'card_id': '1', 'terms': []}, {'card_id': '1', 'terms': [BRO]}, {'card_id': '1', 'terms': [HAND, HAND]},
                    {'card_id': '1', 'terms': [term('la mano', 'hand')]}, {'card_id': '1', 'terms': [{**HAND, 'status': 'target'}]}):
            self.assertEqual(len(k.check([bad], {'1': card()})), 1, bad)

if __name__ == '__main__': unittest.main()
