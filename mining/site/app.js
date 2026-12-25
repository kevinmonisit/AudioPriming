{
const $ = i => document.getElementById(i), esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt() + ';');
const LEVEL = { 1: 'Core', 2: 'Common', 3: 'Occasional', 4: 'Rare' }, OFTEN = { 1: 'heard every day', 2: 'heard most weeks', 3: 'heard every month or two', 4: 'heard a few times a year' };
const WHY = [['cut', 'Bad cut', 'It starts or ends wrong'], ['alone', 'Makes no sense alone', 'You can\u2019t tell what it\u2019s about'], ['meaning', 'Wrong meaning', 'The card has it wrong'], ['text', 'Transcription error', 'They say something else'], ['easy', 'Too easy', 'You know it'], ['hard', 'Too hard', 'Too much you don\u2019t know'], ['boring', 'Boring', 'Not worth a card']];
const NAME = { keep: 'Kept', bury: 'Buried', ...Object.fromEntries(WHY.map(w => [w[0], w[1]])) }, KEY = 'audioprime-cards-v1';
let CARDS = [], SHOWS = [], WORDS = {}, EP = {}, LINK = '', db = null, dl = null, live = false, stale = false;
let S = { cards: {}, batches: {}, words: {}, feedback: {}, settings: {} };   // what you decided; the same names as the saved collections
let IN = {}, UNK = [];                                                        // worked out from S: each card's number in Anki, and the words you said you don't know
let pend = {}, batch = null, at = 0, page = 'send', openCard = null, revealed = false, seg = 'all', q = '', more = 60, t0 = Date.now(), plays = 0, near = 0, hear = false, last = null, finished = null, saved = '';
const store = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem(KEY + k) || 'null'); localStorage.setItem(KEY + k, JSON.stringify(v)) } catch { return null } };
const set = () => ({ size: 5, goal: 15, deck: '1.2 Audio Sentence Mining::Podcast cards', listen: false, paused: {}, ...S.settings.main });
const plain = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(), by = id => CARDS.find(c => c.id === id);
// Each batch is one record: its cards in order, and the number of its first card. So a number can't get lost, change, or be given twice.
const sent = () => Object.entries(S.batches).filter(([, b]) => b.first).sort((a, z) => z[1].first - a[1].first), out = () => sent().find(([, b]) => !b.done);
const nextNo = () => Math.max(0, ...sent().map(([, b]) => b.first + b.kept.length - 1)) + 1, range = b => b.kept.length > 1 ? `${b.first} to ${b.first + b.kept.length - 1}` : b.first;
function index() {
  IN = {}; for (const [id, b] of sent()) b.kept.forEach((c, i) => IN[c] = { no: b.first + i, batch: id, filed: b.at });
  UNK = Object.values(S.words).filter(w => w.do === 'want' && w.mean).map(w => [plain(w.item), /your card:/.test(w.mean) ? w.mean : '', w.item]);
}
const own = c => S.cards[c.id] || {}, st = c => IN[c.id] ? { ...own(c), ...IN[c.id], v: own(c).v || 'keep' } : own(c), lv = c => st(c).lv || c.lv;   // in Anki and nothing said about it: it was fine
const paused = c => set().paused[c.show] || set().paused[c.ep], deaf = c => c.ear.length && !st(c).heard;      // deaf: a garbled line waits for your ears
const unknown = c => UNK.find(([w, m]) => m ? c.assume?.some(a => plain(a[0]) === w && a[1] === m) : c.uses?.some(u => plain(u) === w))?.[2];
const learned = c => { const s = st(c); return s.v === 'easy' || (s.filed && s.v === 'keep') };
// not i+1 for you yet: a second new thing in the clip, a word you said you don't know, or a word whose own card comes first
const held = c => !st(c).v && (c.hold || (w => w && `you don\u2019t know \u201c${w}\u201d`)(unknown(c)) || (c.after && by(c.after) && !learned(by(c.after)) && `it comes after \u201c${by(c.after).item}\u201d`));
const ranked = l => l.slice().sort((a, b) => (b.ask || 0) - (a.ask || 0) || lv(a) - lv(b) || a.rank - b.rank);      // ask: a word you asked for goes first
const pool = () => { const a = ranked(CARDS.filter(c => !IN[c.id] && (st(c).v === 'keep' || (!st(c).v && !held(c) && !paused(c) && !deaf(c))))); return [...a.filter(c => st(c).v), ...a.filter(c => !st(c).v).sort((x, y) => (st(x).skip || 0) - (st(y).skip || 0))] };
const best = () => ranked(pool().slice(0, set().size));                       // the ones you kept, then the best of the rest

// ---- saving: kept in this browser at once, then in the page's database
let hush, saving = 0, again; const nap = t => new Promise(r => setTimeout(r, t));
const say = (t, bad) => { clearTimeout(hush); $('save').textContent = t; if (!bad && t) hush = setTimeout(() => $('save').textContent = '', t.length > 30 ? 9000 : 1800) };
async function flush() {                    // one at a time, and it tries again, so nothing gets lost
  if (!db || saving) return; saving = 1; clearTimeout(again); const stuck = new Set();
  for (let p; (p = Object.keys(pend).find(k => !stuck.has(k)));) {
    const v = pend[p], [c, id] = p.split('/'); say('Saving'); let ok = 0;
    for (const t of [0, 400, 1500]) { if (t) await nap(t); try { await db.doc(c + '/' + id).set(v); ok = 1; break } catch {} }
    if (ok) { if (pend[p] === v) { delete pend[p]; store('-pend', pend) } } else stuck.add(p);
  }
  saving = 0; if (!stuck.size) return say('Saved'); say('Not saved online yet. It\u2019s kept in this browser and tried again by itself.', 1); again = setTimeout(flush, 20000);
}
function put(col, id, data) { S[col][id] = data; index(); store('', S); pend[col + '/' + id] = data; store('-pend', pend); if (db) flush(); else say('Kept in this browser. Connecting\u2026') }
const setCard = (c, o) => put('cards', c.id, { ...own(c), ...o, item: c.item, at: new Date().toISOString() });
const setting = o => put('settings', 'main', { ...set(), ...o });

// ---- sound
const au = new Audio(), pre = new Audio(); au.preload = pre.preload = 'auto'; let mode = 'clip';
const PLAY = 'M6 4l14 8-14 8z', PAUSE = 'M6 4h4v16H6zM14 4h4v16h-4z', mmss = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
let heard = null, trouble = '';               // the card in the player, and what went wrong with it
// the player always shows what the sound is really doing, also after the page was drawn again
function sync() {
  const b = $('play'); if (!b) return; const mine = heard && heard === now()?.id, on = mine && !au.paused && !au.ended, t = mine ? au.currentTime : 0, near = mine && mode !== 'clip', h = b.querySelector('.hd');
  const say = mine && trouble || (on ? (near ? `Playing before and after, ${mmss(t)}` : 'Playing') : mine && au.ended ? 'Play again' : t ? `Paused${near ? ', ' + mmss(t) : ''}. Tap to continue` : 'Play the clip'), d = on ? PAUSE : PLAY, i = b.querySelector('.ico path');
  if ($('lab').textContent !== say) $('lab').textContent = say; if (i.getAttribute('d') !== d) { i.setAttribute('d', d); b.setAttribute('aria-label', on ? 'Pause' : t && !au.ended ? 'Continue' : 'Play the clip') }
  h.style.opacity = t && !near && au.duration ? 1 : 0; if (au.duration) h.style.left = Math.min(100, t / au.duration * 100) + '%'; const n = near ? 'Just the clip' : 'Hear before and after'; if ($('near').textContent !== n) $('near').textContent = n;
}
au.onplay = au.onplaying = au.onpause = au.onended = au.ontimeupdate = sync; au.onerror = () => { if (au.getAttribute('src')) { trouble = 'This clip didn\u2019t load. Skip it, or try again.'; sync() } };
const sound = () => { trouble = ''; au.play().catch(e => { if (e.name === 'NotAllowedError') { trouble = 'Tap to play'; sync() } }); sync() };
function play(c, m = 'clip') { mode = m; heard = c.id; const src = (m === 'clip' ? 'audio/' : 'ctx/') + c.id + '.mp3'; if (au.getAttribute('src') !== src || au.error) au.src = src; au.currentTime = 0; if (m === 'clip') plays++; else near++; sound() }      // always from the start
function toggle(c) { if (heard !== c.id || au.ended || au.error || !au.currentTime && au.paused) play(c, heard === c.id ? mode : 'clip'); else if (au.paused) sound(); else au.pause() }     // the big button: play, pause, continue
const repeat = c => play(c, heard === c.id ? mode : 'clip'), nearby = c => play(c, heard === c.id && mode !== 'clip' ? 'clip' : 'ctx');
// leaving the card, the tab, the app or the page pauses it. It stays where it was, so you can continue
new MutationObserver(() => { if (heard && heard !== now()?.id) { au.pause(); heard = null } sync() }).observe($('view'), { childList: true });
document.addEventListener('visibilitychange', () => { if (document.hidden) au.pause() }); addEventListener('pagehide', () => au.pause());
new IntersectionObserver(l => { if (!l.at(-1).isIntersecting) au.pause() }).observe(document.body);     // claude.ai put another page in front of this one

