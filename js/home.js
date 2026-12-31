{
  const $ = s => document.querySelector(s), box = $('#verdict'), vin = $('#vin');
  const say = (cls, head, text) => { box.className = cls; box.replaceChildren(Object.assign(document.createElement('b'), {textContent: head}), Object.assign(document.createElement('p'), {textContent: text})); };
  const show = () => {
    const r = readVin(vin.value);
    const typo = r.typo ? ' One character looks mistyped, because the VIN’s built-in check does not add up. Compare it with the car.' : '';
    if (r.kind === 'empty') say('', 'Enter a VIN, or just its first character', 'The answer appears here. Your VIN stays in your browser.');
    else if (r.kind === 'bad') say('', 'That is not a complete, valid VIN', r.why);
    else if (r.kind === 'more') say('', 'Add the second character', `Several countries share VINs that start with ${r.first}.`);
    else if (r.kind === 'unknown') say('', 'We don’t recognize that code', 'Ask the seller which plant built the vehicle.');
    else if (r.kind === 'ca') say('ca', 'Built in Canada', 'This is the one to buy.' + typo);
    else if (r.kind === 'us') say('us', 'Built in the United States', 'Walk away. Ask for one with a VIN that starts with 2, or one built outside the U.S.' + typo);
    else say('other', `Points to ${r.country}, not the U.S.`, 'A fair choice if no Canadian-built vehicle meets your needs. On overseas brands the code can name the automaker’s home country, so ask which plant built it.');
  };
  vin.addEventListener('input', show);
  document.querySelectorAll('[data-vin]').forEach(b => b.addEventListener('click', () => { vin.value = b.dataset.vin; show(); }));
  show();

  const list = $('#cars');
  const draw = f => {
    const hits = CARS.filter(c => f === 'all' || c.k.split(' ').includes(f));
    list.innerHTML = hits.map(c => `<li>${carSVG(c.a, c.c)}<h3>${c.n}</h3><p><b>${c.p}</b></p><p class="warn">${c.w}</p><div class="go"><a href="${c.m}" aria-label="${c.n}: manufacturer’s site">Manufacturer</a><a href="${c.r}" aria-label="${c.n}: news and reviews at The Car Guide">Reviews</a></div></li>`).join('');
    $('#count').textContent = `${hits.length} of ${CARS.length} vehicles shown`;
  };
  document.querySelectorAll('[data-f]').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('[data-f]').forEach(x => x.setAttribute('aria-pressed', x === b)); draw(b.dataset.f);
  }));
  draw('all');
}
