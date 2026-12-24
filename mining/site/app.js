{
const $ = i => document.getElementById(i), esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt() + ';');
const LEVEL = { 1: 'Core', 2: 'Common', 3: 'Occasional', 4: 'Rare' }, OFTEN = { 1: 'heard every day', 2: 'heard most weeks', 3: 'heard every month or two', 4: 'heard a few times a year' };
const WHY = [['cut', 'Bad cut', 'It starts or ends wrong'], ['alone', 'Makes no sense alone', 'You can\u2019t tell what it\u2019s about'], ['meaning', 'Wrong meaning', 'The card has it wrong'], ['text', 'Transcription error', 'They say something else'], ['easy', 'Too easy', 'You know it'], ['hard', 'Too hard', 'Too much you don\u2019t know'], ['boring', 'Boring', 'Not worth a card']];
const NAME = { keep: 'Kept', bury: 'Buried', ...Object.fromEntries(WHY.map(w => [w[0], w[1]])) }, KEY = 'audioprime-cards-v1';
let CARDS = [], SHOWS = [], WORDS = {}, EP = {}, db = null, dl = null;
let S = { cards: {}, batches: {}, words: {}, feedback: {}, settings: {} };   // what you decided; the same names as the saved collections
let pend = {}, batch = null, at = 0, page = 'send', openCard = null, revealed = false, seg = 'all', q = '', more = 60, t0 = Date.now(), plays = 0, near = 0;
const store = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem(KEY + k) || 'null'); localStorage.setItem(KEY + k, JSON.stringify(v)) } catch { return null } };
const set = () => ({ size: 5, goal: 15, deck: '1.2 Audio Sentence Mining::Podcast cards', listen: false, paused: {}, ...S.settings.main });
const st = c => S.cards[c.id] || {}, lv = c => st(c).lv || c.lv, by = id => CARDS.find(c => c.id === id);
const paused = c => set().paused[c.show] || set().paused[c.ep];
const held = c => !st(c).v && (c.hold || (st(c).hard?.length && 'you don\u2019t know: ' + st(c).hard.join(', ')) || (c.after && !st(by(c.after)).v && `it comes after \u201c${by(c.after).item}\u201d`));   // a second new thing in the clip
const ranked = l => l.slice().sort((a, b) => lv(a) - lv(b) || a.rank - b.rank);

// ---- saving: kept in this browser at once, then in the page's database
const busy = {};
let hush; const say = (t, bad) => { clearTimeout(hush); $('save').textContent = t; if (!bad && t) hush = setTimeout(() => $('save').textContent = '', t.length > 30 ? 9000 : 1800) };
async function push(path) {
  if (!db || busy[path]) return; busy[path] = 1; const v = pend[path], [col, id] = path.split('/');
  try { say('Saving'); await db.doc(path).set(v); if (pend[path] === v) { delete pend[path]; store('-pend', pend) } if (!Object.keys(pend).length) say('Saved') }
  catch { busy[path] = 0; say('Not saved online yet. It\u2019s kept in this browser; History has a copy button.', 1); return }
  busy[path] = 0; if (pend[path]) push(path);
}
function put(col, id, data) { S[col][id] = data; store('', S); pend[col + '/' + id] = data; store('-pend', pend); if (db) push(col + '/' + id); else say('Kept in this browser. Connecting\u2026') }
const setCard = (c, o) => put('cards', c.id, { ...st(c), ...o, item: c.item, at: new Date().toISOString() });
const setting = o => put('settings', 'main', { ...set(), ...o });

// ---- sound
const au = new Audio(), pre = new Audio(); au.preload = pre.preload = 'auto'; let mode = 'clip';
const lab = t => { const e = $('lab'); if (e) e.textContent = t };
au.onplay = () => lab(mode === 'clip' ? 'Playing' : 'Playing with what came before and after');
au.onended = () => lab('Play again'); au.onerror = () => { if (au.getAttribute('src')) lab('This clip didn\u2019t load. Skip it, or try again.') };
au.ontimeupdate = () => { const h = document.querySelector('#play .hd'); if (h && mode === 'clip' && au.duration) { h.style.opacity = 1; h.style.left = Math.min(100, au.currentTime / au.duration * 100) + '%' } };
function play(c, m = 'clip') { mode = m; const src = (m === 'clip' ? 'audio/' : 'ctx/') + c.id + '.mp3'; if (au.getAttribute('src') !== src) au.src = src; au.currentTime = 0; if (m === 'clip') plays++; else near++; au.play().catch(e => { if (e.name === 'NotAllowedError') lab('Tap to play') }) }

