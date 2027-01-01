// Tells where a vehicle was built from the first character of its VIN. Nothing is sent anywhere.
// Some codes are shared by several countries: these name the ones that build cars a Canadian shopper is likely to meet.
const US = 'the United States';
const FIRST = {1:US,4:US,5:US,7:US,2:'Canada',3:'Mexico',J:'Japan',K:'South Korea',S:'the United Kingdom',W:'Germany',Z:'Italy',
  L:'China',M:'India, Indonesia or Thailand',N:'Turkey',R:'Taiwan',T:'Czechia or Hungary',U:'Slovakia or Romania',V:'France, Spain or Austria',X:'the Netherlands',Y:'Sweden, Finland or Belgium',A:'South Africa',6:'Australia',9:'Brazil'};
// Returns {kind: 'empty'|'bad'|'ca'|'us'|'other'|'unknown', country?}. Anything after the first character is ignored.
function readVin(raw) {
  const c = String(raw).toUpperCase().replace(/[\s-]/g, '')[0];
  if (!c) return {kind: 'empty'};
  if (!/[A-HJ-NPR-Z0-9]/.test(c)) return {kind: 'bad'};
  const country = FIRST[c];
  return {kind: !country ? 'unknown' : country === 'Canada' ? 'ca' : country === US ? 'us' : 'other', country};
}
if (typeof module !== 'undefined') module.exports = {readVin};
