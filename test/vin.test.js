const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const {readVin} = require('../js/vin.js');
const is = (v, kind, country) => { const r = readVin(v); assert.equal(r.kind, kind, v); if (country) assert.equal(r.country, country, v); };
test('Canada and the U.S.', () => { is('2', 'ca'); for (const v of ['1', '4', '5', '7']) is(v, 'us'); });
test('other countries', () => { is('3', 'other', 'Mexico'); is('j', 'other', 'Japan'); is('K', 'other', 'South Korea'); is('S', 'other', 'the United Kingdom'); is('W', 'other', 'Germany'); is('Z', 'other', 'Italy'); is('L', 'other', 'China'); });
test('only the first character counts', () => { is(' 2hg-fe2', 'ca'); is('1M8GDM9AXKP042788', 'us'); });
test('bad and unknown input', () => { is('', 'empty'); for (const v of ['I', 'o', 'Q', '?', 'é']) is(v, 'bad'); is('0', 'unknown'); });
test('every button on the home page gives an answer', () => {
  const html = fs.readFileSync(path.join(__dirname, '../index.html'), 'utf8'), keys = [...html.matchAll(/data-vin="(.)"/g)].map(m => m[1]);
  assert.equal(keys.join(''), '214573JKSWZ'); for (const c of keys) assert.ok(['ca', 'us', 'other'].includes(readVin(c).kind), c);
});
