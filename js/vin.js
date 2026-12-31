// Works out where a vehicle was built from its VIN. Nothing is sent anywhere.
const ORDER = 'ABCDEFGHJKLMNPRSTUVWXYZ1234567890';
// First character plus a range for the second: only the car-building countries a Canadian shopper is likely to meet.
const PAIRS = [['K','L','R','South Korea'],['S','A','M','the United Kingdom'],['S','N','T','Germany'],['S','U','Z','Poland'],['T','J','P','Czechia'],['T','R','V','Hungary'],['U','5','7','Slovakia'],['V','A','E','Austria'],['V','F','R','France'],['V','S','W','Spain'],['X','L','R','the Netherlands'],['Y','A','E','Belgium'],['Y','F','K','Finland'],['Y','S','W','Sweden'],['M','A','E','India'],['M','F','K','Indonesia'],['M','L','R','Thailand'],['N','L','R','Turkey'],['R','F','K','Taiwan'],['A','A','H','South Africa'],['9','A','E','Brazil'],['7','A','E','New Zealand'],['7','F','0','the United States']];
const ONE = {1:'the United States',4:'the United States',5:'the United States',2:'Canada',3:'Mexico',J:'Japan',L:'China',W:'Germany',Z:'Italy',6:'Australia'};
function checkDigitOK(v) {
  const val = c => /\d/.test(c) ? +c : ({A:1,B:2,C:3,D:4,E:5,F:6,G:7,H:8,J:1,K:2,L:3,M:4,N:5,P:7,R:9,S:2,T:3,U:4,V:5,W:6,X:7,Y:8,Z:9})[c];
  const sum = [8,7,6,5,4,3,2,10,0,9,8,7,6,5,4,3,2].reduce((s, w, i) => s + w * val(v[i]), 0) % 11;
  return v[8] === (sum === 10 ? 'X' : String(sum));
}
// Returns {kind: 'empty'|'bad'|'more'|'ca'|'us'|'other'|'unknown', country?, typo?}
function readVin(raw) {
  const v = String(raw).toUpperCase().replace(/[\s-]/g, '');
  if (!v) return {kind: 'empty'};
  if (/[^A-HJ-NPR-Z0-9]/.test(v)) return {kind: 'bad', why: 'VINs use only digits and letters, and never the letters I, O or Q. Check for a 1 or a 0.'};
  if (v.length > 17) return {kind: 'bad', why: 'That is more than 17 characters. A modern VIN has exactly 17.'};
  let country = ONE[v[0]];
  if (!country) {
    const mine = PAIRS.filter(p => p[0] === v[0]);
    if (mine.length && v.length < 2) return {kind: 'more', first: v[0]};
    const i = ORDER.indexOf(v[1]), hit = mine.find(p => i >= ORDER.indexOf(p[1]) && i <= ORDER.indexOf(p[2]));
    if (!hit) return {kind: 'unknown'};
    country = hit[3];
  }
  const kind = country === 'Canada' ? 'ca' : country === 'the United States' ? 'us' : 'other';
  // The check digit is mandatory in North America only.
  return {kind, country, typo: v.length === 17 && kind !== 'other' && !checkDigitOK(v)};
}
if (typeof module !== 'undefined') module.exports = {readVin, checkDigitOK};