// ---- one card, used on Send and on Cards
function cardHTML(c, solo) {
  const s = st(c), hide = !revealed, e = EP[c.ep];
  return `<div class="card"><button id="play" aria-label="Play the clip"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4l14 8-14 8z"/></svg><span class="w">${AnkiFile.wave(c)}<i class="hd"></i></span><span class="lab" id="lab">Play the clip</span></button>
  <div class="under"><button id="near">Hear before and after</button>${hide ? '' : `<span class="soft small" style="align-self:center">${esc(e.show.name)}, ${esc(e.name)}, ${esc(c.t)}</span>`}</div>
  ${hide ? '<button id="hid">Show the text</button>' : `<div class="txt">${c.scene ? `<p class="soft">${esc(c.scene)}</p>` : ''}<p class="line" lang="es">${c.text.map(([w, h]) => h ? `<mark>${esc(w)}</mark>` : esc(w)).join(' ').replace(/<\/mark> <mark>/g, ' ')}</p>
  <p class="mean"><b lang="es">${esc(c.item)}</b>: ${esc(c.mean)}</p><p class="soft">${esc(c.en)}</p>${c.note ? `<p class="nt">${esc(c.note)}</p>` : ''}${c.have ? `<p class="nt">You have: ${esc(c.have)}</p>` : ''}</div>
  ${c.hold ? '' : `<p class="soft small as">${c.second?.length ? `Also new in this clip: ${esc(c.second.join(', '))}.` : c.assume?.length ? 'i+1: everything else is on your cards, or Claude assumed you know it. Tap any you don\u2019t:' : 'i+1: everything else in this clip is on your cards.'}</p>${c.second?.length ? '' : `<div class="seg" style="margin-top:6px">${(c.assume || []).map(([w, m]) => `<button class="mini" data-as="${esc(w)}" data-hm="${esc(m)}" aria-pressed="${!!s.hard?.includes(w)}"><span lang="es">${esc(w)}</span> <span class="soft">${esc(m)}</span></button>`).join('')}</div>`}`}
  ${c.ear.length ? `<div class="ask"><p>The transcript is unclear here. What do you hear?</p><div>${c.ear.map(x => `<button data-ear="${esc(x)}" aria-pressed="${s.heard === x}">${esc(x)}</button>`).join('')}</div></div>` : ''}
  <details><summary>Why is it ranked here? <span class="soft">Level ${lv(c)}, ${LEVEL[lv(c)]}</span></summary><p>${esc(c.why)}${c.sure || s.lv ? '' : ' <span class="soft">(Claude isn\u2019t sure.)</span>'}</p><p class="soft small">Level ${lv(c)} means ${OFTEN[lv(c)]}. Inside a level, expressions go before single words, and easier clips first.</p><div class="lv">${[1, 2, 3, 4].map(n => `<button data-lv="${n}" aria-pressed="${lv(c) === n}">${n} ${LEVEL[n]}</button>`).join('')}</div></details>`}
  ${held(c) ? `<p class="ask">On hold: ${c.hold ? `this clip has a second new thing (${esc(c.hold)}). It comes back with a clearer clip, or once you know that.` : esc(held(c)) + '.'} You can still decide on it now.</p>` : ''}
  ${s.filed ? '<p class="ask">This card is already in an Anki file. If you reject it here, delete it in Anki yourself as well.</p>' : ''}
  <div class="dec"><button class="main" data-v="keep" aria-pressed="${s.v === 'keep'}">Keep</button><button data-v="bury" aria-pressed="${s.v === 'bury'}" title="Good line, but the audio is too hard for now">Bury</button></div>
  <p class="why">Or reject it, because:</p><div class="rej">${WHY.map(w => `<button data-v="${w[0]}" aria-pressed="${s.v === w[0]}" title="${w[2]}">${w[1]}</button>`).join('')}</div>
  <div class="ask" id="hard" ${s.v === 'hard' ? '' : 'hidden'}><p>What didn\u2019t you know? It joins your list.</p><div>${(c.more || []).map(([w, m]) => `<button data-hw="${esc(w)}" data-hm="${esc(m)}" aria-pressed="${!!s.hard?.includes(w)}"><span lang="es">${esc(w)}</span></button>`).join('')}${c.text.map(([w], n) => ({ w: w.replace(/^[^\p{L}\d]+|[^\p{L}\d]+$/gu, ''), n })).filter(x => x.w).map(x => `<button data-hw="${esc(x.w)}" aria-pressed="${!!s.hard?.includes(x.w)}" lang="es">${esc(x.w)}</button>`).join('')}</div></div>
  <input id="note" placeholder="Add a note (optional)" aria-label="Add a note" maxlength="500" value="${esc(store('-n' + c.id) ?? s.note ?? '')}">
  <div class="nav">${solo ? '<button id="tolist">Back to the list</button>' : `<button id="back" ${at ? '' : 'disabled'}>Back</button><button id="skip">${s.v ? 'Next' : 'Skip'}</button>`}</div></div>`;
}
function decide(c, v) {
  const n = $('note').value.trim(), s = st(c);
  setCard(c, { v, note: n, plays: (s.plays || 0) + plays, near: (s.near || 0) + near, ms: (s.ms || 0) + Date.now() - t0, peeked: revealed }); store('-n' + c.id, null);
  plays = near = 0; t0 = Date.now();
}
function fresh(c) { revealed = !set().listen || !!st(c).v; plays = near = 0; t0 = Date.now(); au.pause() }

