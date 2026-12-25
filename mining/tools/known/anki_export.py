"""Reads a COPY of the Anki collection and says what changed since the last accepted run. No Claude, no network.

    python3 anki_export.py <private folder>            read, compare, write report.json (changes nothing else)
    python3 anki_export.py <private folder> --accept   the same, then make this run the one to compare with

The private folder holds the learner's cards. Never put it in this repo (work/ is git-ignored and fine for tests).
  cards.json   every card at the last accepted run     report.json   what changed since then
  decks.json   every deck with its counts, for the website's list of decks to choose from
  settings.json  {"decks": ["<deck id>", ...]}  the learner's choice on the website; without it, DECKS below
States: known = 21+ days and not suspended or being relearned; learning; new; suspended.
"""
import argparse, collections, html, json, os, re, shutil, sqlite3, sys, tempfile
ANKI = os.path.expanduser('~/Library/Application Support/Anki2/User 1/collection.anki2')
DECKS = ['1 Sentence Mining', '1.31 Spanish Vocab (1,000+ Words)', '1.2 Audio Sentence Mining']   # subdecks are included
KNOWN_DAYS = 21
# note type -> kind and {our name: Anki field}. The kinds are explained in RULES.md.
TARGET = ('target_word', {'sentence': 'Sentence', 'translation': 'Translation', 'target_word': 'Target Word', 'definitions': 'Definitions', 'notes': 'Notes'})
FORMATS = {
    'ES1Kv2': ('word_list', {'word': 'Word', 'meaning': 'Definition', 'sentence': 'Example Sentence', 'translation': 'Translation'}),
    'HowToSpanish': ('word_list', {'word': 'Spanish', 'meaning': 'English', 'note': 'English Clarification', 'sentence': 'Spanish Example1', 'translation': 'English Example1'}),
    'Basic': ('front_back', {'front': 'Front', 'back': 'Back'}),
    'Basic-bc581': ('front_back', {'front': 'Front', 'back': 'Back'}),
    'Migaku Spanish': TARGET, 'Migaku Spanish copy': TARGET,
    'Spanish Vocab in Context': ('phrase', {'sentence': 'Sentence', 'translation': 'Translation', 'phrase': 'Phrase', 'explanation': 'Explanation'}),
    'audioPrime listening': ('website', None),   # the website already knows what these teach
}

def text(s, marks=False):
    s = re.sub(r'\[sound:[^\]]*\]', ' ', s)
    s = re.sub(r'(?<=\S)\[[^\[\]]*,[^\[\]]*\]', '', s)          # Migaku's grammar notes: va[ir,verb,]
    if marks: s = re.sub(r'<(/?)(u|b|strong)(?:\s[^>]*)?>', '\x01\\1\\2\x02', s, flags=re.I)
    s = re.sub(r'<(?:br|/?p|/?div|/?li|/?ul|/?ol|/?h\d)\b[^>]*>', ' ', s, flags=re.I)
    s = html.unescape(re.sub(r'<[^>]*>', '', s)).replace('\x01', '<').replace('\x02', '>')
    return re.sub(r'\s+', ' ', re.sub(r'https?://\S+', ' ', s)).strip()

def state(queue, ctype, ivl):
    if queue == -1: return 'suspended'
    if ctype == 0: return 'new'
    return 'known' if ivl >= KNOWN_DAYS and ctype != 3 else 'learning'

def deck_list(rows, names, chosen):
    '''Every deck with cards in it or below it. Counts include its subdecks.'''
    n = collections.defaultdict(collections.Counter); odd = collections.defaultdict(set)
    for deck, kind, type_name, st in rows:
        parts = deck.split('::')
        for i in range(1, len(parts) + 1):
            d = '::'.join(parts[:i]); n[d]['cards'] += 1; n[d][st] += 1
            if kind is None: odd[d].add(type_name)
    ids = {v: k for k, v in names.items()}
    return [{'id': str(ids.get(d, d)), 'name': d, 'cards': c['cards'], **{k: c[k] for k in ('known', 'learning', 'new', 'suspended')},
             'chosen': d in chosen, 'new_formats': sorted(odd[d])} for d, c in sorted(n.items())]

