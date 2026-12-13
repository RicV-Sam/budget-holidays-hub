const controls = document.querySelector('#dir-filters');
const input = document.querySelector('#guide-search');
const buttons = [...controls.querySelectorAll('button')];
const sections = [...document.querySelectorAll('[data-section]')];
const output = document.querySelector('#dir-count');
let group = 'all';
function terms(s) {
  return s
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/['’]/g, '')
    .split(/[^a-z0-9]+/)
    .filter((t) => t && !['and', 'to', 'in', 'the', 'or', 'vs', 'for'].includes(t));
}
const rows = [...document.querySelectorAll('[data-topics]')].map((row) => ({
  row,
  category: row.closest('section').id,
  text: terms([row.textContent, row.querySelector('a').pathname, row.dataset.topics].join(' ')).join(' '),
}));
function update() {
  const words = terms(input.value);
  let count = 0;
  rows.forEach(({ row, category, text }) => {
    row.hidden = (group !== 'all' && group !== category) || !words.every((w) => text.includes(w));
    if (!row.hidden) count++;
  });
  sections.forEach((s) => (s.hidden = !s.querySelector('li:not([hidden])')));
  buttons.forEach((b) => b.setAttribute('aria-pressed', b.dataset.group === group));
  output.textContent = count
    ? count + (count === 1 ? ' guide' : ' guides')
    : 'No guides match. Select All guides or try a shorter search.';
  return count;
}
input.addEventListener('input', update);
buttons.forEach((b) =>
  b.addEventListener('click', () => {
    group = b.dataset.group;
    if (group === 'all') input.value = '';
    update();
  }),
);
document.querySelector('.directory').addEventListener('click', (e) => {
  const a = e.target.closest('[data-topics] a');
  if (a)
    window.gtag?.('event', 'guide_select', {
      guide_id: a.pathname.split('/')[2],
      source_area: 'directory',
      result_count: rows.filter((item) => !item.row.hidden).length,
    });
});
controls.hidden = false;
update();
if (location.hash === '#guide-search') input.focus();