// ---- Send
function start() {                         // decided but not sent yet, then the best of the rest
  const left = CARDS.filter(c => !st(c).batch), done = left.filter(c => st(c).v), rest = ranked(left.filter(c => !st(c).v && !held(c) && !paused(c))).sort((a, b) => (st(a).skip || 0) - (st(b).skip || 0));
  batch = [...ranked(done), ...rest.slice(0, Math.max(0, set().size - done.length))].map(c => c.id); at = batch.findIndex(id => !st(by(id)).v); if (at < 0) at = batch.length;
}
const monday = () => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - (d.getDay() + 6) % 7); return d.getTime() };
const ready = () => CARDS.filter(c => st(c).v === 'keep' && st(c).batch && !st(c).filed);
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
function sendPage(sound) {
  if (!batch) start();
  const B = batch.map(by), s = set(), r = ready(), kept = B.filter(c => st(c).v === 'keep').length, dec = B.filter(c => st(c).v).length;
  const week = Object.values(S.batches).filter(b => new Date(b.at) >= monday()).reduce((n, b) => n + (b.kept?.length || 0), 0);
  let body;
  if (!B.length) {
    const wait = CARDS.filter(c => !st(c).batch && !st(c).v && !held(c)), on = CARDS.filter(held).length, un = WORDS.unmade?.length || 0;
    body = wait.length ? `<h2>Everything is paused</h2><p>${plural(wait.length, 'card')} left in shows you paused.</p><div class="seg">${Object.keys(s.paused).filter(k => s.paused[k]).map(k => `<button data-pause="${k}">Resume ${esc(SHOWS.find(x => x.id === k)?.name || EP[k]?.name)}</button>`).join('')}</div>`
      : `<h2>You\u2019ve seen every card</h2><p>${un} more new words from \u201c¿Un México Cashless?\u201d have no card yet. Ask Claude for more, or pick the ones you want.${on ? ` ${plural(on, 'card')} ${on === 1 ? 'is' : 'are'} on hold.` : ''}</p><div class="seg"><a href="#cards-unmade"><button tabindex="-1">See those words</button></a></div>`;
  } else if (at >= B.length) {
    const n = v => B.filter(c => st(c).v === v).length, rej = dec - n('keep') - n('bury');
    body = `<h2>${plural(kept, 'card')} to keep</h2><p class="soft">${[n('bury') && `${n('bury')} buried`, rej && `${rej} rejected`, B.length - dec && `${B.length - dec} not decided, so still in your list`].filter(Boolean).join(', ') || 'Nothing rejected.'}</p>
    <ul class="rows" style="margin:14px 0">${B.map((c, i) => `<li><button class="go" data-at="${i}"><span lang="es">${esc(c.item)}</span><small>${esc(c.mean)}</small></button><span class="tag ${st(c).v === 'keep' ? 'keep' : ''}">${NAME[st(c).v] || 'Not decided'}</span></li>`).join('')}</ul>
    <button class="main" id="go" ${dec ? '' : 'disabled'} style="min-height:56px;width:100%;font-size:18px">${kept ? `Send ${kept} to Anki, then the next ${s.size}` : `Save these, then the next ${s.size}`}</button>`;
  } else body = cardHTML(B[at]);
  const shows = SHOWS.map(x => ({ x, n: B.filter(c => c.show === x.id).length }));
  $('view').innerHTML = `${r.length ? `<div class="banner"><p><b>${plural(r.length, 'kept card')} ready for Anki.</b> <span class="soft small" id="fmsg">Save the file, then in Anki choose File, Import.</span></p><button class="main" id="file">Get Anki file</button></div>` : ''}
  <div class="two"><section>${B.length ? `<div class="dots">${B.map((c, i) => `<button data-at="${i}" class="${st(c).v === 'keep' ? 'keep' : st(c).v === 'bury' ? 'bury' : st(c).v ? 'no' : ''}" ${i === at ? 'aria-current="true"' : ''} aria-label="Card ${i + 1}, ${NAME[st(c).v] || 'not decided'}">${i + 1}</button>`).join('')}<button data-at="${B.length}" ${at >= B.length ? 'aria-current="true"' : ''} style="width:auto;padding:0 14px">Send</button></div>` : ''}${body}</section>
  <aside><section><h3>Where these ${B.length || ''} come from</h3>${shows.map(({ x, n }) => `<button class="quiet" data-show="${x.id}" style="padding:0;min-height:32px;color:inherit">${esc(x.name)}</button> <span class="soft">${s.paused[x.id] ? 'paused' : x.eps.some(e => e.mined) ? n : 'no cards yet'}</span><div class="bar"><i style="width:${B.length ? n / B.length * 100 : 0}%"></i></div>`).join('')}</section>
  <section><h3>This week</h3><p>${week} of ${s.goal} new cards</p><div class="bar ${week >= s.goal ? 'full' : ''}"><i style="width:${Math.min(100, week / s.goal * 100)}%"></i></div><p class="soft small">It only counts. It never stops you.</p></section>
  <section><details style="margin:0"><summary>Settings</summary><label class="field"><span>Listen first: hide the text until I ask</span><button id="listen" aria-pressed="${s.listen}">${s.listen ? 'On' : 'Off'}</button></label><label class="field"><span>Cards at a time</span><input id="size" type="number" min="1" max="50" value="${s.size}"></label><label class="field"><span>New cards a week</span><input id="goal" type="number" min="1" max="500" value="${s.goal}"></label><label class="field"><span>Anki deck, with its full name. Use :: between a deck and a deck inside it</span><input id="deck" value="${esc(s.deck)}" maxlength="200"></label></details></section>
  <p class="soft small keys" style="margin-top:20px">Keys: space plays, C plays the context, 1 keeps, 2 buries, 3 to 9 reject, arrows move.</p></aside></div>`;
  if (B[at]) { if (sound) play(B[at]); const nx = B[at + 1]; if (nx) pre.src = 'audio/' + nx.id + '.mp3' }
}
function move(i, sound = true) { at = Math.max(0, Math.min(i, batch.length)); if (batch[at]) fresh(by(batch[at])); else au.pause(); sendPage(sound); scrollTo(0, 0) }
function send() {
  const B = batch.map(by), done = B.filter(c => st(c).v), id = 'b' + Date.now(), nums = Object.values(S.batches).map(b => b.n || 0);
  put('batches', id, { n: Math.max(0, ...nums) + 1, at: new Date().toISOString(), kept: done.filter(c => st(c).v === 'keep').map(c => c.id), other: Object.fromEntries(done.filter(c => st(c).v !== 'keep').map(c => [c.id, st(c).v])) });
  done.forEach(c => setCard(c, { batch: id })); B.filter(c => !st(c).v).forEach(c => setCard(c, { skip: (st(c).skip || 0) + 1 }));
  batch = null; start(); if (batch[at]) fresh(by(batch[at])); sendPage(); scrollTo(0, 0);
}
async function file(cards, mark) {
  const msg = t => { const m = $('fmsg') || $('save'); m.textContent = t }; if (!cards.length) return;
  if (!dl) return msg('This view can\u2019t save files. Tell Claude \u201cmake my Anki file\u201d and you\u2019ll get it in the chat.');
  try {
    msg('Making the file\u2026'); const sound = {};
    await Promise.all(cards.map(async c => { const r = await fetch('audio/' + c.id + '.mp3'); if (!r.ok) throw Error('audio'); sound[c.id] = new Uint8Array(await r.arrayBuffer()) }));
    const data = await AnkiFile.apkg(cards.map(c => ({ ...c, showName: EP[c.ep].show.name, epName: EP[c.ep].name })), sound, set().deck.trim() || 'Podcast cards', new Date());
    const d = new Date(), day = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    await dl.save({ filename: `audioPrime ${day}, ${cards.length} cards.zip`, data });
    if (mark) { const now = new Date().toISOString(); cards.forEach(c => setCard(c, { filed: now })) } render(); say('Saved. In Anki: File, Import, and pick the file. If Anki refuses it, tell Claude \u201cmake my Anki file\u201d.');
  } catch (e) { msg(e?.code === 'declined' ? 'Not saved. The cards stay ready here.' : 'The file couldn\u2019t be saved here. Tell Claude \u201cmake my Anki file\u201d and you\u2019ll get it in the chat.') }
}