// ---- one card, used on Send and on Cards
let engOn = null;                           // the card whose English you opened (D60): the next card starts in Spanish again
$('view').addEventListener('click', e => { const b = e.target.closest('#eng'); if (!b) return; const card = b.closest('.card'), on = card.classList.toggle('eng'); engOn = on ? card.dataset.id : null; b.textContent = on ? 'Hide English' : 'Show English' });
let talkOpen = null;                         // the card whose conversation you opened: it stays open while you tap other things on that card
$('view').addEventListener('toggle', e => { if (e.target.isConnected && e.target.matches('.fold')) talkOpen = e.target.open ? e.target.closest('.card').dataset.id : null }, true);
function cardHTML(c, solo, after) {         // after: it's in Anki, so what you can say about it comes right under the line
  const s = st(c), hide = !revealed, e = EP[c.ep], from = `<p class="from"><b>${esc(e.show.name)}</b> ${esc(e.name)}, ${esc(c.t)}</p>`;
  const play = `<div class="player"><button id="play" aria-label="Play the clip"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4l14 8-14 8z"/></svg><span class="w">${AnkiFile.wave(c)}<i class="hd"></i></span><span class="lab" id="lab">Play the clip</span></button><button id="replay" aria-label="Repeat from the start"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12a7 7 0 1 0 2.5-5.4M7 2.5v4.6h4.6"/></svg>Repeat</button></div>`, ctx = '<div class="under"><button id="near">Hear before and after</button></div>';
  const pic = c.img ? `<img class="pic" src="img/${c.id}.jpg" width="800" height="450" alt="The moment in the video when this is said">` : '';     // a screenshot from the line, shown with the text and never before it
  const words = (c.assume || []).map(([w, m]) => `<button class="mini" data-as="${esc(w)}" data-hm="${esc(m)}" aria-pressed="${!!s.hard?.includes(w)}"><span lang="es">${esc(w)}</span> <span class="soft${c.es ? ' en' : ''}">${esc(m)}</span></button>`).join(''), ear = c.ear.length ? `<div class="ask"><p>The transcript is unclear here. What do you hear?</p><div>${c.ear.map(x => `<button data-ear="${esc(x)}" aria-pressed="${s.heard === x}">${esc(x)}</button>`).join('')}</div></div>` : '';
  const level = `<details class="lvl"><summary>${lv(c)}, ${LEVEL[lv(c)]}</summary><p>${c.ask ? 'You asked for this one, so it goes first. ' : ''}${esc(c.why)}${c.sure || s.lv ? '' : ' <span class="soft">(Claude isn\u2019t sure.)</span>'}</p><p class="soft small">Level ${lv(c)} means ${OFTEN[lv(c)]}. Inside a level, expressions go before single words, and easier clips first.</p><div class="lv">${[1, 2, 3, 4].map(n => `<button data-lv="${n}" aria-pressed="${lv(c) === n}">${n} ${LEVEL[n]}</button>`).join('')}</div></details>`;
  const judge = `${held(c) ? `<p class="ask">On hold: ${c.hold ? `this clip has a second new thing (${esc(c.hold)}). It comes back with a clearer clip, or once you know that.` : esc(held(c)) + '.'} You can still decide on it now.</p>` : ''}
  <div class="dec"><button class="main" data-v="keep" aria-pressed="${s.v === 'keep'}">Keep</button><button data-v="bury" aria-pressed="${s.v === 'bury'}" title="Good line, but the audio is too hard for now">Bury<small>audio too hard for now</small></button></div>
  <p class="why">Or reject it, because:</p><div class="rej">${WHY.map(w => `<button data-v="${w[0]}" aria-pressed="${s.v === w[0]}" title="${w[2]}">${w[1]}</button>`).join('')}</div>
  <div class="ask" id="hard" ${s.v === 'hard' ? '' : 'hidden'}><p>What didn\u2019t you know? It joins your list.</p><div>${(c.more || []).map(([w, m]) => `<button data-hw="${esc(w)}" data-hm="${esc(m)}" aria-pressed="${!!s.hard?.includes(w)}"><span lang="es">${esc(w)}</span></button>`).join('')}${c.text.map(([w], n) => ({ w: w.replace(/^[^\p{L}\d]+|[^\p{L}\d]+$/gu, ''), n })).filter(x => x.w).map(x => `<button data-hw="${esc(x.w)}" aria-pressed="${!!s.hard?.includes(x.w)}" lang="es">${esc(x.w)}</button>`).join('')}</div></div>
  <input id="note" placeholder="Add a note (optional)" aria-label="Add a note" maxlength="500" value="${esc(store('-n' + c.id) ?? s.note ?? '')}">
  <div class="nav">${after === 1 ? '<button id="tonums">Back to the numbers</button>' : solo ? '<button id="tolist">Back to the list</button>' : `<button id="back" ${at ? '' : 'disabled'}>Back</button><button id="skip">${s.v ? 'Next' : 'Skip'}</button>`}</div>`;
  // the line, the new expression, then labelled parts (D56)
    // a card with `es` explains itself in Spanish, and one tap adds the English under every part (D60)
    const S = c.es, eng = S && engOn === c.id, cls = `card${eng ? ' eng' : ''}`, two = k => AnkiFile.two(c, k), name = (en, es) => S ? `<span lang="es">${es}</span>` : en;
    const part = (t, x) => x ? `<dt>${t}</dt><dd>${x}</dd>` : '', main = `<p class="line" lang="es">${AnkiFile.line(c)}</p>${S ? `<p class="soft en">${esc(c.en)}</p><button id="eng">${eng ? 'Hide' : 'Show'} English</button>` : `<p class="soft">${esc(c.en)}</p>`}`, item = `<p class="item mean"><b lang="es">${esc(c.item)}</b><br>${two('mean')}</p>`;
    const parts = `<dl class="parts">${part(name('What\u2019s happening', 'Qué está pasando'), two('scene'))}${part(name('In the conversation', 'La conversación'), c.talk && `<details class="fold" ${talkOpen === c.id ? 'open' : ''}><summary>${name('Show what was said', 'Ver lo que dijeron')}</summary>${AnkiFile.talk(c)}</details>`)}${part(name('Note', 'Nota'), two('note'))}${part(name('You have', 'Ya tienes'), two('have'))}${c.hold ? '' : part(c.second?.length ? name('Also new', 'También nuevo') : name('Other words', 'Otras palabras'), c.second?.length ? esc(c.second.join(', ')) : words ? `<p class="soft small">${name('Tap any you don\u2019t know', 'Toca las que no conozcas')}</p><div class="seg">${words}</div>` : name('All on your cards', 'Todas están en tus tarjetas'))}${part('Level', level)}</dl>${ear}`;
    if (after) return `<div class="${cls}" id="one" data-id="${c.id}"><h3 class="no">#${s.no}</h3>${from}${play}<div class="txt">${main}${item}</div>${judge}<div class="txt">${pic}${ctx}${parts}</div></div>`;
    return `<div class="${cls}" data-id="${c.id}">${from}${play}${ctx}${hide ? '<button id="hid">Show the text</button>' : `<div class="txt">${main}${pic}${item}${parts}</div>`}${judge}</div>`;
}
function decide(c, v) {
  const n = $('note').value.trim(), s = st(c);
  setCard(c, { v, note: n, ...(IN[c.id] ? { late: !!n } : {}), plays: (s.plays || 0) + plays, near: (s.near || 0) + near, ms: (s.ms || 0) + Date.now() - t0, peeked: revealed }); store('-n' + c.id, null);
  plays = near = 0; t0 = Date.now();
}
function fresh(c) { revealed = !set().listen || !!st(c).v; plays = near = 0; t0 = Date.now(); au.pause(); heard = null }

