const test = require('node:test'), assert = require('node:assert');
const {readVin, checkDigitOK} = require('../js/vin.js');
const is = (v, kind, country) => { const r = readVin(v); assert.equal(r.kind, kind, v); if (country) assert.equal(r.country, country, v); };
test('Canada and the U.S.', () => { is('2', 'ca'); is('2hg-fe2', 'ca'); for (const v of ['1', '4', '5', '7SA', '7F', '70', '71']) is(v, 'us'); });
test('7A to 7E is New Zealand, not the U.S.', () => { is('7A', 'other', 'New Zealand'); is('7E', 'other', 'New Zealand'); is('7', 'more'); });
test('other countries', () => { is('3', 'other', 'Mexico'); is('J', 'other', 'Japan'); is('KN', 'other', 'South Korea'); is('L', 'other', 'China'); is('W', 'other', 'Germany'); is('YV', 'other', 'Sweden'); is('SA', 'other', 'the United Kingdom'); });
test('bad and unknown input', () => { is('', 'empty'); is('2HI', 'bad'); is('2'.repeat(18), 'bad'); is('0', 'unknown'); is('KA', 'unknown'); });
test('check digit', () => {
  assert.ok(checkDigitOK('1M8GDM9AXKP042788')); assert.ok(checkDigitOK('11111111111111111'));
  assert.equal(readVin('1M8GDM9AXKP042788').typo, false); assert.equal(readVin('1M8GDM9AXKP042789').typo, true);
  assert.ok(!readVin('JM8GDM9AXKP042789').typo);
});