// ---- Shows
const count = (e, f) => CARDS.filter(c => c.ep === e && f(st(c), c)).length;
function showsPage(only) {
  const s = set();
  $('view').innerHTML = `<h2>Shows</h2><p class="soft">Pausing a show or an episode stops new cards from it. Cards already in Anki stay.</p>` + SHOWS.map(x => `<section class="show" id="show-${x.id}"><div class="t"><h3 style="font-size:22px">${esc(x.name)}</h3><button data-pause="${x.id}" aria-pressed="${!!s.paused[x.id]}">${s.paused[x.id] ? 'Paused. Resume' : 'Pause'}</button></div>
  ${x.eps.map(e => `<div class="ep"><div class="t" style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center"><b>${esc(e.name)}</b>${e.mined ? `<button data-pause="${e.id}" aria-pressed="${!!s.paused[e.id]}">${s.paused[e.id] ? 'Paused. Resume' : 'Pause'}</button>` : ''}</div>${e.note ? `<p class="soft">${esc(e.note)}</p>` : ''}
   ${e.mined ? `<div class="nums">${[[new Set(CARDS.filter(c => c.ep === e.id).map(c => c.item)).size + WORDS.unmade.length + WORDS.waiting.length, 'new words and expressions found', ''], [count(e.id, (z, c) => !z.batch && !held(c)), 'cards waiting for you', 'waiting'], [count(e.id, (z, c) => held(c)), 'on hold: a second new thing', 'held'], [count(e.id, z => z.v === 'keep' && z.batch), 'sent to Anki', 'keep'], [count(e.id, z => z.v === 'bury'), 'buried', 'bury'], [WORDS.unmade.length, 'no card yet', 'unmade'], [WORDS.waiting.length, 'waiting for a better clip', 'noclip'], [WORDS.skipped.length, 'skipped because you know them', 'skipped'], [WORDS.probably.length, 'you probably know', 'probably']].map(([n, t, g]) => `<button ${g ? `data-seg="${g}"` : 'disabled style="opacity:1"'}><b>${n}</b>${t}</button>`).join('')}</div>` : ''}</div>`).join('')}
  ${CARDS.some(c => c.show === x.id) ? `<details ${only === x.id ? 'open' : ''}><summary>Its own ranked list</summary><ul class="rows">${ranked(CARDS.filter(c => c.show === x.id)).map((c, i) => row(c, i + 1)).join('')}</ul></details>` : ''}</section>`).join('');
  if (only) $('show-' + only)?.scrollIntoView();
}
const row = (c, n) => `<li>${n ? `<span class="tag">${n}</span>` : ''}<button class="go" data-card="${c.id}"><span lang="es">${esc(c.item)}</span><small>${esc(c.mean)}</small></button><span class="tag">${LEVEL[lv(c)]}</span><span class="tag ${st(c).v === 'keep' ? 'keep' : ''}">${st(c).v === 'keep' && !st(c).batch ? 'Kept, not sent' : NAME[st(c).v] || (held(c) ? 'On hold' : 'Waiting')}</span></li>`;

