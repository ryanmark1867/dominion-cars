const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const {readVin} = require('../js/vin.js');
const is = (v, kind, country) => { const r = readVin(v); assert.equal(r.kind, kind, v); if (country) assert.equal(r.country, country, v); };
test('Canada and the U.S.', () => { is('2', 'ca'); for (const v of ['1', '4', '5', '7']) is(v, 'us'); });
test('other countries', () => { is('3', 'other', 'Mexico'); is('j', 'other', 'Japan'); is('K', 'other', 'South Korea'); is('S', 'other', 'the United Kingdom'); is('W', 'other', 'Germany'); is('Z', 'other', 'Italy'); is('L', 'other', 'China'); });
test('only the first character counts', () => { is(' 2hg-fe2', 'ca'); is('1M8GDM9AXKP042788', 'us'); });
test('bad and unknown input', () => { is('', 'empty'); for (const v of ['I', 'o', 'Q', '?', 'é']) is(v, 'bad'); is('0', 'unknown'); });
test('every button on the home page gives an answer that matches its colour', () => {
  const html = fs.readFileSync(path.join(__dirname, '../index.html'), 'utf8'), hits = [...html.matchAll(/class="(ca|us|other)" data-vin="(.)"/g)];
  assert.equal(hits.length, 11); for (const [, kind, c] of hits) is(c, kind);
});
