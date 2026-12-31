// The highway scene behind the home page headline.
{
  const tree = (x, y, h, f) => `<path d="M${x} ${y - h} L${x + h * .2} ${y - h * .55} L${x + h * .11} ${y - h * .57} L${x + h * .28} ${y - h * .2} L${x + h * .06} ${y - h * .22} V${y} H${x - h * .06} V${y - h * .22} L${x - h * .28} ${y - h * .2} L${x - h * .11} ${y - h * .57} L${x - h * .2} ${y - h * .55}Z" fill="${f}"/>`;
  let trees = '';
  for (let i = 0; i < 46; i++) trees += tree(i * 36 - 10 + (i * 53 % 19), 712, 54 + (i * 37 % 58), i % 3 ? '#1d5a4a' : '#17483c');
  document.querySelector('#scene').innerHTML = `<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fbccb"/><stop offset="1" stop-color="#e9f1e4"/></linearGradient></defs>
  <rect width="1600" height="900" fill="url(#sky)"/>
  <path d="M0 560 Q180 470 380 540 T800 500 T1220 540 T1600 480 V900 H0Z" fill="#8fb9b4"/>
  <path d="M0 640 Q260 560 520 630 T1040 600 T1600 620 V900 H0Z" fill="#558f83"/>${trees}
  <path d="M0 704 H1600 V900 H0Z" fill="#6f8a5e"/><path d="M0 728 H1600 V900 H0Z" fill="#363e42"/><path d="M0 738 H1600" stroke="#eef2ef" stroke-width="5"/>
  <path d="M0 822 H1600" stroke="#ffc629" stroke-width="7" stroke-dasharray="78 46"/>
  <g transform="translate(130 777) scale(.6)">${carGroup('pacifica', '#1d4260')}</g><g transform="translate(640 777) scale(.6)">${carGroup('rav4', '#cf202d')}</g><g transform="translate(1110 777) scale(.6)">${carGroup('silverado', '#2f7fd6')}</g>`;
}