// ---- Send
function start() {                         // listening first: what you decided here already, then the best of the rest
  const done = ranked(CARDS.filter(c => !IN[c.id] && st(c).v && (st(c).v === 'keep' || !st(c).batch))), rest = pool().filter(c => !st(c).v);
  batch = [...done, ...rest.slice(0, Math.max(0, set().size - done.length))].map(c => c.id); at = batch.findIndex(id => !st(by(id)).v); if (at < 0) at = batch.length;
}
const monday = () => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - (d.getDay() + 6) % 7); return d.getTime() };
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
// There can be any number of shows. Every page draws a few and counts the rest
const sizeOf = x => CARDS.filter(c => c.show === x.id).length, bySize = () => SHOWS.map(x => [x, sizeOf(x)]).sort((a, b) => b[1] - a[1]);
const names = a => a.length > 3 ? `${a.slice(0, 2).join(', ')} and ${a.length - 2} more` : a.length > 1 ? `${a.slice(0, -1).join(', ')} and ${a.at(-1)}` : a.join('');
const nameOf = k => SHOWS.find(x => x.id === k)?.name || EP[k]?.name || '', resume = ks => ks.length > 3 ? '<a class="btn main" href="#shows-paused">See what\u2019s paused</a>' : ks.map(k => `<button class="main" data-pause="${k}">Resume${ks.length > 1 ? ' ' + esc(nameOf(k)) : ''}</button>`).join('');
// the picture: the shows in this batch, and how many cards each one gives. At most five rows
function picture(B, all) {
  const n = x => B.filter(c => c.show === x.id).length, p = set().paused, on = SHOWS.filter(n).sort((a, b) => n(b) - n(a)), top = on.slice(0, on.length > 5 ? 4 : 5), rest = on.slice(top.length), rows = top.map(x => ({ id: x.id, t: x.name, n: n(x), s: [names(x.eps.filter(e => B.some(c => c.ep === e.id)).map(e => e.name)), all === B ? plural(n(x), 'card') : `${n(x)} of ${all.filter(c => c.show === x.id).length} ready`] }));
  if (rest.length) { const m = rest.reduce((a, x) => a + n(x), 0); rows.push({ t: `${rest.length} more shows`, n: m, s: [names(rest.map(x => x.name)), plural(m, 'card')] }) }
  const kind = x => all.some(c => c.show === x.id) ? 0 : CARDS.some(c => c.show === x.id && !st(c).v && !held(c) && (p[x.id] || p[c.ep])) ? 1 : sizeOf(x) ? 2 : 3, off = SHOWS.filter(x => !n(x)).map(kind);
  const others = off.length ? `<p class="soft small">${plural(off.length, on.length ? 'other show' : 'show')}: ${['further back in line', 'paused', 'with none ready', 'with no cards yet'].map((t, k) => [off.filter(o => o === k).length, t]).filter(x => x[0]).map(x => x.join(' ')).join(', ')}. <a style="color:var(--ptext)" href="#shows">See all shows</a></p>` : '';
  if (!rows.length) return others; const R = 62, H = rows.length * R, T = 46, box = Math.max(64, Math.min(H, T + 22)); let y = (H - T) / 2;
  const band = rows.map((x, i) => { const m = i * R + R / 2, t = x.n / B.length * T, d = `M0 ${m - t / 2}C55 ${m - t / 2} 45 ${y} 100 ${y}V${y + t}C45 ${y + t} 55 ${m + t / 2} 0 ${m + t / 2}Z`; y += t; return `<path d="${d}"/>` }).join(''), inside = x => `<b>${esc(x.t)}</b>${x.s.map(t => `<small>${esc(t)}</small>`).join('')}`;
  return `<div class="src" style="--h:${H}px"><ul>${rows.map(x => `<li>${x.id ? `<button data-show="${x.id}">${inside(x)}</button>` : `<div>${inside(x)}</div>`}</li>`).join('')}</ul>
  <svg viewBox="0 0 100 ${H}" preserveAspectRatio="none" aria-hidden="true">${band}</svg>
  <div class="into" style="height:${box}px"><b>${B.length}</b>card${B.length === 1 ? '' : 's'}</div></div>${others}`;
}
const sizes = () => `<div class="sizes" role="group" aria-label="How many cards"><span>How many?</span>${[...new Set([5, 10, 20, set().size])].sort((a, b) => a - b).map(n => `<button data-size="${n}" aria-pressed="${set().size === n}">${n}</button>`).join('')}</div>`;
const cardsOf = b => b.kept.map(by).filter(Boolean), listed = b => cardsOf(b).filter(c => st(c).v !== 'keep' || st(c).late), word = c => st(c).v !== 'keep' ? NAME[st(c).v] : st(c).late ? 'Note' : '';
const score = b => { const n = listed(b).length; return n ? `${b.kept.length - n} fine, ${n} for Claude` : `all ${b.kept.length} fine` };
function getPage() {
  const s = set(), all = pool(), B = best(), n = sent().length + 1, a = nextNo(), un = WORDS.unmade?.length || 0, open = CARDS.filter(c => !st(c).v && !held(c)), stop = Object.keys(s.paused).filter(k => s.paused[k] && open.some(c => c.show === k || c.ep === k)), wait = open.filter(paused).length, ears = open.filter(c => !paused(c) && deaf(c)), blocked = wait > 0 && B.length < s.size, d = finished && S.batches[finished];
  $('view').innerHTML = `<div class="two"><section>${d ? `<div class="ask done"><p>Batch ${d.file} is saved: ${score(d)}.</p><span class="small">${listed(d).length ? 'Say \u201cdo my card feedback\u201d in Claude Code first if you want the next cards to learn from it.' : ''} <button class="quiet" id="reopen">Undo</button></span></div>` : ''}
  <h2>${blocked && !B.length ? 'Everything is paused' : B.length ? `Batch ${n}` : 'No cards left'}</h2>
  ${blocked ? `<div class="ask done"><p>${esc(names(stop.map(nameOf)))} ${stop.length > 1 ? 'are' : 'is'} paused, with ${plural(wait, 'card')} waiting.</p><div class="seg">${resume(stop)}</div></div>` : ''}
  ${B.length ? sizes() : ''}${picture(B, all)}
  ${B.length ? `<button class="${blocked ? '' : 'main '}big" id="get" ${live || !self.claude ? '' : 'disabled'}>${live || !self.claude ? `Get ${plural(B.length, 'card')} for Anki` : 'Connecting\u2026'}</button><p class="soft small" id="fmsg" aria-live="polite">${blocked ? 'That\u2019s all there is without the paused one.' : B.length < s.size ? `Only ${B.length} ${B.length === 1 ? 'is' : 'are'} ready. ${un} more new words have no card yet: ask Claude for more.` : `They get the numbers ${a} to ${a + B.length - 1}. Study them, then come back here and say which ones weren\u2019t good.`}</p><button class="quiet" id="hearfirst">Listen to them one by one first</button>` : blocked ? '' : `<p>You\u2019ve had every card that\u2019s ready. ${un} more new words have no card yet. Ask Claude for more, or pick the ones you want.</p><div class="seg"><a href="#cards-unmade"><button tabindex="-1">See those words</button></a></div>`}
  ${ears.length ? `<p class="small" style="margin-top:14px">${plural(ears.length, 'card')} ${ears.length === 1 ? 'needs' : 'need'} your ears before ${ears.length === 1 ? 'it' : 'they'} can go: ${ears.slice(0, 5).map(c => `<a style="color:var(--ptext)" href="#cards-${c.id}">${esc(c.item)}</a>`).join(', ')}${ears.length > 5 ? `, and ${ears.length - 5} more` : ''}</p>` : ''}</section>${aside()}</div>`;
}
function tip(b) {
  const l = last && by(last); if (l) return `<p><b>#${st(l).no} ${esc(l.item)}:</b> ${word(l) || 'fine after all'}</p><button data-addnote="${l.id}">${st(l).note ? 'Change the note' : 'Add a note'}</button>`;
  return saved ? `<div><p>Put <b>${esc(saved)}</b> into Anki. On your Mac, drag it onto Anki\u2019s deck list, or use File, Import. On your iPhone, share it to Anki.</p><p class="soft small">Did it turn into a folder? Open it and double-click OPEN THIS IN ANKI.</p></div>` : '<p>Tap any card that wasn\u2019t good. Its number is at the bottom of its back in Anki.</p>';
}
const cell = (x, i) => `<button data-one="${i}" class="${word(x) ? 'bad' : ''}" ${i === at ? 'aria-current="true"' : ''}><b>${st(x).no}</b><small ${word(x) ? '' : 'lang="es"'}>${esc(word(x) || x.item.split(' / ')[0])}</small></button>`;
const endText = b => saved ? 'Study them first. Then come back, tap any card that wasn\u2019t good, and press Next batch.' : `${score(b)[0].toUpperCase() + score(b).slice(1)}. Nothing said about a card means it was fine.`;
function afterPage() {
  const [, b] = out(), B = cardsOf(b), c = B[at];
  $('view').innerHTML = `<div class="two after"><section><h2>${saved ? `Batch ${b.file} is ready` : `How was batch ${b.file}?`}</h2><div class="tip" id="tip" aria-live="polite">${tip(b)}</div>
  <div class="nums2" id="nums">${B.map((x, i) => cell(x, i)).join('')}</div>
  <button class="${saved ? '' : 'main '}big" id="finish">Next batch</button><p class="soft small" id="fmsg">${endText(b)}</p><button class="quiet" id="again" style="padding:0">Get this file again</button></section>
  <aside>${c ? cardHTML(c, 0, 1) : `<section><h3>Where batch ${b.file} came from</h3>${picture(B, B)}</section>${week()}`}</aside></div>`;
}
function touch(c) {                         // a note was typed: update the number and the count, but leave the card alone, or the next tap would get lost
  const [, b] = out(), B = cardsOf(b), i = B.indexOf(c); $('nums').children[i].outerHTML = cell(c, i, new Set(B.map(x => x.show)).size > 1); $('tip').innerHTML = tip(b); $('fmsg').textContent = endText(b);
}
const week = () => { const n = sent().filter(([, b]) => new Date(b.at) >= monday()).reduce((n, [, b]) => n + b.kept.length, 0), g = set().goal; return `<section><h3>This week</h3><p>${n} of ${g} new cards</p><div class="bar ${n >= g ? 'full' : ''}"><i style="width:${Math.min(100, n / g * 100)}%"></i></div><p class="soft small">It only counts. It never stops you.</p></section>` };
const aside = () => { const s = set(); return `<aside>${week()}<section><details style="margin:0"><summary>Settings</summary><label class="field"><span>Listen first: hide the text until I ask</span><button id="listen" aria-pressed="${s.listen}">${s.listen ? 'On' : 'Off'}</button></label><label class="field"><span>Another number of cards</span><input id="size" type="number" min="1" max="50" value="${s.size}"></label><label class="field"><span>New cards a week</span><input id="goal" type="number" min="1" max="500" value="${s.goal}"></label><label class="field"><span>Anki deck, with its full name. Use :: between a deck and a deck inside it</span><input id="deck" value="${esc(s.deck)}" maxlength="200"></label></details></section></aside>` };
// A number may never mean two cards. So: only with the real saved data, not an old copy; the record goes online first, and only then into a file
let taking = 0;
async function get(cards) {
  const no = t => { const m = $('fmsg') || $('save'); m.textContent = t; taking = 0 }, taken = 'You just got a batch on your other device.'; if (taking) return; if (!live) return no('Still connecting. Try again in a moment.');
  if (!dl) return no('This view can\u2019t save files. Tell Claude \u201cmake my Anki file\u201d and you\u2019ll get it in the chat.'); taking = 1; cards = cards.filter(c => !IN[c.id]);
  const t = new Date(), id = 'b' + t.getTime(), n = sent().length + 1, first = nextNo(), other = CARDS.filter(c => !IN[c.id] && st(c).v && st(c).v !== 'keep' && !st(c).batch), skipped = hear ? batch.map(by).filter(c => !st(c).v) : [];
  const rec = { first, file: n, at: t.toISOString(), kept: cards.map(c => c.id), other: Object.fromEntries(other.map(c => [c.id, st(c).v])) }, ref = db.doc('batches/' + id), back = async t => { delete S.batches[id]; index(); store('', S); taking = 0; batch = null; hear = false; render(); no(t); await ref.delete().catch(() => {}) };
  if (!cards.length || out()) { taking = 0; return render() }
  const newer = async () => { const q = await db.collection('batches').limit(1000).get(); if (q.metadata?.fromCache) throw 0; return q.docs.map(d => [d.id, d.data()]).filter(([i, b]) => i !== id && b.first && b.first + b.kept.length > first) };
  $('fmsg') && ($('fmsg').textContent = 'Numbering the cards\u2026');
  try { if ((await newer()).length) return no(taken); await ref.set(rec); if ((await newer()).some(([i]) => i < id)) return back(taken) } catch { ref.delete().catch(() => {}); return no('No connection, so no numbers yet. Try again in a moment.') }
  const name = await make(cards, cards.map((c, i) => first + i), n, t), why = $('fmsg')?.textContent || ''; if (!name) return back(why);
  S.batches[id] = rec; index(); store('', S); taking = 0; other.forEach(c => setCard(c, { batch: id })); skipped.forEach(c => setCard(c, { skip: (st(c).skip || 0) + 1 }));
  hear = false; batch = null; at = -1; last = finished = null; saved = name; render(); scrollTo(0, 0);
}
function finish() { const [id, b] = out(); put('batches', id, { ...b, done: new Date().toISOString() }); finished = id; last = batch = null; saved = ''; at = 0; render(); scrollTo(0, 0) }
function home(sound) { out() ? afterPage() : hear ? sendPage(sound) : getPage() }