// ---- Cards and word lists
const SEG = { all: ['All', () => 1], waiting: ['Waiting', (s, c) => !s.v && !held(c)], held: ['On hold', (s, c) => held(c)], keep: ['Kept', s => s.v === 'keep'], bury: ['Buried', s => s.v === 'bury'], no: ['Rejected', s => s.v && !['keep', 'bury', 'easy'].includes(s.v)], easy: ['Known', s => s.v === 'easy'] };
const LIST = { unmade: ['No card yet', 'New to you, with a usable clip, but no card has been made. Tap the ones you want next.', [['want', 'Make a card'], ['known', 'I know it']]], noclip: ['Waiting for a better clip', 'No clean clip in this episode. They come back when a later episode has one.', [['known', 'I know it']]], probably: ['Probably know', 'Words with no card in your Anki that look basic. Tap any you don\u2019t know.', [['want', 'I don\u2019t know it']]], skipped: ['Skipped as known', 'Left out because you have a card with this meaning. If a match is wrong, say so.', [['want', 'Wrong, I don\u2019t know it']]], mine: ['Words you asked for', 'Claude makes these next.', []] };
const plain = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(), slug = s => plain(s).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
const wid = (l, w) => `${l}-${slug(w.i)}-${slug(w.m).slice(0, 24)}`;
function listOf(k) { return k === 'mine' ? Object.entries(S.words).filter(([, w]) => w.do === 'want').map(([id, w]) => ({ i: w.item, m: w.mean || '', l: w.line || '', id })) : WORDS[k === 'noclip' ? 'waiting' : k] }
function cardsPage() {
  if (openCard) { $('view').innerHTML = `<div style="max-width:700px;margin:0 auto"><p class="tag" style="margin-bottom:10px">${NAME[st(openCard).v] || (held(openCard) ? 'On hold' : 'Waiting')}</p>${cardHTML(openCard, 1)}</div>`; return }
  const f = plain(q), isW = LIST[seg]; let out;
  if (isW) {
    const a = listOf(seg).filter(w => !f || plain(w.i + ' ' + w.m + ' ' + w.l).includes(f));
    out = `<p class="soft">${isW[1]}</p><ul class="rows">${a.slice(0, more).map(w => { const id = w.id || wid(seg, w), d = S.words[id]?.do; return `<li><span class="g"><b lang="es">${esc(w.i)}</b>: ${esc(w.m)}${w.h ? `<small>Your card: ${esc(w.h)}</small>` : ''}<small lang="es">${esc(w.l)}</small></span>${seg === 'mine' ? `<button data-un="${esc(id)}">Remove</button>` : isW[2].map(([k, t]) => `<button data-w="${esc(id)}" data-do="${k}" aria-pressed="${d === k}">${t}</button>`).join('')}</li>` }).join('')}</ul>${a.length > more ? `<button id="more" style="margin-top:14px">Show ${Math.min(100, a.length - more)} more of ${a.length}</button>` : ''}${a.length ? '' : `<p style="padding:20px 0">${f ? 'Nothing matches that search.' : 'Nothing here yet.'}</p>`}`;
  } else {
    const a = ranked(CARDS).filter(c => SEG[seg][1](st(c), c) && (!f || plain(c.item + ' ' + c.mean + ' ' + c.en + ' ' + c.text.map(x => x[0]).join(' ')).includes(f)));
    out = `<ul class="rows">${a.map(c => row(c)).join('')}</ul>${a.length ? '' : `<p style="padding:20px 0">${f ? 'Nothing matches that search.' : { bury: 'Nothing buried.', held: 'Nothing on hold.', no: 'Nothing rejected.', keep: 'Nothing kept yet.', easy: 'Nothing marked as known yet.' }[seg] || 'No cards here.'}</p>`}`;
  }
  const focus = document.activeElement?.id === 'q';
  $('view').innerHTML = `<h2>Cards</h2><input id="q" type="search" placeholder="Search Spanish or English" aria-label="Search" value="${esc(q)}" style="max-width:460px"><div class="seg" role="group" aria-label="Cards">${Object.entries(SEG).map(([k, [t, g]]) => `<button data-seg="${k}" aria-pressed="${seg === k}">${t} ${CARDS.filter(c => g(st(c), c)).length}</button>`).join('')}</div><div class="seg" role="group" aria-label="Words without a card">${Object.entries(LIST).map(([k, [t]]) => `<button data-seg="${k}" aria-pressed="${seg === k}">${t} ${listOf(k).length}</button>`).join('')}</div>${out}`;
  if (focus) { const e = $('q'); e.focus(); e.setSelectionRange(q.length, q.length) }
}

