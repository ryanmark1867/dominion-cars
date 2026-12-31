// Vehicles assembled in Canada. Checked December 31, 2026 against docs/SOURCES.md.
// Assembly moves: re-check this list at least every model year.
const G = 'https://www.guideautoweb.com/en/makes/';
const CARS = [
  {n:'Toyota RAV4 Hybrid',a:'rav4',k:'suv hybrid',c:'#cf202d',p:'Cambridge and Woodstock, Ont.',w:'Toyota also builds the RAV4 elsewhere, and the plug-in comes from Japan. Confirm the 2.',m:'https://www.toyota.ca/en/vehicles/rav4/overview/',r:G+'toyota/rav4/2026/'},
  {n:'Honda CR-V',a:'crv',k:'suv hybrid',c:'#8f978a',p:'Alliston, Ont.',w:'Gas and hybrid. Honda also builds the CR-V in the U.S. Confirm the 2.',m:'https://www.honda.ca/en/crv',r:G+'honda/cr-v/2026/'},
  {n:'Honda Civic Sedan',a:'civic',k:'car hybrid',c:'#c3c8ca',p:'Alliston, Ont.',w:'Gas and hybrid sedans only. The Civic Hatchback is built in Indiana.',m:'https://www.honda.ca/en/civic_sedan',r:G+'honda/civic/2026/'},
  {n:'Lexus NX',a:'nx',k:'suv hybrid',c:'#eceff0',p:'Ontario (Toyota Canada)',w:'NX 350 and 350h. The 450h+ plug-in comes from Japan.',m:'https://www.lexus.ca/en/vehicles/nx/overview/',r:G+'lexus/nx/2026/'},
  {n:'Lexus RX',a:'rx',k:'suv hybrid',c:'#a35a42',p:'Cambridge, Ont.',w:'Gas and hybrid. The 450h+ plug-in comes from Japan.',m:'https://www.lexus.ca/en/vehicles/rx/overview/',r:G+'lexus/rx/2026/'},
  {n:'Chrysler Pacifica',a:'pacifica',k:'van hybrid',c:'#1d4260',p:'Windsor, Ont.',w:'Gas, plus the 2026 plug-in hybrid.',m:'https://www.chrysler.ca/en/pacifica',r:G+'chrysler/pacifica/2026/'},
  {n:'Chrysler Grand Caravan',a:'caravan',k:'van',c:'#a01f2b',p:'Windsor, Ont.',w:'The lower-priced sibling of the Pacifica.',m:'https://www.chrysler.ca/en/grandcaravan',r:G+'chrysler/grand-caravan/2026/'},
  {n:'Dodge Charger',a:'charger',k:'car electric',c:'#f08a1d',p:'Windsor, Ont.',w:'Two or four doors. The Daytona version is the only electric car built in Canada.',m:'https://www.dodge.ca/en/charger',r:G+'dodge/charger/2026/'},
  {n:'Chevrolet Silverado 1500',a:'silverado',k:'truck',c:'#2f7fd6',p:'Oshawa, Ont.',w:'Also built in the U.S. and Mexico, and its future in Oshawa is uncertain. The GMC Sierra is not built here. Confirm the 2.',m:'https://www.chevrolet.ca/en/trucks/silverado-1500',r:G+'chevrolet/silverado-1500/2026/'},
  {n:'Chevrolet Silverado HD',a:'silveradohd',k:'truck',c:'#2a4563',p:'Oshawa, Ont.',w:'Also built in the U.S. Confirm the 2.',m:'https://www.chevrolet.ca/en/trucks/silverado-hd',r:G+'chevrolet/silverado-2500hd/2026/'},
  {n:'Ford Super Duty',a:'superduty',k:'truck',c:'#8a807a',p:'Oakville, Ont.',w:'F-250 to F-450. Oakville only started in 2026, and Ford also builds these in the U.S. Confirm the 2.',m:'https://www.ford.ca/trucks/super-duty/',r:G+'ford/super-duty/2026/'}
];