function sendPage(sound) {                  // one by one: listen, and decide before they go
  if (!batch) start();
  const B = batch.map(by), s = set(), n = v => B.filter(c => st(c).v === v).length, kept = n('keep'), dec = B.filter(c => st(c).v).length, rej = dec - kept - n('bury');
  const body = at < B.length ? cardHTML(B[at]) : `<h2>${plural(kept, 'card')} to keep</h2><p class="soft">${[n('bury') && `${n('bury')} buried`, rej && `${rej} rejected`, B.length - dec && `${B.length - dec} not decided, so still in your list`].filter(Boolean).join(', ') || 'Nothing rejected.'}</p>
    <ul class="rows" style="margin:14px 0">${B.map((c, i) => `<li><button class="go" data-at="${i}"><span lang="es">${esc(c.item)}</span><small>${esc(c.mean)}</small></button><span class="tag ${st(c).v === 'keep' ? 'keep' : ''}">${NAME[st(c).v] || 'Not decided'}</span></li>`).join('')}</ul>
    <button class="main big" id="go">${kept ? `Get ${plural(kept, 'card')} for Anki` : 'Nothing to get: go back'}</button>`;
  $('view').innerHTML = `<p style="margin-bottom:10px"><button class="quiet" id="nohear" style="padding:0">Back to the batch</button> <span class="soft small" id="fmsg" aria-live="polite"></span></p>
  <div class="two"><section><div class="dots">${B.map((c, i) => `<button data-at="${i}" class="${st(c).v === 'keep' ? 'keep' : st(c).v === 'bury' ? 'bury' : st(c).v ? 'no' : ''}" ${i === at ? 'aria-current="true"' : ''} aria-label="Card ${i + 1}, ${NAME[st(c).v] || 'not decided'}">${i + 1}</button>`).join('')}<button data-at="${B.length}" ${at >= B.length ? 'aria-current="true"' : ''} style="width:auto;padding:0 14px">Done</button></div>${body}</section>
  <div>${picture(B, B)}${aside()}<p class="soft small keys" style="margin-top:20px">Keys: space plays and pauses, R repeats, C plays the context, 1 keeps, 2 buries, 3 to 9 reject, arrows move.</p></div></div>`;
  if (B[at]) { if (sound) play(B[at]); const nx = B[at + 1]; if (nx) pre.src = 'audio/' + nx.id + '.mp3' }
}
function move(i, sound = true) { at = Math.max(0, Math.min(i, batch.length)); if (batch[at]) fresh(by(batch[at])); else au.pause(); sendPage(sound); scrollTo(0, 0) }
function go() { const keep = batch.map(by).filter(c => st(c).v === 'keep'); if (keep.length) return get(keep); hear = false; batch = null; render() }
let making = 0;
async function make(cards, nos, n, t) {     // t: when the batch was made, so a second copy of the same file never overwrites what you changed in Anki
  const msg = t => { const m = $('fmsg') || $('save'); m.textContent = t }; if (!cards.length) return msg('There are no good cards left in it.');
  if (!dl) return msg('This view can\u2019t save files. Tell Claude \u201cmake my Anki file\u201d and you\u2019ll get it in the chat.');
  if (making) return; making = 1;
  try {
    msg('Making the file\u2026'); const sound = {}, pics = {}, bytes = async f => { const r = await fetch(f); if (!r.ok) throw Error(f); return new Uint8Array(await r.arrayBuffer()) };
    await Promise.all(cards.flatMap(c => [bytes(`audio/${c.id}.mp3`).then(b => { sound[c.id] = b }), ...(c.img ? [bytes(`img/${c.id}.jpg`).then(b => { pics[c.id] = b })] : [])]));
    const data = await AnkiFile.apkg(cards.map((c, i) => ({ ...c, no: nos[i], batch: n, showName: EP[c.ep].show.name, epName: EP[c.ep].name })), sound, set().deck.trim() || 'Podcast cards', t, { link: LINK, page: true, pics });
    const filename = `audioPrime batch ${n}, ${plural(cards.length, 'card')}.zip`; await dl.save({ filename, data }); msg(`Saved: ${filename}`); return filename;
  } catch (e) { msg(e?.code === 'declined' ? 'Not saved. The cards stay ready here.' : 'The file couldn\u2019t be saved here. Tell Claude \u201cmake my Anki file\u201d and you\u2019ll get it in the chat.') } finally { making = 0 }
}

// ---- Shows
const count = (e, f) => CARDS.filter(c => c.ep === e && f(st(c), c)).length;
const wn = (k, ep) => WORDS[k].filter(w => (w.eps || [w.ep]).includes(ep)).length;      // words of one episode
const openS = new Map(); let sq = '', onlyP = false;      // what you opened, what you typed, and "only the paused ones"
const pausedIn = x => { const p = set().paused; return p[x.id] ? 'Paused' : x.eps.some(e => p[e.id]) ? 'Partly paused' : '' };
const pauseBtn = (k, what) => `<button data-pause="${k}" aria-pressed="${!!set().paused[k]}">${set().paused[k] ? `Paused. Resume this ${what}` : `Pause this ${what}`}</button>`;
function showBody(x) {
  const many = x.eps.length > 2, ep = e => `<details class="ep" data-open="${e.id}" ${openS.get(e.id) ?? !many ? 'open' : ''}><summary><b>${esc(e.name)}</b></summary>${e.note ? `<p class="soft">${esc(e.note)}</p>` : ''}
   ${e.mined ? `<div class="nums">${[[new Set(CARDS.filter(c => c.ep === e.id).map(c => c.item)).size + wn('unmade', e.id) + wn('waiting', e.id), 'new words and expressions found', ''], [count(e.id, (z, c) => !z.v && !held(c)), 'cards waiting for you', 'waiting'], [count(e.id, (z, c) => held(c)), 'on hold: a second new thing', 'held'], [count(e.id, z => z.filed), 'in Anki', 'keep'], [count(e.id, z => z.v === 'bury'), 'buried', 'bury'], [wn('unmade', e.id), 'no card yet', 'unmade'], [wn('waiting', e.id), 'waiting for a better clip', 'noclip'], [wn('skipped', e.id), 'skipped because you know them', 'skipped'], [wn('probably', e.id), 'you probably know', 'probably']].map(([n, t, g]) => `<button ${g ? `data-seg="${g}"` : 'disabled style="opacity:1"'}><b>${n}</b>${t}</button>`).join('')}</div><div class="seg">${pauseBtn(e.id, 'episode')}</div>` : ''}</details>`;
  return `<div class="seg">${pauseBtn(x.id, 'show')}</div>${x.eps.map(ep).join('')}${sizeOf(x) ? `<details data-open="rank-${x.id}" ${openS.get('rank-' + x.id) ? 'open' : ''}><summary>Its own ranked list</summary><ul class="rows">${ranked(CARDS.filter(c => c.show === x.id)).map((c, i) => row(c, i + 1)).join('')}</ul></details>` : ''}`;
}
function showsPage(only) {                 // one line a show. A tap opens it, and only then is its inside made
  if (only) { sq = ''; onlyP = only === 'paused'; if (!onlyP) { openS.set(only, true); openS.set('rank-' + only, true) } }
  $('view').innerHTML = `<h2>Shows</h2><p class="soft">Tap a show to see its episodes, or to pause it. Pausing stops new cards from it. Cards already in Anki stay.</p><div class="find"><input id="sq" type="search" placeholder="Find a show or an episode" aria-label="Find a show or an episode" value="${esc(sq)}"><button id="onlyp" aria-pressed="${onlyP}">Paused ${SHOWS.filter(pausedIn).length}</button></div><p class="soft small" id="sn" aria-live="polite"></p>` + bySize().map(([x, n]) => { const w = CARDS.filter(c => c.show === x.id && !st(c).v && !held(c)).length, open = openS.get(x.id); return `<details class="show" id="show-${x.id}" data-open="${x.id}" ${open ? 'open' : ''}><summary><h3>${esc(x.name)}</h3><span>${n ? plural(n, 'card') + (w ? `, ${w} waiting` : '') : 'no cards yet'}</span>${pausedIn(x) ? `<em>${pausedIn(x)}</em>` : ''}</summary><div class="body">${open ? showBody(x) : ''}</div></details>` }).join('');
  sift(); if (only && !onlyP) $('show-' + only)?.scrollIntoView();
}
function sift() {
  const t = plain(sq.trim()), hit = SHOWS.filter(x => { const y = (!t || plain([x.name, ...x.eps.map(e => e.name)].join(' ')).includes(t)) && (!onlyP || pausedIn(x)); $('show-' + x.id).hidden = !y; return y }).length;
  $('sn').textContent = hit ? hit < SHOWS.length ? `${hit} of ${plural(SHOWS.length, 'show')}` : plural(hit, 'show') : t ? 'No show or episode has that name.' : 'Nothing is paused.';
}
$('view').addEventListener('toggle', e => { const d = e.target, k = d.dataset?.open; if (!k || !d.isConnected) return; openS.set(k, d.open); const b = d.matches('.show') && d.querySelector('.body'); if (b && d.open && !b.firstChild) b.innerHTML = showBody(SHOWS.find(x => x.id === k)) }, true);
$('view').addEventListener('input', e => { if (e.target.id === 'sq') { sq = e.target.value; sift() } });
$('view').addEventListener('click', e => { const b = e.target.closest('#onlyp'); if (b) { onlyP = !onlyP; b.setAttribute('aria-pressed', onlyP); sift() } });
const tag = c => { const s = st(c); return s.v === 'keep' ? s.filed ? 'In Anki' : 'Kept' : NAME[s.v] || (held(c) ? 'On hold' : 'Waiting') };
const row = (c, n) => `<li>${n ? `<span class="tag">${n}</span>` : ''}<button class="go" data-card="${c.id}"><span lang="es">${st(c).no ? `<b>#${st(c).no}</b> ` : ''}${esc(c.item)}</span><small>${esc(c.mean)}</small><small>${esc(EP[c.ep].show.name)}</small></button><span class="tag">${LEVEL[lv(c)]}</span><span class="tag ${st(c).v === 'keep' ? 'keep' : ''}">${tag(c)}</span></li>`;

