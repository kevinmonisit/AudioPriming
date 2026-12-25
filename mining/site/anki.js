// Builds an Anki deck package (.apkg: a zip holding a small SQLite database and the sound files).
// No libraries. Works in the browser and in Node (see make_apkg.js).
(function (root) {
const enc = new TextEncoder(), PAGE = 4096;
const cat = a => { const n = a.reduce((s, x) => s + x.length, 0), o = new Uint8Array(n); let p = 0; for (const x of a) { o.set(x, p); p += x.length } return o };

// ---- SQLite: just enough to write new tables and one-page indexes
function varint(v) {                       // big-endian, 7 bits a byte (values here stay below 2^53)
  const b = [v % 128]; v = Math.floor(v / 128);
  while (v > 0) { b.unshift(v % 128 + 128); v = Math.floor(v / 128) }
  return b;
}
function intBytes(v, n) { const o = new Array(n); let x = v < 0 ? BigInt(v) + (1n << BigInt(8 * n)) : BigInt(v); for (let i = n - 1; i >= 0; i--) { o[i] = Number(x & 255n); x >>= 8n } return o }
function record(cols) {
  const types = [], body = [];
  for (const c of cols) {
    if (c === null) types.push(0);
    else if (typeof c === 'number') {
      if (c === 0) types.push(8); else if (c === 1) types.push(9);
      else { const [t, n] = c >= -128 && c < 128 ? [1, 1] : c >= -32768 && c < 32768 ? [2, 2] : c >= -8388608 && c < 8388608 ? [3, 3] : c >= -2147483648 && c < 2147483648 ? [4, 4] : [5, 6]; types.push(t); body.push(Uint8Array.from(intBytes(c, n))) }
    } else { const b = enc.encode(c); types.push(b.length * 2 + 13); body.push(b) }
  }
  const head = types.flatMap(varint); let h = head.length + 1; if (h > 127) h++;
  return cat([Uint8Array.from([...varint(h), ...head]), ...body]);
}
function sqlite(tables, indexes) {
  const pages = [null];                    // page n is pages[n-1]; page 1 is written last
  const add = p => (pages.push(p), pages.length);
  const leafPage = (cells, type, first) => {
    const p = new Uint8Array(PAGE), h = first ? 100 : 0; let end = PAGE, ptr = h + 8;
    for (const c of cells) { end -= c.length; p.set(c, end); p[ptr++] = end >> 8; p[ptr++] = end & 255 }
    if (ptr > end) throw Error('page overflow');
    p[h] = type; p[h + 3] = cells.length >> 8; p[h + 4] = cells.length & 255; p[h + 5] = end >> 8; p[h + 6] = end & 255;
    return p;
  };
  const cell = (rowid, rec) => {           // long rows continue on overflow pages
    const U = PAGE, max = U - 35, min = Math.floor((U - 12) * 32 / 255) - 23, P = rec.length;
    const headB = Uint8Array.from([...varint(P), ...varint(rowid)]);
    if (P <= max) return cat([headB, rec]);
    let k = min + (P - min) % (U - 4); if (k > max) k = min;
    const parts = []; for (let i = k; i < P; i += U - 4) parts.push(rec.subarray(i, i + U - 4));
    let next = 0;
    for (let i = parts.length - 1; i >= 0; i--) { const p = new Uint8Array(PAGE); p.set(intBytes(next, 4)); p.set(parts[i], 4); next = add(p) }
    return cat([headB, rec.subarray(0, k), Uint8Array.from(intBytes(next, 4))]);
  };
  const tableRoot = rows => {
    const leaves = []; let cur = [], size = 8;
    for (const [id, cols] of rows) { const c = cell(id, record(cols)); if (size + c.length + 2 > PAGE) { leaves.push(cur); cur = []; size = 8 } cur.push([id, c]); size += c.length + 2 }
    leaves.push(cur);
    let level = leaves.map(l => [l.length ? l[l.length - 1][0] : 0, add(leafPage(l.map(x => x[1]), 13))]);
    while (level.length > 1) {             // parent pages
      const up = [];
      for (let i = 0; i < level.length; i += 300) {
        const g = level.slice(i, i + 300), last = g[g.length - 1], p = new Uint8Array(PAGE); let end = PAGE, ptr = 12;
        for (const [id, no] of g.slice(0, -1)) { const c = Uint8Array.from([...intBytes(no, 4), ...varint(id)]); end -= c.length; p.set(c, end); p[ptr++] = end >> 8; p[ptr++] = end & 255 }
        p[0] = 5; p[3] = (g.length - 1) >> 8; p[4] = (g.length - 1) & 255; p[5] = end >> 8; p[6] = end & 255; p.set(intBytes(last[1], 4), 8);
        up.push([last[0], add(p)]);
      }
      level = up;
    }
    return level[0][1];
  };
  const schema = [];
  for (const t of tables) schema.push(['table', t.name, t.name, tableRoot(t.rows), t.sql]);
  for (const x of indexes) {
    const rows = x.keys.slice().sort((a, b) => { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] - b[i]; return 0 });
    schema.push(['index', x.name, x.table, add(leafPage(rows.map(k => { const r = record(k); return cat([Uint8Array.from(varint(r.length)), r]) }), 10)), x.sql]);
  }
  const p1 = leafPage(schema.map((s, i) => cell(i + 1, record(s))), 13, true);
  p1.set(enc.encode('SQLite format 3\0')); p1.set([PAGE >> 8, PAGE & 255, 1, 1, 0, 64, 32, 32], 16);
  const u32 = (o, v) => p1.set(intBytes(v, 4), o);
  u32(24, 1); u32(28, pages.length); u32(40, 1); u32(44, 4); u32(56, 1); u32(92, 1); u32(96, 3040000);
  pages[0] = p1; return cat(pages);
}

// ---- zip, without compression (the sound files are already small)
const CRC = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n >>> 0 });
const crc32 = b => { let c = 0xFFFFFFFF; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0 };
function zip(files) {
  const le = (v, n) => Array.from({ length: n }, (_, i) => Math.floor(v / 2 ** (8 * i)) % 256), out = [], dir = []; let at = 0;
  const day = (2026 - 1980) << 9 | 12 << 5 | 24;
  for (const [name, data] of files) {
    const n = enc.encode(name), h = [...le(20, 2), ...le(0x800, 2), ...le(0, 2), ...le(0, 2), ...le(day, 2), ...le(crc32(data), 4), ...le(data.length, 4), ...le(data.length, 4), ...le(n.length, 2), ...le(0, 2)];
    const local = cat([Uint8Array.from([80, 75, 3, 4, ...h]), n, data]);
    dir.push(cat([Uint8Array.from([80, 75, 1, 2, ...le(20, 2), ...h, ...le(0, 2), ...le(0, 2), ...le(0, 2), ...le(0, 4), ...le(at, 4)]), n])); out.push(local); at += local.length;
  }
  const d = cat(dir); return cat([...out, d, Uint8Array.from([80, 75, 5, 6, 0, 0, 0, 0, ...le(files.length, 2), ...le(files.length, 2), ...le(d.length, 4), ...le(at, 4), 0, 0])]);
}