// ---- History
function historyPage() {
  const b = Object.entries(S.batches).sort((a, z) => z[1].at.localeCompare(a[1].at)), fb = Object.entries(S.feedback).sort((a, z) => z[1].at.localeCompare(a[1].at)), miss = fb.filter(([, x]) => x.kind === 'word').length;
  const when = t => new Date(t).toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' });
  $('view').innerHTML = `<div class="two"><section><h2>History</h2>${b.map(([id, x]) => { const o = Object.entries(x.other || {}), rej = o.filter(([, v]) => v !== 'bury').length, all = o.length + x.kept.length; return `<div class="ep"><p><b>${x.from ? esc(x.from) : 'Batch ' + x.n}</b>, ${when(x.at)}</p><p class="soft small">${all ? Math.round(rej / all * 100) : 0}% rejected</p><div class="bar"><i style="width:${all ? rej / all * 100 : 0}%"></i></div><ul class="rows">${[...x.kept.map(i => [i, 'keep']), ...o].map(([i, v]) => by(i) ? `<li><button class="go" data-card="${i}" lang="es">${esc(by(i).item)}</button><span class="tag ${v === 'keep' ? 'keep' : ''}">${NAME[v]}</span></li>` : '').join('')}</ul>${x.kept.length ? `<button data-file="${id}" style="margin-top:12px">Get this Anki file again</button>` : ''}</div>` }).join('') || '<p>No batches yet. They appear here after your first Send.</p>'}</section>
  <aside><section><h3>Words Claude missed</h3><p>${miss} so far, from \u201c¿Un México Cashless?\u201d</p><p class="soft small">These are the words you added yourself. It\u2019s the only count of what Claude misses.</p></section><section><h3>Your notes to Claude</h3>${fb.length ? `<ul class="rows">${fb.map(([, x]) => `<li><span class="g">${esc(x.text)}<small>${{ word: 'Missing word', missed: 'Missed while listening' }[x.kind] || 'Feedback'}, ${when(x.at)}</small></span></li>`).join('')}</ul>` : '<p class="soft">None yet. Use Tell Claude at the top of any page.</p>'}</section><section><button id="copy">Copy all my decisions</button> <span id="cm" class="small" aria-live="polite"></span></section></aside></div>`;
}