// ---- Cards and word lists
const SEG = { all: ['All', () => 1], waiting: ['Waiting', (s, c) => !s.v && !held(c)], held: ['On hold', (s, c) => held(c)], keep: ['Kept', s => s.v === 'keep'], bury: ['Buried', s => s.v === 'bury'], no: ['Rejected', s => s.v && !['keep', 'bury', 'easy'].includes(s.v)], easy: ['Known', s => s.v === 'easy'] };
const LIST = { unmade: ['No card yet', 'New to you, with a usable clip, but no card has been made. Tap the ones you want next.', [['want', 'Make a card'], ['known', 'I know it']]], noclip: ['Waiting for a better clip', 'No clean clip in this episode. They come back when a later episode has one.', [['known', 'I know it']]], probably: ['Probably know', 'Words with no card in your Anki that look basic. Tap any you don\u2019t know.', [['want', 'I don\u2019t know it']]], skipped: ['Skipped as known', 'Left out because you have a card with this meaning. If a match is wrong, say so.', [['want', 'Wrong, I don\u2019t know it']]], mine: ['Words you asked for', 'Claude makes these next.', []] };
const slug = s => plain(s).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
const wid = (l, w) => `${l}-${slug(w.i)}-${slug(w.m).slice(0, 24)}`;
function listOf(k) { return k === 'mine' ? Object.entries(S.words).filter(([, w]) => w.do === 'want').map(([id, w]) => ({ i: w.item, m: w.mean || '', l: w.line || '', id })) : WORDS[k === 'noclip' ? 'waiting' : k] }
function cardsPage() {
  if (openCard) { $('view').innerHTML = `<div style="max-width:700px;margin:0 auto"><p class="tag" style="margin-bottom:10px">${tag(openCard)}</p>${cardHTML(openCard, 1, st(openCard).no ? 2 : 0)}</div>`; return }
  $('view').innerHTML = `<h2>Cards</h2><input id="q" type="search" placeholder="A card\u2019s number, Spanish or English" aria-label="Search" value="${esc(q)}" style="max-width:460px"><div class="seg" role="group" aria-label="Cards">${Object.entries(SEG).map(([k, [t, g]]) => `<button data-seg="${k}" aria-pressed="${seg === k}">${t} ${CARDS.filter(c => g(st(c), c)).length}</button>`).join('')}</div><div class="seg" role="group" aria-label="Words without a card">${Object.entries(LIST).map(([k, [t]]) => `<button data-seg="${k}" aria-pressed="${seg === k}">${t} ${listOf(k).length}</button>`).join('')}</div><div id="list">${listHTML()}</div>`;
}
function listHTML() {
  const f = plain(q), isW = LIST[seg]; let out;
  if (isW) {
    const a = listOf(seg).filter(w => !f || plain(w.i + ' ' + w.m + ' ' + w.l).includes(f));
    out = `<p class="soft">${isW[1]}</p><ul class="rows">${a.slice(0, more).map(w => { const id = w.id || wid(seg, w), d = S.words[id]?.do; return `<li><span class="g"><b lang="es">${esc(w.i)}</b>: ${esc(w.m)}${w.h ? `<small>Your card: ${esc(w.h)}</small>` : ''}<small lang="es">${esc(w.l)}</small></span>${seg === 'mine' ? `<button data-un="${esc(id)}">Remove</button>` : isW[2].map(([k, t]) => `<button data-w="${esc(id)}" data-do="${k}" aria-pressed="${d === k}">${t}</button>`).join('')}</li>` }).join('')}</ul>${a.length > more ? `<button id="more" style="margin-top:14px">Show ${Math.min(100, a.length - more)} more of ${a.length}</button>` : ''}${a.length ? '' : `<p style="padding:20px 0">${f ? 'Nothing matches that search.' : 'Nothing here yet.'}</p>`}`;
  } else {
    const a = ranked(CARDS).filter(c => SEG[seg][1](st(c), c) && (!f || (/^#?\d+$/.test(f.trim()) ? st(c).no === +f.trim().replace('#', '') : plain(c.item + ' ' + c.mean + ' ' + c.en + ' ' + c.text.map(x => x[0]).join(' ')).includes(f))));
    out = `<ul class="rows">${a.map(c => row(c)).join('')}</ul>${a.length ? '' : `<p style="padding:20px 0">${f ? 'Nothing matches that search.' : { bury: 'Nothing buried.', held: 'Nothing on hold.', no: 'Nothing rejected.', keep: 'Nothing kept yet.', easy: 'Nothing marked as known yet.' }[seg] || 'No cards here.'}</p>`}`;
  }
  return out;
}

// ---- History
function historyPage() {
  const b = Object.entries(S.batches).sort((a, z) => z[1].at.localeCompare(a[1].at)), fb = Object.entries(S.feedback).sort((a, z) => z[1].at.localeCompare(a[1].at)), miss = fb.filter(([, x]) => x.kind === 'word').length;
  const when = t => new Date(t).toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' });
  $('view').innerHTML = `<div class="two"><section><h2>History</h2>${b.map(([id, x]) => {
    const its = x.kept.filter(i => by(i)).map(i => [i, st(by(i)).v]), o = [...its, ...Object.entries(x.other || {})], of = x.first ? its : o, rej = of.filter(([, v]) => v !== 'keep' && v !== 'bury').length, good = x.kept.some(i => by(i) && st(by(i)).v === 'keep');
    return `<div class="ep"><p><b>${x.from ? esc(x.from) : x.file ? `Batch ${x.file}, cards ${range(x)}` : 'Decided on the page'}</b>, ${when(x.at)}${x.first && !x.done ? ', not finished' : ''}</p><p class="soft small">${of.length ? Math.round(rej / of.length * 100) : 0}% rejected</p><div class="bar"><i style="width:${of.length ? rej / of.length * 100 : 0}%"></i></div><ul class="rows">${o.map(([i, v]) => by(i) ? `<li><button class="go" data-card="${i}"><span lang="es">${st(by(i)).no ? `<b>#${st(by(i)).no}</b> ` : ''}${esc(by(i).item)}</span></button><span class="tag ${v === 'keep' ? 'keep' : ''}">${v === 'keep' ? tag(by(i)) : NAME[v]}</span></li>` : '').join('')}</ul>${x.first && good ? `<button data-file="${id}" style="margin-top:12px">Get this Anki file again</button>` : ''}</div>` }).join('') || '<p>No batches yet. They appear here after your first one.</p>'}<p class="soft small" id="fmsg" aria-live="polite" style="margin-top:10px"></p></section>
  <aside><section><h3>Words Claude missed</h3><p>${miss} so far</p><p class="soft small">These are the words you added yourself. It\u2019s the only count of what Claude misses.</p></section><section><h3>Your notes to Claude</h3>${fb.length ? `<ul class="rows">${fb.map(([, x]) => `<li><span class="g">${esc(x.text)}<small>${{ word: 'Missing word', missed: 'Missed while listening' }[x.kind] || 'Feedback'}, ${when(x.at)}</small></span></li>`).join('')}</ul>` : '<p class="soft">None yet. Use Tell Claude at the top of any page.</p>'}</section><section><button id="copy">Copy all my decisions</button> <span id="cm" class="small" aria-live="polite"></span></section></aside></div>`;
}

// ---- pages and clicks
// ---- Flow: where every card is now, drawn as a climb from its show to Anki. One dot is one card; its color is how common the word is, its place in line is its real rank. The shows are a list below, because there can be any number of them
const FLOW = { done: ['Done, in Anki', 'Batches you finished. You said nothing bad about these cards.'], study: ['In Anki now', 'The batch you\u2019re studying. Come back and say which ones weren\u2019t good.'], tray: ['Next batch', 'These go to Anki when you get the next batch.'], line: ['In line, best first', 'Next up, in rank order, from all your shows. When a card above leaves, everything behind it moves up.'], paused: ['Paused by you', 'These could be in line, but you paused their show or episode.'], hold: ['On hold', 'Not ready for you yet: a second new thing in the clip, a word you said you don\u2019t know, or another card comes first. You can still open one and decide on it.'], out: ['Left out', 'You knew it, buried it, or said what was wrong with it.'], words: ['words with no card yet', ''] };
const calm = matchMedia('(prefers-reduced-motion:reduce)');
let F = { at: null, z: null, pick: null, all: false, zone: '', run: 0, sim: false, opened: 0 };   // at: what is drawn right now, so a change can move from there
const LIST7 = () => ({ done: [], study: [], tray: [], line: [], paused: [], hold: [], out: [] });
function stages() {
  const z = LIST7(), next = best().map(c => c.id), T = new Set(next);
  const at = c => { const s = st(c); return s.v && s.v !== 'keep' ? 'out' : s.no ? S.batches[s.batch].done ? 'done' : 'study' : T.has(c.id) ? 'tray' : s.v ? 'line' : held(c) || deaf(c) ? 'hold' : paused(c) ? 'paused' : 'line' };
  const rest = pool().map(c => c.id); CARDS.forEach(c => z[at(c)].push(c.id)); z.tray = next; z.line = rest.filter(id => !T.has(id));
  for (const k of ['paused', 'hold', 'out']) z[k] = ranked(z[k].map(by)).map(c => c.id); for (const k of ['study', 'done']) z[k].sort((a, b) => IN[a].no - IN[b].no); return z;
}
// where it's stuck. A batch that's out comes first, because the next one waits for you. With nothing in line, a pause does
function stuck(z) {
  const turn = z.line.length + z.tray.length; if (z.study.length) return ['study', z.study.length]; if (!turn && z.paused.length) return ['paused', z.paused.length];
  return [['turn', turn], ['hold', z.hold.length], ['paused', z.paused.length]].reduce((a, b) => b[1] > a[1] ? b : a);
}
const pitch = 28, MAX = 60;
function layout(z, W) {
  const side = z.hold.length || z.out.length, sw = side ? Math.max(112, W * .3) : 0, gap = side ? 26 : 0, mw = W - sw - gap, Z = {}, dots = {}, slots = [];
  const put = (k, x, y, w) => {
    const per = Math.max(1, Math.floor((w - 16) / pitch)), n = Math.min(MAX, z[k].length), cells = k === 'tray' ? Math.max(n, Math.min(MAX, set().size)) : n, rows = Math.ceil(cells / per), at = i => ({ x: x + 22 + i % per * pitch, y: y + 54 + Math.floor(i / per) * pitch });
    z[k].forEach((id, i) => dots[id] = { ...at(Math.min(i, MAX - 1)), k, o: i < MAX ? 1 : 0 }); if (k === 'tray') for (let i = 0; i < cells; i++) slots.push(at(i));
    Z[k] = { x, y, w, h: 40 + (rows ? rows * pitch + 8 : 0) }; return y + Z[k].h;
  };
  let y = 2; for (const k of ['done', 'study', 'tray', 'line', 'paused']) if (k !== 'paused' || z.paused.length) y = put(k, 2, y, mw - 4) + 28;
  let b = 0; if (z.out.length) b = put('out', mw + gap, 2, sw - 2) + 24;
  if (z.hold.length) b = put('hold', mw + gap, Math.max(b, Z.line.y), sw - 2) + 28;
  y = Math.max(y, b); Z.words = { x: 2, y, w: W - 4, h: 42 }; y += 42;
  return { W, H: y + 2, Z, dots, slots, mw };
}
const mix = (a, b, t) => a + (b - a) * t, ease = t => t < .5 ? 4 * t * t * t : 1 - (2 - 2 * t) ** 3 / 2;
const face = (id, k) => { const c = by(id), v = st(c).v, sh = F.pick && c.show !== F.pick ? 'dim ' : ''; return k === 'out' ? [sh + 'x', v === 'easy' ? '\u2713' : v === 'bury' ? '\u2013' : '\u00d7'] : [sh + (k === 'hold' ? 'h' : 'l' + lv(c)), lv(c)] };
const mineOnly = l => F.pick ? l.filter(id => by(id).show === F.pick) : l, wordsOnly = l => F.pick ? l.filter(w => (w.eps || [w.ep]).some(e => EP[e]?.show.id === F.pick)) : l;
function counts(zn) {                             // the number in each box: every card, or only the show you picked
  const from = F.pick ? ' from ' + nameOf(F.pick) : '';
  document.querySelectorAll('.zone:not([hidden])').forEach(g => { const k = g.dataset.zone, n = k === 'words' ? wordsOnly(WORDS.unmade).length : mineOnly(F.z[k]).length; g.querySelector('.n').textContent = n; g.setAttribute('aria-label', k === 'words' ? `${n} words with no card yet${from}` : `${FLOW[k][0]}: ${plural(n, 'card')}${from}${k === zn ? '. Most cards are stopped here' : ''}`) });
}
function moveTo(z, fast) {                        // draws stage lists z, moving everything from where it is
  const svg = $('climb'); if (!svg) return; const W = svg.parentNode.clientWidth, to = layout(z, W), neck = stuck(z), zn = neck[0] === 'turn' ? 'tray' : neck[0];
  let from = F.at && F.at.W === W ? F.at : { ...to, dots: Object.fromEntries(Object.keys(to.dots).map(id => [id, { x: to.mw / 2, y: to.H - 40, o: 0 }])) }; const run = ++F.run;
  F.z = z; svg.querySelectorAll('.zone').forEach(g => { const k = g.dataset.zone, on = !!to.Z[k]; g.toggleAttribute('hidden', !on); g.classList.toggle('neck', neck[1] > 0 && k === zn) }); counts(zn);
  const ids = Object.keys(to.dots), moved = ids.filter(id => { const a = from.dots[id], b = to.dots[id]; return !a || a.k !== b.k || a.x !== b.x || a.y !== b.y });
  // whoever is highest leaves first
  moved.sort((a, b) => (to.dots[a].y - to.dots[b].y) || (to.dots[a].x - to.dots[b].x)); const lag = {}, stepBy = Math.min(38, 900 / (moved.length || 1)); moved.forEach((id, i) => lag[id] = i * stepBy);
  for (const id of ids) { const g = svg.querySelector(`[data-dot="${id}"]`), [cl, t] = face(id, to.dots[id].k); g.setAttribute('class', 'dot ' + cl); g.lastChild.textContent = t }
  const dur = 700, total = dur + (moved.length ? lag[moved.at(-1)] : 0), t0 = performance.now(), els = Object.fromEntries(ids.map(id => [id, svg.querySelector(`[data-dot="${id}"]`)]));
  const frame = now => {
    if (run !== F.run || !svg.isConnected) return; const ms = fast || calm.matches ? 1e9 : now - t0, zt = ease(Math.min(1, ms / 600)), cur = { W, mw: to.mw, H: mix(from.H, to.H, zt), Z: {}, dots: {}, slots: to.slots };
    for (const k in to.Z) { const a = from.Z[k] || to.Z[k], b = to.Z[k]; cur.Z[k] = { x: mix(a.x, b.x, zt), y: mix(a.y, b.y, zt), w: mix(a.w, b.w, zt), h: mix(a.h, b.h, zt) } }
    for (const id of ids) {
      const b = to.dots[id], a = from.dots[id] || b, t = ease(Math.max(0, Math.min(1, (ms - (lag[id] || 0)) / dur))), far = a.k !== b.k; let x = mix(a.x, b.x, t), y = mix(a.y, b.y, t);
      if (far) { const side = b.k === 'hold' || b.k === 'out' || a.k === 'hold', cx = side ? (a.x + b.x) / 2 : to.mw / 2, u = 1 - t; x = u * u * a.x + 2 * u * t * cx + t * t * b.x }   // through the neck between two boxes
      cur.dots[id] = { x, y, k: t < 1 ? a.k : b.k, o: mix(a.o ?? 1, b.o, Math.min(1, t * 3)) }; els[id].setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)})`); els[id].setAttribute('opacity', cur.dots[id].o);
    }
    paint(svg, cur, zn, neck[1]); F.at = cur; if (ms < Math.max(total, 600)) requestAnimationFrame(frame); else F.at = { ...to };
  };
  frame(t0);
}
function paint(svg, L, zn, n) {
  svg.setAttribute('viewBox', `0 0 ${L.W} ${L.H.toFixed(1)}`); svg.style.height = L.H + 'px';
  for (const k in L.Z) { const g = svg.querySelector(`[data-zone="${k}"]`), b = L.Z[k], r = g.firstChild; g.setAttribute('transform', `translate(${b.x} ${b.y})`); r.setAttribute('width', b.w); r.setAttribute('height', b.h) }
  const Z = L.Z, cx = L.mw / 2, main = ['done', 'study', 'tray', 'line', 'paused'].filter(k => Z[k]); let d = '', bar = '';
  main.forEach((k, i) => { const up = Z[main[i - 1]]; if (!up) return; const a = Z[k].y, b = up.y + up.h, m = (a + b) / 2, shut = n && k === zn, w = shut ? -14 : 8; d += `M${cx - 26} ${a}Q${cx - w} ${m} ${cx - 26} ${b}H${cx + 26}Q${cx + w} ${m} ${cx + 26} ${a}Z`; if (shut) bar = `M${cx - 34} ${m}H${cx + 34}` });
  if (Z.hold) { const y = Z.line.y + 20; d += `M${Z.line.x + Z.line.w} ${y - 8}H${Z.hold.x}V${y + 8}H${Z.line.x + Z.line.w}Z` }
  if (Z.out) { const o = Z.out, s = Z.tray.y + 28 > o.y + o.h ? Z.tray : Z.line; d += `M${s.x + s.w} ${s.y + 12}H${o.x + o.w / 2 - 8}V${o.y + o.h}H${o.x + o.w / 2 + 8}V${s.y + 28}H${s.x + s.w}Z` }
  if (Z.words) { const b = Z[main.at(-1)], y0 = b.y + b.h; d += `M${cx - 8} ${y0}H${cx + 8}V${Z.words.y}H${cx - 8}Z` }
  $('pipes').setAttribute('d', d);
  const g = $('gate'); g.setAttribute('d', bar);
  $('slots').innerHTML = L.slots.map(s => `<circle cx="${s.x + (Z.tray.x - 2)}" cy="${s.y}" r="11.5"/>`).join('');
}
function headline(z) {
  const [k, n] = stuck(z), s = set(), ks = Object.keys(s.paused).filter(p => s.paused[p] && z.paused.some(id => by(id).show === p || by(id).ep === p)), b = out()?.[1], two = z.hold.filter(id => by(id).hold).length;
  const r = { study: () => [`Batch ${b.file} is with you: ${plural(n, 'card')}`, 'Study them in Anki, then say which ones weren\u2019t good. The next batch moves up after that.', '<a class="btn main" href="#send">How was it?</a>'], turn: () => [`${plural(n, 'card')} ready for you`, `The first ${z.tray.length} go next. Each batch you take lets the rest climb.`, '<a class="btn main" href="#send">Get the next batch</a>'], hold: () => [`${plural(n, 'card')} ${n === 1 ? 'is' : 'are'} on hold`, `${two} ${two === 1 ? 'has' : 'have'} a second new thing in the clip.${n - two ? ` ${n - two} ${n - two === 1 ? 'waits' : 'wait'} for something else.` : ''}`, '<button class="main" data-zone="hold">See them</button>'], paused: () => [`${plural(n, 'card')} stuck behind a pause`, `You paused ${esc(names(ks.map(nameOf)))}. ${z.line.length + z.tray.length ? 'The other cards can still climb.' : 'No new card can climb until you resume it.'}`, resume(ks)] }[k]();
  return n ? { k, h: r[0], p: r[1], b: r[2] } : { k: 'words', h: 'No cards are waiting', p: `${WORDS.unmade.length} new words have no card yet. Ask Claude for more.`, b: '<a class="btn main" href="#cards-unmade">See those words</a>' };
}
const why = c => c.hold ? 'Also new in the clip: ' + c.hold : held(c) || (deaf(c) ? 'The transcript is unclear here. It needs your ears.' : '');
function panel(z) {
  const x = SHOWS.find(x => 'show-' + x.id === F.zone);
  if (x) { const has = k => z[k].filter(id => by(id).show === x.id).length, p = Object.keys(FLOW).filter(k => z[k] && has(k)); return `<h3>${esc(x.name)}</h3>${x.eps.slice(0, 3).map(e => `<p class="soft">${esc(e.name)}${e.note ? '. ' + esc(e.note) : ''}</p>`).join('')}${x.eps.length > 3 ? `<p class="soft">And ${plural(x.eps.length - 3, 'more episode')}.</p>` : ''}${p.length ? `<ul class="rows" style="margin-top:8px">${p.map(k => `<li><button class="go" data-zone="${k}">${FLOW[k][0]}</button><b>${has(k)}</b></li>`).join('')}</ul>` : ''}<div class="seg"><button data-show="${x.id}">Open its page</button></div>` }
  const k = F.zone, l = k === 'words' ? [] : mineOnly(z[k] || []), more = l.length > 12, from = F.pick ? ' from ' + esc(nameOf(F.pick)) : '';
  if (k === 'words') return `<h3>${wordsOnly(WORDS.unmade).length} words with no card yet${from}</h3><p class="soft">New to you, with a usable clip, but Claude hasn\u2019t made the card. Another ${wordsOnly(WORDS.waiting).length} wait for a better clip.</p><div class="seg"><a class="btn" href="#cards-unmade">Pick the ones you want</a></div>`;
  return `<h3>${FLOW[k][0]}: ${plural(l.length, 'card')}${from}</h3><p class="soft">${FLOW[k][1]}</p>${k === 'hold' ? `<ul class="rows">${l.map(id => `<li><button class="go" data-card="${id}"><span lang="es">${esc(by(id).item)}</span><small>${esc(why(by(id)))}</small></button></li>`).join('')}</ul>` : l.length ? `<ul class="rows">${l.slice(0, 12).map(id => row(by(id), k === 'line' || k === 'paused' ? z[k].indexOf(id) + 1 : 0)).join('')}</ul>${more ? `<p class="soft small" style="padding-top:10px">And ${l.length - 12} more on the Cards page.</p>` : ''}` : '<p style="padding-top:10px">Nothing here now.</p>'}`;
}
function flowPage() {
  const z = stages(), h = headline(z), old = F.opened && store('-climb'), now = Object.fromEntries(Object.entries(z).flatMap(([k, l]) => l.map(id => [id, k]))), diff = old ? Object.keys(now).filter(id => old[id] && old[id] !== now[id]) : []; F.opened = 0;
  F.sim = false; if (!F.zone || (z[F.zone] && !z[F.zone].length)) F.zone = h.k === 'turn' ? 'tray' : h.k;
  $('view').innerHTML = `<div class="two flow"><section><div class="stop" id="cap" aria-live="polite"><h2>${h.h}</h2><p>${h.p}</p><div class="seg">${h.b}<button id="sim">Preview the climb</button></div>${diff.length ? `<p class="soft small">Since you last looked, ${plural(diff.length, 'card')} moved.</p>` : ''}</div>${sizes()}
  <div id="only" aria-live="polite"></div><div class="climb"><svg id="climb" role="group" aria-label="Where every card is, from the bottom up to Anki"><path id="pipes"/><path id="gate"/>${Object.entries(FLOW).map(([k, [t]]) => `<g class="zone z-${k}" data-zone="${k}" role="button" tabindex="0"><rect rx="14"/><text x="12" y="27"><tspan class="n"></tspan><tspan class="t" dx="7">${k === 'line' ? 'In line' : k === 'study' && out() ? `In Anki now: batch ${out()[1].file}` : t}</tspan></text></g>`).join('')}<g id="slots"></g>${CARDS.map(c => `<g class="dot" data-dot="${c.id}" opacity="0"><circle r="11.5"/><text y="5" text-anchor="middle"></text></g>`).join('')}</svg></div>
  <p class="soft small">Each dot is one card. Its number is how often you\u2019d hear it: 1 is every day, 4 is rare. A box draws its first ${MAX} cards. Tap a box to see what\u2019s inside.</p><h3 style="margin-top:26px">Shows <span class="soft">${SHOWS.length}</span></h3><p class="soft small">Tap a show to find its cards above.</p><div id="shl">${showList()}</div></section><aside id="zone">${panel(z)}</aside></div>`;
  pick(); only();
  if (!F.at && diff.length) { const o = LIST7(); for (const id in now) o[old[id] in o ? old[id] : now[id]].push(id); moveTo(o, 1); const run = F.run; setTimeout(() => { if (run === F.run) moveTo(z) }, calm.matches ? 0 : 500) } else moveTo(z);
  store('-climb', now);
}
const pick = () => document.querySelectorAll('.zone').forEach(g => g.classList.toggle('sel', !F.sim && g.dataset.zone === F.zone));
const FEW = 5;                                    // rows before "Show all"
function showList() {
  const a = bySize(), most = a[0]?.[1] || 1, cut = a.length > FEW + 1 && !F.all, l = cut ? a.filter(([x], i) => i < FEW || x.id === F.pick) : a;
  return l.map(([x, n]) => `<button class="srow" data-pick="${x.id}" aria-pressed="${F.pick === x.id}" aria-label="${esc(x.name)}: ${n ? plural(n, 'card') : 'no cards yet'}"><span>${esc(x.name)}</span>${n ? `<i style="width:${Math.max(1.5, n / most * 100).toFixed(1)}%"></i><b>${n}</b>` : '<small>no cards yet</small>'}</button>`).join('') + (a.length > FEW + 1 ? `<button class="quiet" id="allshows" aria-expanded="${F.all}">${F.all ? 'Show fewer' : `Show all ${a.length}`}</button>` : '');
}
function only() {                                 // says which show is lit up, and whether some of its cards are too far back to be drawn
  if (!F.pick) { $('only').innerHTML = ''; return }
  const line = F.z ? F.z.line : [], mine = mineOnly(line), far = mine.filter(id => line.indexOf(id) >= MAX).length, lit = CARDS.filter(c => c.show === F.pick).length - far;
  const t = !lit && !far ? 'has no cards yet.' : lit ? `is lit up.${far ? ` ${plural(far, 'more card')} in line ${far === 1 ? 'is' : 'are'} too far back to be drawn.` : ''}` : `has ${plural(far, 'card')} in line, too far back to be drawn. The first is number ${line.indexOf(mine[0]) + 1}.`;
  $('only').innerHTML = `<p><b>${esc(nameOf(F.pick))}</b> ${t}</p><button id="unpick">Show every card</button>`;
}
function pickShow(id) {
  F.pick = F.pick === id ? null : id; if (!F.pick) { const h = headline(stages()); F.zone = h.k === 'turn' ? 'tray' : h.k } else F.zone = 'show-' + id;
  document.querySelectorAll('.dot').forEach(g => g.classList.toggle('dim', !!F.pick && by(g.dataset.dot).show !== F.pick)); document.querySelectorAll('[data-pick]').forEach(b => b.setAttribute('aria-pressed', b.dataset.pick === F.pick));
  counts(document.querySelector('.zone.neck')?.dataset.zone); only(); if (!F.sim) { $('zone').innerHTML = panel(stages()); pick() }
  const up = $('only').getBoundingClientRect().top; if (F.pick && up < 0) $('only').scrollIntoView({ behavior: calm.matches || -up > 1.5 * innerHeight ? 'auto' : 'smooth', block: 'start' });
}
function openZone(k) { if (F.sim) return; F.zone = k; $('zone').innerHTML = panel(stages()); pick(); if (innerWidth <= 860) $('zone').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth', block: 'start' }) }
// A run-through that saves nothing: resume, then take every batch and find every card fine
function preview() {
  const z = stages(), size = set().size, line = l => ranked(l.map(by)).map(c => c.id), wasPaused = z.paused.length, steps = [], snap = t => steps.push([t, JSON.parse(JSON.stringify(z))]), gone = new Set();
  const fill = () => { while (z.line.length && z.tray.length < size) z.tray.push(z.line.shift()) };
  z.line = line([...z.line, ...z.paused]); z.paused = []; fill(); snap(wasPaused ? 'You resume, and the line fills up.' : 'This is where you are.'); let n = sent().length;
  for (let r = 0; (z.tray.length || z.study.length) && r < 40; r++) {
    z.study.forEach(id => gone.add(id)); z.done.push(...z.study); z.study = z.tray; z.tray = []; const free = z.hold.filter(id => { const c = by(id); return !c.hold && c.after && gone.has(c.after) && !unknown(c) }); z.hold = z.hold.filter(id => !free.includes(id)); z.line = line([...z.line, ...free]); fill();
    snap(z.study.length ? `Batch ${++n}: ${plural(z.study.length, 'card')} ${z.study.length === 1 ? 'goes' : 'go'} to Anki, and the rest move up.${free.length ? ` ${free.length} on hold ${free.length === 1 ? 'joins' : 'join'} the line.` : ''}` : z.hold.length ? `${plural(z.hold.length, 'card')} ${z.hold.length === 1 ? 'is' : 'are'} still on hold` : 'Every card made it');
  }
  const took = n - sent().length; F.sim = true; pick(); $('zone').hidden = true; let i = 0; const cap = $('cap');
  const tick = () => {
    if (!F.sim || !cap.isConnected) return; const [t, s] = steps[i], end = i === steps.length - 1;
    cap.innerHTML = `<h2>${t}</h2><p>${end ? `It took ${plural(took, 'batch').replace('batchs', 'batches')} of ${size}, if every card is fine.${z.hold.length ? ' The hold is the next bottleneck: most of those clips have a second new thing in them.' : ''}` : 'Preview only. Nothing is saved.'}</p><div class="seg">${end ? '<button id="sim">Play it again</button>' : ''}<button id="unsim" class="${end ? 'main' : ''}">Back to now</button></div>`;
    moveTo(s); i++; if (!end) setTimeout(tick, i === 1 ? 2100 : 1700);
  }; tick();
}
document.addEventListener('keydown', e => { const g = e.target.closest?.('g[data-zone]'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopImmediatePropagation(); openZone(g.dataset.zone) } }, true);
$('view').addEventListener('click', e => { const g = e.target.closest('[data-zone]'), b = e.target.closest('button'); if (g) openZone(g.dataset.zone); else if (b?.dataset.pick) pickShow(b.dataset.pick); else if (b?.id === 'unpick') pickShow(F.pick); else if (b?.id === 'allshows') { F.all = !F.all; $('shl').innerHTML = showList(); $('allshows').focus({ preventScroll: true }) } else if (b?.id === 'sim') { if (F.sim) { F.sim = false; F.at = null; flowPage() } preview() } else if (b?.id === 'unsim') flowPage() });
let fw = 0; addEventListener('resize', () => { if (page === 'flow' && $('climb') && innerWidth !== fw) { fw = innerWidth; if (!F.sim) moveTo(stages(), 1) } });

// ---- pages and clicks
function render(sound) { document.querySelectorAll('#nav a').forEach(a => a.getAttribute('href') === '#' + page ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')); ({ send: home, flow: flowPage, shows: showsPage, cards: cardsPage, history: historyPage })[page](sound) }
function route() {
  const [p, x] = [location.hash.slice(1).split('-')[0] || 'send', location.hash.slice(1).split('-').slice(1).join('-')], o = out(); au.pause(); page = ['send', 'flow', 'shows', 'cards', 'history'].includes(p) ? p : 'send'; openCard = null; F.opened = 1;
  if (page === 'cards' && by(x) && o?.[1].kept.includes(x)) { page = 'send'; at = cardsOf(o[1]).indexOf(by(x)); last = null; saved = ''; fresh(by(x)); revealed = true; home(); render(); return show1(1) }      // the number on the Anki card brings you here
  if (page === 'cards' && x) { if (by(x)) { openCard = by(x); fresh(openCard); revealed = true } else if (SEG[x] || LIST[x]) { seg = x; more = 60 } }
  if (page === 'send') { if (o) { at = -1; last = null } else if (hear) { if (!batch) start(); if (batch[at]) fresh(by(batch[at])) } }
  render(page === 'shows' ? x : undefined); scrollTo(0, page === 'shows' && x ? scrollY : 0);
}
const now = () => by(document.querySelector('.card')?.dataset.id);
const show1 = f => { const e = $('note'), y = e?.getBoundingClientRect(); if (y && (f || y.bottom > innerHeight || y.top < 0)) $('one').scrollIntoView() };
const one = i => { at = i; last = null; const x = cardsOf(out()[1])[at]; fresh(x); revealed = true; home(); show1() };
$('view').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset, c = now();
  if (b.id === 'play') toggle(c); else if (b.id === 'replay') repeat(c); else if (b.id === 'near') nearby(c); else if (b.id === 'hid') { revealed = true; const n = $('note').value; store('-n' + c.id, n || null); render() }
  else if (d.v) { choose(c, d.v) }
  else if (d.ear) { setCard(c, { heard: d.ear }); b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)) }
  else if (d.as) {                         // "I don't know this": the clip isn't i+1 for you
    const on = !st(c).hard?.includes(d.as), h = new Set(st(c).hard || []); on ? h.add(d.as) : h.delete(d.as); setCard(c, { hard: [...h] });
    put('words', 'mine-' + slug(d.as), { item: d.as, mean: d.hm, line: c.text.map(x => x[0]).join(' '), from: c.id, do: on ? 'want' : '', at: new Date().toISOString() });
    if (on && !st(c).v && page === 'send' && hear) { const i = at; batch = null; start(); const n = batch.findIndex((id, k) => k >= i && !st(by(id)).v); if (n >= 0) at = n; if (batch[at]) fresh(by(batch[at])); sendPage(); scrollTo(0, 0); say(`\u201c${d.as}\u201d joined your list, and that card is on hold. Here\u2019s another one.`) } else render() }
  else if (d.hw) { const on = b.getAttribute('aria-pressed') !== 'true', h = new Set(st(c).hard || []); on ? h.add(d.hw) : h.delete(d.hw); b.setAttribute('aria-pressed', on); setCard(c, { hard: [...h] }); put('words', 'mine-' + slug(d.hw), { item: d.hw, mean: d.hm || '', line: c.text.map(x => x[0]).join(' '), from: c.id, do: on ? 'want' : '', at: new Date().toISOString() }) }
  else if (d.lv) { setCard(c, { lv: +d.lv }); store('-n' + c.id, $('note').value || null); render(); const t = document.querySelector('.lvl'); if (t) t.open = true }
  else if (d.at) move(+d.at); else if (b.id === 'back') move(at - 1); else if (b.id === 'skip') move(at + 1); else if (b.id === 'go') go();
  else if (b.id === 'get') get(best()); else if (b.id === 'hearfirst') { hear = true; batch = null; start(); if (batch[at]) fresh(by(batch[at])); render(); scrollTo(0, 0) } else if (b.id === 'nohear') { hear = false; render(); scrollTo(0, 0) }
  else if (d.size) { setting({ size: +d.size }); batch = null; render() } else if (b.id === 'finish') finish(); else if (b.id === 'reopen') { put('batches', finished, { ...S.batches[finished], done: '' }); finished = null; at = -1; render() }
  else if (d.one) { saved = ''; one(+d.one) } else if (b.id === 'tonums') scrollTo(0, 0); else if (d.addnote) { at = cardsOf(out()[1]).indexOf(by(d.addnote)); home(); show1(); $('note').focus() }
  else if (b.id === 'again' || d.file) { const x = d.file ? S.batches[d.file] : out()[1], l = cardsOf(x).filter(c => st(c).v === 'keep'); make(l, l.map(c => st(c).no), x.file, new Date(x.at)) }
  else if (d.show) location.hash = 'shows-' + d.show; else if (d.seg) { q = ''; if (page === 'cards' && location.hash === '#cards-' + d.seg) route(); else location.hash = 'cards-' + d.seg }
  else if (d.card) { location.hash = 'cards-' + d.card } else if (b.id === 'tolist') location.hash = 'cards-' + seg;
  else if (d.pause) { const p = { ...set().paused, [d.pause]: !set().paused[d.pause] }; setting({ paused: p }); const lost = CARDS.filter(c => !st(c).v && !held(c) && (c.show === d.pause || c.ep === d.pause)).length; if (p[d.pause] && lost) setTimeout(say, 900, `Paused. ${plural(lost, 'card')} ${lost === 1 ? 'is' : 'are'} waiting in it${pool().length ? '' : ', and nothing else has cards'}.`); batch = null; const y = scrollY; render(); scrollTo(0, y) }
  else if (d.w) { const [l] = d.w.split('-'), w = listOf(l).find(w => wid(l, w) === d.w), on = b.getAttribute('aria-pressed') !== 'true'; put('words', d.w, { item: w.i, mean: w.m, line: w.l, list: l, do: on ? d.do : '', at: new Date().toISOString() }); const y = scrollY; render(); scrollTo(0, y) }
  else if (d.un) { put('words', d.un, { ...S.words[d.un], do: '' }); render() } else if (b.id === 'more') { more += 100; const y = scrollY; render(); scrollTo(0, y) }
  else if (b.id === 'listen') { setting({ listen: !set().listen }); if (c && !out()) fresh(c); render() }
  else if (b.id === 'copy') { const t = CARDS.filter(c => st(c).v).map(c => `${st(c).no ? '#' + st(c).no : c.id} ${c.item}: ${NAME[st(c).v]}${st(c).heard ? ' (heard: ' + st(c).heard + ')' : ''}${st(c).note ? ' - ' + st(c).note : ''}`).concat(Object.values(S.feedback).map(x => `${x.kind}: ${x.text}`)).join('\n'); navigator.clipboard.writeText(t).then(() => $('cm').textContent = 'Copied. Paste it to Claude.', () => $('cm').textContent = 'Copying was blocked here.') }
});
function choose(c, v) {
  const mine = page === 'send' && out() && cardsOf(out()[1]).includes(c); decide(c, v); if (page === 'send' && !mine && (out() || !hear)) { stale = false; render(); return say(`${c.item}: ${NAME[v]}`) }
  if (mine) { last = c.id; saved = ''; revealed = true; at = cardsOf(out()[1]).indexOf(c); home(); if (v === 'hard') $('hard').scrollIntoView({ block: 'center' }); else scrollTo(0, 0); return }
  if (openCard && IN[c.id]) { const y = scrollY; render(); scrollTo(0, y); if (v === 'hard') $('hard').scrollIntoView({ block: 'center' }); return say(`#${st(c).no} ${c.item}: ${NAME[v]}. You can add a note.`) }
  if (openCard) { if (v === 'hard') { render(); $('hard').scrollIntoView({ block: 'center' }) } else location.hash = 'cards-' + seg; return }
  if (v === 'hard') { revealed = true; sendPage(); $('hard').scrollIntoView({ block: 'center' }); return }      // stays, so you can tap the words
  const n = batch.findIndex((id, i) => i > at && !st(by(id)).v); move(n < 0 ? batch.length : n);
}
function keepNote() {
  const e = $('note'), c = e && now(); if (!c || !st(c).v) return; const v = e.value.trim(); store('-n' + c.id, null); if (v === (own(c).note || '')) return;
  setCard(c, { note: v, ...(IN[c.id] ? { late: !!v } : {}) }); if (page === 'send' && out()) { last = c.id; saved = ''; touch(c) }
}
document.addEventListener('visibilitychange', () => { if (document.hidden) keepNote() }); $('view').addEventListener('focusout', e => { if (e.target.id === 'note' && e.target.isConnected) keepNote(); setTimeout(() => stale && refresh(), 1500) });
$('view').addEventListener('input', e => { const i = e.target.id; if (i === 'q') { q = e.target.value; more = 60; $('list').innerHTML = listHTML() } else if (i === 'note') store('-n' + now().id, e.target.value || null) });
$('view').addEventListener('change', e => { const i = e.target.id, v = e.target.value; if (i === 'size' || i === 'goal') { const n = Math.round(+v); if (n > 0) { setting({ [i]: n }); if (i === 'size') batch = null; render() } } if (i === 'deck' && v.trim()) setting({ deck: v.trim() }) });
$('tell').onclick = () => { $('fbx').value = store('-fb') || ''; $('fb').returnValue = ''; $('fb').showModal() };
$('how').onclick = () => {                  // the text is in index.html; only the counts are worked out here, the same way as on Flow
  const z = CARDS.length && stages(), n = k => z[k].length;
  $('infonow').textContent = z ? `Right now: ${n('tray')} in the next batch, ${n('line')} ready behind ${n('tray') === 1 ? 'it' : 'them'}, ${n('hold')} on hold, ${n('paused')} paused.` : ''; $('infonow').hidden = !z; $('info').showModal(); $('info').scrollTop = 0;
};
$('fbx').oninput = e => store('-fb', e.target.value);
$('fb').addEventListener('close', () => { const t = $('fbx').value.trim(), k = document.querySelector('[name=kind]:checked').value; if ($('fb').returnValue !== 'yes' || !t) return; put('feedback', 'f' + Date.now(), { kind: k, text: t, page, card: now()?.id || '', at: new Date().toISOString() }); store('-fb', ''); if (page === 'history') render() });
addEventListener('keydown', e => {
  if (e.key === 'Enter' && e.target.id === 'note' && page === 'send' && out()) { e.target.blur(); return scrollTo(0, 0) }
  const c = now(); if (!c || $('fb').open || $('info').open || /INPUT|TEXTAREA|SUMMARY/.test(e.target.tagName) || e.metaKey || e.ctrlKey || e.altKey) return; const k = e.key;
  if (k === ' ') { e.preventDefault(); if (!e.repeat) toggle(c) } else if (k === 'r' || k === 'R') repeat(c); else if (k === 'c' || k === 'C') nearby(c); else if (k === 'Enter' && !revealed) { e.preventDefault(); revealed = true; render() }
  else if (k >= '1' && k <= '9') { e.preventDefault(); choose(c, ['keep', 'bury', ...WHY.map(w => w[0])][k - 1]) } else if (page !== 'send') return; else if (out()) { const n = at + { ArrowLeft: -1, ArrowRight: 1 }[k]; if (cardsOf(out()[1])[n]) one(n) } else if (k === 'ArrowLeft' && at) move(at - 1); else if (k === 'ArrowRight') move(at + 1);
});
addEventListener('keyup', e => { if (e.key === ' ' && e.target.tagName === 'BUTTON' && now() && !$('fb').open && !$('info').open) e.preventDefault() });      // Firefox would press the button a second time
addEventListener('hashchange', route);
const same = o => JSON.stringify(o, (k, v) => v && typeof v === 'object' && !Array.isArray(v) ? Object.fromEntries(Object.entries(v).sort(([a], [b]) => a < b ? -1 : 1)) : v);
function refresh() {                        // something changed on another device: same place, new facts. Never while you're typing
  if (taking || /INPUT|TEXTAREA/.test(document.activeElement?.tagName) || $('fb').open) { stale = true; return } stale = false; const id = now()?.id, y = scrollY;
  if (page === 'send') { if (out()) at = cardsOf(out()[1]).findIndex(c => c.id === id); else if (hear) { batch = null; start(); const n = batch.indexOf(id); if (n >= 0) at = n } }
  render(); scrollTo(0, y);
}

(async () => {
  try {
    const get = f => fetch('data/' + f + '.json').then(r => { if (!r.ok) throw Error(f); return r.json() });
    [CARDS, SHOWS, WORDS] = await Promise.all(['cards', 'shows', 'words'].map(get)); LINK = await get('site').then(x => x.link, () => '');
  } catch { $('view').innerHTML = '<h2>The cards didn\u2019t load</h2><p>Check your connection and open the page again. Nothing you decided is lost.</p>'; return }
  SHOWS.forEach(s => s.eps.forEach(e => EP[e.id] = { ...e, show: s }));
  const L = store(''); if (L) for (const k in S) S[k] = { ...L[k] }; pend = store('-pend') || {}; index();
  const known = !!L; let shown = known, dirty = false; if (known) route(); const show = () => { if (!shown) { shown = true; route() } };
  const use = n => self.claude?.use ? Promise.race([self.claude.use(n).catch(() => null), new Promise(r => setTimeout(r, 60000, null))]) : null;
  use('downloads')?.then(x => { dl = x });
  const off = 'What you decide is kept in this browser.', wait = setTimeout(() => { say('Not connected yet. ' + off, 1); show() }, 9000), got = new Set();
  db = await use('db'); if (!db) { clearTimeout(wait); say('Not connected. ' + off, 1); return show() }
  Object.keys(S).forEach(k => db.collection(k).limit(1000).onSnapshot(q => {
    if (q.metadata?.fromCache) return;                                        // only the real saved data counts; this browser keeps its own copy
    const m = {}; q.docs.forEach(d => m[d.id] = d.data()); for (const p in pend) { const [c, id] = p.split('/'); if (c === k) m[id] = pend[p] }
    if (same(m) !== same(S[k])) { S[k] = m; dirty = true } const first = got.size < 5; got.add(k); if (got.size < 5) return;
    if (dirty) { index(); store('', S) } if (first) { live = true; clearTimeout(wait); say(''); flush() }
    if (!shown) show(); else if (dirty) refresh(); else if (first && page === 'send' && !out() && !hear) render(); dirty = false;
  }, () => { clearTimeout(wait); say('Couldn\u2019t read your saved decisions. ' + off, 1); show() }));
})();
}
