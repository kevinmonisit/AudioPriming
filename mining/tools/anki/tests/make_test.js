// node make_test.js <out.apkg> <deck> <key>...   made-up cards, with the website's own package code
const { apkg } = require('../../../site/anki.js'), [out, deck, ...keys] = process.argv.slice(2);
const cards = keys.map((id, i) => ({ id, ep: 'none', no: 900 + i, batch: 0, item: 'hola', mean: 'hello', en: 'Hello.', t: '0:01', showName: 'Test', epName: 'Test', wave: [10, 60, 30], mark: [[0, .5]], text: [['Hola,', 1], ['güey.', 0]] }));
apkg(cards, Object.fromEntries(keys.map(k => [k, new Uint8Array(400).fill(7)])), deck, new Date()).then(b => require('fs').writeFileSync(out, b));