// ---- the card
// Set for good before the first import: once Anki has cards, a new field would stop it from updating them. "More" holds the screenshot and the conversation, on cards that have them.
const FIELDS = ['Label', 'ID', 'Key', 'Word', 'Audio', 'Wave', 'Line', 'Meaning', 'English', 'Context', 'Note', 'Source', 'More'], MODEL = 1766534400123;
const FRONT = '<div class="ap"><div class="snd">{{Audio}}</div>{{Wave}}</div>';
const BACK = '{{FrontSide}}<div class="ap back"><p class="line" lang="es">{{Line}}</p><p class="mean"><b lang="es">{{Word}}</b>: {{Meaning}}</p><p>{{English}}</p>{{#Context}}<p class="soft">{{Context}}</p>{{/Context}}{{#Note}}<p class="note">{{Note}}</p>{{/Note}}{{#More}}<div class="soft">{{More}}</div>{{/More}}<p class="src">@ID@<span>{{Source}}</span></p></div>';
const CSS = '.ap .en{display:none}.ap.eng .en{display:block;color:#566c6d}.tap{font:500 16px system-ui,sans-serif;color:#086e6b;background:none;border:1.5px solid;border-radius:22px;min-height:44px;padding:0 18px;margin-top:8px}.nightMode .ap.eng .en{color:#a6babb}.nightMode .tap{color:#6fe0d6}.card{font:18px/1.5 system-ui,sans-serif;color:#12201f;background:#fff;text-align:center;padding:12px}.ap{max-width:620px;margin:0 auto}.ap p{margin:.55em 0}.wave{width:100%;height:72px;color:#a9c4c3}.wave .on{color:#097f7c}.back{border-top:1px solid #d5e5e4;margin-top:14px}.line{font-size:24px;font-weight:600;line-height:1.35}.line mark{background:#ffd23e;color:inherit;border-radius:4px;padding:0 3px}.soft,.src{color:#566c6d;font-size:16px}.src{font-size:13px;line-height:1.4;display:flex;justify-content:center;align-items:center;gap:12px;text-align:start}.id{flex:none;font-size:17px;font-weight:700;line-height:41px;color:#086e6b;text-decoration:none;border:1.5px solid;border-radius:22px;padding:0 14px}.note{color:#086e6b;font-size:16px}.talk{text-align:start;margin-top:14px}.talk p{color:#12201f;padding-left:22px;text-indent:-22px}.talk p.on,.talk p.on *,.talk small{text-indent:0}.talk .da{display:inline-block;width:22px;text-indent:0}.ap img{max-width:100%;height:auto;border-radius:8px}.talk small{display:block;color:#566c6d;font-size:14px}.talk .me{font-weight:600}.talk .me small{font-weight:400}.talk mark{background:#ffd23e;color:inherit;border-radius:4px;padding:0 3px}.nightMode .card,.card.nightMode{color:#ebf4f3;background:#101617}.nightMode .wave{color:#50686a}.nightMode .wave .on{color:#2ec4bb}.nightMode .line mark,.nightMode .talk mark{background:#8a5a00}.nightMode .talk p{color:#ebf4f3}.nightMode .talk small{color:#a6babb}.nightMode .soft,.nightMode .src{color:#a6babb}.nightMode .note,.nightMode .id{color:#6fe0d6}.nightMode .back{border-color:#2d3e41}';
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
function wave(c) {
  const n = c.wave.length, on = i => c.mark.some(([a, b]) => (i + 1) / n > a && i / n < b);
  const bars = f => c.wave.map((h, i) => on(i) === f ? `M${i * 6 + 2} ${35 - Math.round(h * .33)}V${37 + Math.round(h * .33)}` : '').join('');
  return `<svg class="wave" viewBox="0 0 ${n * 6} 72" preserveAspectRatio="none"><path d="${bars(false)}" stroke="currentColor" stroke-width="3"/><g class="on"><path d="${bars(true)}" stroke="currentColor" stroke-width="3"/></g></svg>`;
}
// the line, with the new words marked, and a new line with a dash where the other person starts talking
function line(c) {
  const two = c.turns?.length, out = c.text.map(([w, h], i) => (two && c.turns.includes(i) ? '<br>\u2014' : '') + (h ? `<mark>${esc(w)}</mark>` : esc(w))).join(' ').replace(/<\/mark> <mark>/g, ' ');
  return (two ? '\u2014' : '') + out;
}
// the conversation around the line, a dash for each new speaker, English under each part
function talk(c) {
  return `<div class="talk">${c.talk.map(t => t.gap ? '<p class="on">\u2026</p>' : `<p class="${[t.me && 'me', !t.new && 'on'].filter(Boolean).join(' ')}"><span lang="es">${t.new ? '<span class="da">\u2014 </span>' : ''}${t.runs ? t.runs.map(([w, h]) => h ? `<mark>${esc(w)}</mark>` : esc(w)).join(' ') : t.hl ? esc(t.es).replace(esc(t.hl), m => `<mark>${m}</mark>`) : esc(t.es)}</span><small${c.es ? ' class="en"' : ''}>${esc(t.en)}</small></p>`).join('')}</div>`;
}
// a part in Spanish with its English hidden under it (D60); cards without `es` keep only the English
const two = (c, k) => !c[k] ? '' : c.es ? `<span lang="es">${esc(c.es[k])}</span><span class="en">${esc(c[k])}</span>` : esc(c[k]);
const TAP = `<button class="tap" onclick="var b=this.closest('.back');this.textContent=b.classList.toggle('eng')?'Hide English':'Show English'">Show English</button>`;
async function checksum(s) { const h = new Uint8Array(await crypto.subtle.digest('SHA-1', enc.encode(s))); return h[0] * 2 ** 24 + h[1] * 65536 + h[2] * 256 + h[3] }

