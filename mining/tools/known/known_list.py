"""Builds the known list from the cards that count right now. No Claude, no network.

    python3 known_list.py <private folder>                      write known-list.json, to-read.jsonl and changes.json
    python3 known_list.py <private folder> --add answers.jsonl  first store what Claude read on new or changed cards

Every word and expression in the Spanish on a counted card is known (RULES.md). A card counts while anki_export.py calls it
"known". Nothing is ever taken off a card here: when a card stops counting, its terms leave the list unless another counted card has them.
In the private folder (never in this repo):
  cards.json, decks.json   from anki_export.py --accept
  card-terms.json          {card id: {"text": fingerprint of the text that was read, "terms": [{term, type, meaning, line}]}}
  unknown.json             ["term", ...] marked "I don't know it" on the website. These always win. Copied from there, never changed here
  known-list.json          the result: one entry per term and meaning, with one Spanish line, card ids and deck ids
  to-read.jsonl            counted cards nobody has read yet, or whose text changed. Until read, a new card adds nothing
  changes.json             terms that came and went since the last list
"""
import argparse, collections, hashlib, json, os, re, sys
from anki_export import save

def fingerprint(card): return hashlib.sha1(json.dumps(card['text'], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
def same(term): return ' '.join(''.join(c if c.isalnum() or c == '+' else ' ' for c in term.lower()).split())   # ignores punctuation

def plain(card): return [re.sub(r'</?(u|b|strong)>', '', t) for t in card['text'].values()]

def check(rows, cards):
    '''What is wrong with Claude's answers. Nothing is stored unless this is empty.'''
    bad, ids = [], set()
    for r in rows:
        i = r.get('card_id')
        if i not in cards: bad.append(f'{i}: no such card'); continue
        if i in ids: bad.append(f'{i}: answered twice')
        ids.add(i); seen = set()
        if not r.get('terms') and not r.get('note'): bad.append(f'{i}: no terms and no note saying why')
        for x in r.get('terms', []):
            if set(x) != {'term', 'type', 'meaning', 'line'} or not all(isinstance(v, str) and v.strip() for v in x.values()): bad.append(f'{i}: needs term, type, meaning and line: {x}'); continue
            if x['type'] not in ('word', 'expression'): bad.append(f"{i}: type {x['type']}")
            if x['type'] == 'word' and ' ' in x['term']: bad.append(f"{i}: a word with a space: {x['term']}")
            if x['term'] != x['term'].strip() or x['term'][:1].isupper(): bad.append(f"{i}: capital or stray space: {x['term']}")
            if (x['term'], x['meaning']) in seen: bad.append(f"{i}: twice: {x['term']}")
            seen.add((x['term'], x['meaning']))
            if not any(' '.join(x['line'].split()) in ' '.join(t.split()) for t in plain(cards[i])): bad.append(f"{i}: the line isn't on the card: {x['line'][:60]}")
    return bad

def better(line):                                              # a line of normal length is the clearest example
    n = len(line.split()); return (not 4 <= n <= 16, abs(n - 8), line)

def build(cards, terms, decks, unknown=()):
    ids = {d['name']: d['id'] for d in decks}; no = {same(t) for t in unknown}; out = {}
    for i, c in cards.items():
        if c['state'] != 'known': continue
        for x in terms.get(i, {}).get('terms', []):
            if same(x['term']) in no: continue
            e = out.setdefault((x['type'], x['term'], x['meaning']), {'term': x['term'], 'type': x['type'], 'meaning': x['meaning'], 'line': x['line'], 'cards': [], 'decks': []})
            if better(x['line']) < better(e['line']): e['line'] = x['line']
            e['cards'].append(i)
            d = ids.get(c['deck'], c['deck'])
            if d not in e['decks']: e['decks'].append(d)
    return [out[k] for k in sorted(out, key=lambda k: (k[1], k[0], k[2]))]

def to_read(cards, terms):
    return [{'card_id': i, 'kind': c['kind'], 'why': 'text changed' if i in terms else 'new', **c['text']}
            for i, c in cards.items() if c['state'] == 'known' and terms.get(i, {}).get('text') != fingerprint(c)]

def main():
    p = argparse.ArgumentParser(); p.add_argument('folder'); p.add_argument('--add'); a = p.parse_args()
    at = lambda n: os.path.join(a.folder, n)
    load = lambda n, other: json.load(open(at(n))) if os.path.exists(at(n)) else other
    cards, decks, terms, old = load('cards.json', None), load('decks.json', []), load('card-terms.json', {}), load('known-list.json', [])
    if cards is None: sys.exit('No cards.json. Run anki_export.py --accept first.')
    if a.add:
        rows = [json.loads(l) for l in open(a.add) if l.strip()]; bad = check(rows, cards)
        if bad: sys.exit(f'{len(bad)} problems, nothing stored:\n' + '\n'.join(bad[:40]))
        have = collections.defaultdict(set)
        for t in terms.values():
            for x in t['terms']: have[x['term']].add(x['meaning'])
        for r in rows:
            for x in r.get('terms', []):
                if have[x['term']] and x['meaning'] not in have[x['term']]: print(f"new meaning, or only new wording? {x['term']}: {x['meaning']} | already there: {' / '.join(sorted(have[x['term']]))}")
            terms[r['card_id']] = {'text': fingerprint(cards[r['card_id']]), 'terms': r.get('terms', [])}
        save(at('card-terms.json'), terms)
    new, left = build(cards, terms, decks, load('unknown.json', [])), to_read(cards, terms)
    key = lambda e: (e['term'], e['type'], e['meaning'])
    was, now = {key(e) for e in old}, {key(e) for e in new}
    change = {'came': [dict(zip(('term', 'type', 'meaning'), k)) for k in sorted(now - was)], 'went': [dict(zip(('term', 'type', 'meaning'), k)) for k in sorted(was - now)]}
    save(at('known-list.json'), new); save(at('changes.json'), change)
    with open(at('to-read.jsonl'), 'w') as f: f.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in left)
    print(json.dumps({'entries': len(new), 'words': len({e['term'] for e in new if e['type'] == 'word'}), 'expressions': len({e['term'] for e in new if e['type'] == 'expression'}),
                      'came': len(change['came']), 'went': len(change['went']), 'cards_to_read': len(left)}, indent=1))

if __name__ == '__main__': main()