def read(collection, decks=None):
    '''decks: names or ids. An id survives a rename.'''
    with tempfile.TemporaryDirectory() as tmp:
        for end in ('', '-wal'):                                # the original is only ever copied
            if os.path.exists(collection + end): shutil.copyfile(collection + end, f'{tmp}/c.anki2{end}')
        db = sqlite3.connect(f'{tmp}/c.anki2')
        db.create_collation('unicase', lambda a, b: (a.lower() > b.lower()) - (a.lower() < b.lower()))
        if db.execute('pragma quick_check').fetchone()[0] != 'ok': sys.exit('The copy is damaged (is Anki busy?). Nothing was changed.')
        names = {i: n.replace('\x1f', '::') for i, n in db.execute('select id, name from decks')}
        types = dict(db.execute('select id, name from notetypes'))
        fields = collections.defaultdict(list)
        for m, n in db.execute('select ntid, name from fields order by ntid, ord'): fields[m].append(n)
        by_id = {str(i): n for i, n in names.items()}
        decks = [by_id.get(d, d) for d in (DECKS if decks is None else decks)]
        gone = [d for d in decks if d not in names.values()]
        if gone: sys.exit(f'Deck not found: {gone}. Renamed? Nothing was changed.')   # else every card in it would look deleted
        out, unknown, rows = {}, collections.Counter(), []
        for cid, did, mid, flds, tags, q, t, ivl, lapses in db.execute('''select c.id, case when c.odid then c.odid else c.did end,
                n.mid, n.flds, n.tags, c.queue, c.type, c.ivl, c.lapses from cards c join notes n on n.id = c.nid order by c.id'''):
            deck = names.get(did, '?')
            kind, want = FORMATS.get(types[mid], (None, None))
            rows.append((deck, kind, types[mid], state(q, t, ivl)))
            if kind != 'website' and not any(deck == d or deck.startswith(d + '::') for d in decks): continue
            if kind is None: unknown[types[mid]] += 1
            f = dict(zip(fields[mid], flds.split('\x1f')))
            pairs = {k: f.get(v, '') for k, v in want.items()} if want else f
            body = {k: v for k, v in ((k, text(v, k in ('front', 'word'))) for k, v in pairs.items()) if v}
            out[str(cid)] = {'deck': deck, 'kind': kind or 'new format: ' + types[mid], 'text': body, 'tags': tags.split(),
                             'state': state(q, t, ivl), 'days': max(ivl, 0), 'lapses': lapses}
        db.close()
        return out, dict(unknown), deck_list(rows, names, decks)

def compare(old, new, decks=None):
    r = {k: [] for k in ('became_known', 'forgotten', 'suspended', 'deleted_or_moved', 'deck_not_chosen', 'text_changed', 'other')}
    for i in sorted(old.keys() | new.keys()):
        a, b = old.get(i), new.get(i)
        if b is None:
            on = decks is None or any(a['deck'] == d or a['deck'].startswith(d + '::') for d in decks)
            r['deleted_or_moved' if on else 'deck_not_chosen'].append(i); continue
        was, now = a['state'] if a else None, b['state']
        if was != now:
            if now == 'known': r['became_known'].append(i)
            elif was == 'known' and now == 'suspended': r['suspended'].append(i)
            elif was == 'known': r['forgotten'].append(i)
            else: r['other'].append(i)
        if a and a['text'] != b['text']: r['text_changed'].append(i)
    return r

def save(path, data):
    with open(path + '.tmp', 'w') as f: json.dump(data, f, ensure_ascii=False, indent=0)
    os.replace(path + '.tmp', path)

def main():
    p = argparse.ArgumentParser(); p.add_argument('folder'); p.add_argument('--accept', action='store_true'); p.add_argument('--collection', default=ANKI)
    a = p.parse_args(); os.makedirs(a.folder, exist_ok=True)
    last = os.path.join(a.folder, 'cards.json')
    old = json.load(open(last)) if os.path.exists(last) else {}
    choice = os.path.join(a.folder, 'settings.json')
    new, unknown, decks = read(a.collection, json.load(open(choice))['decks'] if os.path.exists(choice) else None)
    report = {'first_run': not old, 'states': dict(collections.Counter(c['state'] for c in new.values())), 'new_formats': unknown, **compare(old, new, [d['name'] for d in decks if d['chosen']])}
    save(os.path.join(a.folder, 'report.json'), report); save(os.path.join(a.folder, 'decks.json'), decks)
    if a.accept: save(last, new)
    print(json.dumps({k: len(v) if isinstance(v, list) else v for k, v in report.items()}, ensure_ascii=False, indent=1))

if __name__ == '__main__': main()