// ---- pages and clicks
function render(sound) { document.querySelectorAll('#nav a').forEach(a => a.getAttribute('href') === '#' + page ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')); ({ send: sendPage, shows: showsPage, cards: cardsPage, history: historyPage })[page](sound) }
function route() {
  const [p, x] = [location.hash.slice(1).split('-')[0] || 'send', location.hash.slice(1).split('-').slice(1).join('-')]; au.pause(); page = ['send', 'shows', 'cards', 'history'].includes(p) ? p : 'send'; openCard = null;
  if (page === 'cards' && x) { if (by(x)) { openCard = by(x); fresh(openCard); revealed = true } else if (SEG[x] || LIST[x]) { seg = x; more = 60 } }
  if (page === 'send') { if (!batch) start(); if (batch[at]) fresh(by(batch[at])) }
  render(page === 'shows' ? x : undefined); scrollTo(0, page === 'shows' && x ? scrollY : 0);
}
const now = () => openCard || (page === 'send' && batch ? by(batch[at]) : null);
$('view').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset, c = now();
  if (b.id === 'play') play(c); else if (b.id === 'near') play(c, 'ctx'); else if (b.id === 'hid') { revealed = true; const n = $('note').value; store('-n' + c.id, n || null); render() }
  else if (d.v) { choose(c, d.v) }
  else if (d.ear) { setCard(c, { heard: d.ear }); b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)) }
  else if (d.as) {                         // "I don't know this": the clip isn't i+1 for you
    const on = !st(c).hard?.includes(d.as), h = new Set(st(c).hard || []); on ? h.add(d.as) : h.delete(d.as); setCard(c, { hard: [...h] });
    put('words', 'mine-' + slug(d.as), { item: d.as, mean: d.hm, line: c.text.map(x => x[0]).join(' '), from: c.id, do: on ? 'want' : '', at: new Date().toISOString() });
    if (on && !st(c).v && page === 'send') { const i = at; batch = null; start(); const n = batch.findIndex((id, k) => k >= i && !st(by(id)).v); if (n >= 0) at = n; if (batch[at]) fresh(by(batch[at])); sendPage(); scrollTo(0, 0); say(`\u201c${d.as}\u201d joined your list, and that card is on hold. Here\u2019s another one.`) } else render() }
  else if (d.hw) { const on = b.getAttribute('aria-pressed') !== 'true', h = new Set(st(c).hard || []); on ? h.add(d.hw) : h.delete(d.hw); b.setAttribute('aria-pressed', on); setCard(c, { hard: [...h] }); put('words', 'mine-' + slug(d.hw), { item: d.hw, mean: d.hm || '', line: c.text.map(x => x[0]).join(' '), from: c.id, do: on ? 'want' : '', at: new Date().toISOString() }) }
  else if (d.lv) { setCard(c, { lv: +d.lv }); store('-n' + c.id, $('note').value || null); render(); const t = document.querySelector('details'); if (t) t.open = true }
  else if (d.at) move(+d.at); else if (b.id === 'back') move(at - 1); else if (b.id === 'skip') move(at + 1); else if (b.id === 'go') send();
  else if (b.id === 'file') file(ready(), 1); else if (d.file) file(S.batches[d.file].kept.map(by).filter(Boolean));
  else if (d.show) location.hash = 'shows-' + d.show; else if (d.seg) { q = ''; if (page === 'cards' && location.hash === '#cards-' + d.seg) route(); else location.hash = 'cards-' + d.seg }
  else if (d.card) { location.hash = 'cards-' + d.card } else if (b.id === 'tolist') location.hash = 'cards-' + seg;
  else if (d.pause) { const p = { ...set().paused, [d.pause]: !set().paused[d.pause] }; setting({ paused: p }); batch = null; start(); if (page === 'send' && batch[at]) fresh(by(batch[at])); const y = scrollY; render(); scrollTo(0, y) }
  else if (d.w) { const [l] = d.w.split('-'), w = listOf(l).find(w => wid(l, w) === d.w), on = b.getAttribute('aria-pressed') !== 'true'; put('words', d.w, { item: w.i, mean: w.m, line: w.l, list: l, do: on ? d.do : '', at: new Date().toISOString() }); const y = scrollY; render(); scrollTo(0, y) }
  else if (d.un) { put('words', d.un, { ...S.words[d.un], do: '' }); render() } else if (b.id === 'more') { more += 100; const y = scrollY; render(); scrollTo(0, y) }
  else if (b.id === 'listen') { setting({ listen: !set().listen }); if (c) fresh(c); render() }
  else if (b.id === 'copy') { const t = CARDS.filter(c => st(c).v).map(c => `${c.id} ${c.item}: ${NAME[st(c).v]}${st(c).heard ? ' (heard: ' + st(c).heard + ')' : ''}${st(c).note ? ' - ' + st(c).note : ''}`).concat(Object.values(S.feedback).map(x => `${x.kind}: ${x.text}`)).join('\n'); navigator.clipboard.writeText(t).then(() => $('cm').textContent = 'Copied. Paste it to Claude.', () => $('cm').textContent = 'Copying was blocked here.') }
});
function choose(c, v) {
  decide(c, v);
  if (openCard) { if (v === 'hard') { render(); $('hard').scrollIntoView({ block: 'center' }) } else location.hash = 'cards-' + seg; return }
  if (v === 'hard') { revealed = true; sendPage(); $('hard').scrollIntoView({ block: 'center' }); return }      // stays, so you can tap the words
  const n = batch.findIndex((id, i) => i > at && !st(by(id)).v); move(n < 0 ? batch.length : n);
}
$('view').addEventListener('input', e => { const i = e.target.id; if (i === 'q') { q = e.target.value; more = 60; cardsPage() } else if (i === 'note') store('-n' + now().id, e.target.value || null) });
$('view').addEventListener('change', e => { const i = e.target.id, v = e.target.value; if (i === 'note' && st(now()).v) { setCard(now(), { note: v.trim() }) } if (i === 'size' || i === 'goal') { const n = Math.round(+v); if (n > 0) { setting({ [i]: n }); if (i === 'size') { batch = null; start() } render() } } if (i === 'deck' && v.trim()) setting({ deck: v.trim() }) });
$('tell').onclick = () => { $('fbx').value = store('-fb') || ''; $('fb').returnValue = ''; $('fb').showModal() };
$('fbx').oninput = e => store('-fb', e.target.value);
$('fb').addEventListener('close', () => { const t = $('fbx').value.trim(), k = document.querySelector('[name=kind]:checked').value; if ($('fb').returnValue !== 'yes' || !t) return; put('feedback', 'f' + Date.now(), { kind: k, text: t, page, card: now()?.id || '', at: new Date().toISOString() }); store('-fb', ''); if (page === 'history') render() });
addEventListener('keydown', e => {
  const c = now(); if (!c || $('fb').open || /INPUT|TEXTAREA|SUMMARY/.test(e.target.tagName) || e.metaKey || e.ctrlKey || e.altKey) return; const k = e.key;
  if (k === ' ') { e.preventDefault(); play(c) } else if (k === 'c' || k === 'C') play(c, 'ctx'); else if (k === 'Enter' && !revealed) { e.preventDefault(); revealed = true; render() }
  else if (k >= '1' && k <= '9') { e.preventDefault(); choose(c, ['keep', 'bury', ...WHY.map(w => w[0])][k - 1]) } else if (page === 'send' && k === 'ArrowLeft' && at) move(at - 1); else if (page === 'send' && k === 'ArrowRight') move(at + 1);
});
addEventListener('hashchange', route);