// cards: the site's cards, each with its number (no) and batch; sound: id -> Uint8Array; deck: full Anki deck name; now: Date
// o.pics: id -> Uint8Array, a .jpg screenshot from the line, for the back; cards without one stay as they were
// o.link: address of the card website, for the number on the back; o.page: true for the .zip that a web page hands over
async function apkg(cards, sound, deck, now, o = {}) {
  const ms = now.getTime(), s = Math.floor(ms / 1000), notes = [], rows = [], files = [], media = {};
  // the same deck name always gets the same number
  let did = 7; for (const ch of deck) did = (did * 31 + ch.codePointAt(0)) % 2 ** 31; did += 1700000000000;
  for (let i = 0; i < cards.length; i++) {
    const c = cards[i], file = `audioprime_${c.ep}_${c.id}.mp3`, id = ms + c.no, label = `${String(c.no).padStart(3, '0')} ${c.item}`, pic = o.pics?.[c.id], shot = `audioprime_${c.ep}_${c.id}.jpg`;
    const notes_ = (x, have, also) => [x.note, x.have && `${have}: ${x.have}.`, x.also && `${also}: ${x.also}.`].filter(Boolean).map(esc).join('<br>'), en = notes_(c, 'You have', 'Also here');
    const note = c.es && en ? `<span lang="es">${notes_(c.es, 'Ya tienes', 'También aquí')}</span><span class="en">${en}</span>` : en;
    const f = [esc(label), String(c.no), c.id, esc(c.item), `[sound:${file}]`, wave(c), line(c), two(c, 'mean'), c.es ? `<span class="en">${esc(c.en)}</span>${TAP}` : esc(c.en), two(c, 'scene'), note, `<b>${esc(c.showName)}</b><br>${esc(`${c.epName}, ${c.t}`)}`, (pic ? `<img src="${shot}">` : '') + (c.talk ? talk(c) : '')];
    notes.push([id, [null, `ap-${c.ep}-${c.id}`, MODEL, c.edited || s, -1, ` audioPrime::batch-${String(c.batch || 0).padStart(2, '0')} `, f.join('\x1f'), label, await checksum(label), 0, '']]);
    rows.push([id, [null, id, did, 0, s, -1, 0, 0, c.no, 0, 0, 0, 0, 0, 0, 0, 0, '']]);
    const put = (name, data) => { media[files.length] = name; files.push([String(files.length), data]) }; put(file, sound[c.id]); if (pic) put(shot, pic);
  }
  const id = o.link ? `<a class="id" href="${esc(o.link)}#cards-{{text:Key}}">#{{ID}} \u2197</a>` : '<b class="id">#{{ID}}</b>';
  const model = { id: MODEL, name: 'audioPrime listening', type: 0, mod: s, usn: -1, sortf: 0, did, tmpls: [{ name: 'Listen', ord: 0, qfmt: FRONT, afmt: BACK.replace('@ID@', id), did: null, bqfmt: '', bafmt: '' }], flds: FIELDS.map((name, ord) => ({ name, ord, sticky: false, rtl: false, font: 'Arial', size: 20, media: [], excludeFromSearch: name === 'Wave' })), css: CSS, latexPre: '\\documentclass[12pt]{article}\n\\begin{document}\n', latexPost: '\\end{document}', tags: [], vers: [], req: [[0, 'any', [4, 5]]] };
  const mk = (id, name) => ({ id, name, mod: s, usn: -1, desc: '', dyn: 0, collapsed: false, conf: 1, extendNew: 0, extendRev: 50, newToday: [0, 0], revToday: [0, 0], lrnToday: [0, 0], timeToday: [0, 0] });
  const dconf = { 1: { id: 1, name: 'Default', mod: 0, usn: 0, maxTaken: 60, autoplay: true, timer: 0, replayq: true, dyn: false, new: { bury: true, delays: [1, 10], initialFactor: 2500, ints: [1, 4, 7], order: 1, perDay: 20, separate: true }, rev: { bury: true, ease4: 1.3, fuzz: 0.05, ivlFct: 1, maxIvl: 36500, minSpace: 1, perDay: 100 }, lapse: { delays: [10], leechAction: 0, leechFails: 8, minInt: 1, mult: 0 } } };
  const conf = { activeDecks: [1], addToCur: true, collapseTime: 1200, curDeck: 1, curModel: String(MODEL), dueCounts: true, estTimes: true, newBury: true, newSpread: 0, nextPos: Math.max(...cards.map(c => c.no)) + 1, sortBackwards: false, sortType: 'noteFld', timeLim: 0 };
  const col = [null, s, ms, ms, 11, 0, 0, 0, JSON.stringify(conf), JSON.stringify({ [MODEL]: model }), JSON.stringify({ 1: mk(1, 'Default'), [did]: mk(did, deck) }), JSON.stringify(dconf), '{}'];
  const db = sqlite([
    { name: 'col', rows: [[1, col]], sql: 'CREATE TABLE col (id integer primary key, crt integer not null, mod integer not null, scm integer not null, ver integer not null, dty integer not null, usn integer not null, ls integer not null, conf text not null, models text not null, decks text not null, dconf text not null, tags text not null)' },
    { name: 'notes', rows: notes, sql: 'CREATE TABLE notes (id integer primary key, guid text not null, mid integer not null, mod integer not null, usn integer not null, tags text not null, flds text not null, sfld integer not null, csum integer not null, flags integer not null, data text not null)' },
    { name: 'cards', rows, sql: 'CREATE TABLE cards (id integer primary key, nid integer not null, did integer not null, ord integer not null, mod integer not null, usn integer not null, type integer not null, queue integer not null, due integer not null, ivl integer not null, factor integer not null, reps integer not null, lapses integer not null, left integer not null, odue integer not null, odid integer not null, flags integer not null, data text not null)' },
    { name: 'revlog', rows: [], sql: 'CREATE TABLE revlog (id integer primary key, cid integer not null, usn integer not null, ease integer not null, ivl integer not null, lastIvl integer not null, factor integer not null, time integer not null, type integer not null)' },
    { name: 'graves', rows: [], sql: 'CREATE TABLE graves (usn integer not null, oid integer not null, type integer not null)' }
  ], [
    { name: 'ix_notes_usn', table: 'notes', sql: 'CREATE INDEX ix_notes_usn on notes (usn)', keys: notes.map(([id]) => [-1, id]) },
    { name: 'ix_cards_usn', table: 'cards', sql: 'CREATE INDEX ix_cards_usn on cards (usn)', keys: rows.map(([id]) => [-1, id]) },
    { name: 'ix_revlog_usn', table: 'revlog', sql: 'CREATE INDEX ix_revlog_usn on revlog (usn)', keys: [] },
    { name: 'ix_cards_nid', table: 'cards', sql: 'CREATE INDEX ix_cards_nid on cards (nid)', keys: rows.map(([id]) => [id, id]) },
    { name: 'ix_cards_sched', table: 'cards', sql: 'CREATE INDEX ix_cards_sched on cards (did, queue, due)', keys: rows.map(([id, r]) => [r[2], 0, r[8], id]) },
    { name: 'ix_revlog_cid', table: 'revlog', sql: 'CREATE INDEX ix_revlog_cid on revlog (cid)', keys: [] },
    { name: 'ix_notes_csum', table: 'notes', sql: 'CREATE INDEX ix_notes_csum on notes (csum)', keys: notes.map(([id, r]) => [r[8], id]) }
  ]);
  const inside = [['collection.anki2', db], ...files, ['media', enc.encode(JSON.stringify(media))]], one = zip(inside);
  // Safari unpacks a .zip by itself and throws it away; then the real deck file is there in the folder
  return o.page ? zip([['OPEN THIS IN ANKI.apkg', one], ...inside]) : one;
}
root.AnkiFile = { apkg, wave, line, talk, two };
if (typeof module !== 'undefined') module.exports = root.AnkiFile;
})(typeof self !== 'undefined' ? self : globalThis);
