{
  const $ = s => document.querySelector(s), box = $('#verdict'), vin = $('#vin');
  const say = (cls, head, text) => { box.className = cls; box.replaceChildren(Object.assign(document.createElement('b'), {textContent: head}), Object.assign(document.createElement('p'), {textContent: text})); };
  const show = () => {
    const r = readVin(vin.value);
    document.querySelectorAll('[data-vin]').forEach(b => b.setAttribute('aria-pressed', b.dataset.vin === vin.value));
    if (r.kind === 'empty') say('', 'Pick or type the first character', 'The answer appears here.');
    else if (r.kind === 'bad') say('', 'VINs don’t use that character', 'They never use I, O or Q. Look again: it may be a 1 or a 0.');
    else if (r.kind === 'unknown') say('', 'We don’t recognize that code', 'It isn’t a U.S. code, but ask the seller which plant built the vehicle.');
    else if (r.kind === 'ca') say('ca', 'Built in Canada', 'This is the one to buy.');
    else if (r.kind === 'us') say('us', 'Built in the United States', 'Walk away. Ask for one with a VIN that starts with 2, or one built outside the U.S.');
    else say('other', `Points to ${r.country}, not the U.S.`, 'A fair choice if no Canadian-built vehicle meets your needs. On overseas brands the code can name the automaker’s home country, so ask which plant built it.');
  };
  const reveal = () => box.scrollIntoView({block: 'nearest'});
  // The box holds one character: a pasted VIN keeps its first, and typing again replaces what is there.
  vin.addEventListener('input', e => {
    const v = vin.value.toUpperCase().replace(/[\s-]/g, '');
    vin.value = (e.inputType === 'insertText' || e.inputType === 'insertCompositionText') ? v.slice(-1) : v.slice(0, 1);
    show(); reveal();
  });
  vin.addEventListener('focus', () => vin.select());
  document.querySelectorAll('[data-vin]').forEach(b => b.addEventListener('click', () => { vin.value = b.dataset.vin; show(); reveal(); }));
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
