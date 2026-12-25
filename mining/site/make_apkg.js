// Claude makes the file by hand:  node make_apkg.js <site folder> "<deck name>" <out.apkg> <batch number> <first card number> c02 c25 ...
// LINK=<address of the card website> puts a link on each card's number.
const fs = require('fs'), { apkg } = require('./anki.js');
(async () => {
  const [dir, deck, out, batch, from, ...ids] = process.argv.slice(2), all = JSON.parse(fs.readFileSync(dir + '/data/cards.json')), shows = JSON.parse(fs.readFileSync(dir + '/data/shows.json'));
  const eps = Object.fromEntries(shows.flatMap(s => s.eps.map(e => [e.id, [s.name, e.name]])));
  const cards = (ids.length ? ids.map(i => all.find(c => c.id === i)) : all).map((c, i) => ({ ...c, showName: eps[c.ep][0], epName: eps[c.ep][1], no: +from + i, batch: +batch }));
  const sound = Object.fromEntries(cards.map(c => [c.id, new Uint8Array(fs.readFileSync(`${dir}/audio/${c.id}.mp3`))]));
  const pics = Object.fromEntries(cards.filter(c => c.img).map(c => [c.id, new Uint8Array(fs.readFileSync(`${dir}/img/${c.id}.jpg`))]));
  fs.writeFileSync(out, await apkg(cards, sound, deck, new Date(), { link: process.env.LINK, pics })); console.log(cards.length, 'cards in', out);
})();