(async () => {
  try {
    const get = f => fetch('data/' + f + '.json').then(r => { if (!r.ok) throw Error(f); return r.json() });
    [CARDS, SHOWS, WORDS] = await Promise.all(['cards', 'shows', 'words'].map(get));
  } catch { $('view').innerHTML = '<h2>The cards didn\u2019t load</h2><p>Check your connection and open the page again. Nothing you decided is lost.</p>'; return }
  SHOWS.forEach(s => s.eps.forEach(e => EP[e.id] = { ...e, show: s }));
  const L = store(''); if (L) for (const k in S) S[k] = { ...L[k] }; pend = store('-pend') || {};
  const known = !!L; if (known) route();
  const use = n => self.claude?.use ? Promise.race([self.claude.use(n).catch(() => null), new Promise(r => setTimeout(r, 60000, null))]) : null;
  use('downloads')?.then(x => { dl = x });
  const wait = setTimeout(() => { if (!db) { say('Not connected yet. What you decide is kept in this browser.', 1); if (!known) route() } }, 9000);
  db = await use('db'); if (!db) { clearTimeout(wait); say('Not connected. What you decide is kept in this browser.', 1); if (!known) route(); return }
  try {
    const got = await Promise.all(Object.keys(S).map(k => db.collection(k).limit(1000).get()));
    Object.keys(S).forEach((k, i) => { const m = {}; got[i].docs.forEach(d => m[d.id] = d.data()); for (const p in pend) { const [c, id] = p.split('/'); if (c === k) m[id] = pend[p] } S[k] = m });
    clearTimeout(wait); store('', S); say(''); Object.keys(pend).forEach(push); const typing = /INPUT|TEXTAREA/.test(document.activeElement?.tagName); if (!known || (!typing && au.paused)) { batch = null; route() }
  } catch { clearTimeout(wait); say('Couldn\u2019t read your saved decisions. What you decide now is kept in this browser.', 1); if (!known) route() }
})();
}
