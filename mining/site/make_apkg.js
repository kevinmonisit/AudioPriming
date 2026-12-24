// Claude makes the file by hand:  node make_apkg.js <site folder> "<deck name>" <out.apkg> c02 c25 ...
const fs = require('fs'), { apkg } = require('./anki.js');
(async () => {
  const [dir, deck, out, ...ids] = process.argv.slice(2), all = JSON.parse(fs.readFileSync(dir + '/data/cards.json')), shows = JSON.parse(fs.readFileSync(dir + '/data/shows.json'));
  const eps = Object.fromEntries(shows.flatMap(s => s.eps.map(e => [e.id, [s.name, e.name]])));
  const cards = all.filter(c => !ids.length || ids.includes(c.id)).map(c => ({ ...c, showName: eps[c.ep][0], epName: eps[c.ep][1] }));
  const sound = Object.fromEntries(cards.map(c => [c.id, new Uint8Array(fs.readFileSync(`${dir}/audio/${c.id}.mp3`))]));
  fs.writeFileSync(out, await apkg(cards, sound, deck, new Date())); console.log(cards.length, 'cards in', out);
})();
