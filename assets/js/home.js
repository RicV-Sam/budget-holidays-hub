import { calculateBudget, ukExample, spendingLimit, money } from './budget-model.js';

const el = (id) => document.getElementById(id);
const gbp = (pence) => money(pence).replace(/\.00$/, '');
const valid = (id) => el(id).validity.valid;
let solo = false;

function render() {
  el('two').setAttribute('aria-pressed', !solo);
  el('one').setAttribute('aria-pressed', solo);
  el('open-cost').disabled = !valid('room');
  if (!valid('room')) {
    el('amount').textContent = '—';
    el('unit').textContent = '';
    el('total').textContent = 'Enter a room price in pounds, with up to two decimal places.';
    return;
  }
  const budget = ukExample({ solo });
  budget.costs.accommodation.amount = el('room').valueAsNumber;
  const result = calculateBudget(budget);
  const room = result.rows.find((row) => row.id === 'accommodation').pence;
  const saving = room / 2;
  el('amount').textContent = gbp(result.perPersonPence);
  el('unit').textContent = solo ? 'solo' : 'each';
  el('total').textContent = solo
    ? gbp(result.totalPence - saving) + ' each if sharing'
    : gbp(result.totalPence) + ' for two';
  el('intro').textContent =
    gbp(room / result.nights) +
    ' for one room per night, ' +
    (solo ? 'paid by one adult.' : 'shared by two adults.');
  el('pers').textContent = solo ? 'Solo' : 'Each';
  el('rows').replaceChildren();
  for (const row of result.rows.filter((row) => row.status === 'known')) {
    const tr = document.createElement('tr');
    const th = document.createElement('th');
    th.scope = 'row';
    th.textContent = row.id === 'accommodation' ? 'Room for six nights' : row.label;
    if (row.basis === 'person-day')
      th.textContent += ' · ' + gbp(row.pence / result.days / result.people) + ' a day';
    tr.append(th);
    tr.insertCell().textContent = gbp(row.pence / result.people);
    el('rows').append(tr);
  }
  el('share').textContent = gbp(result.perPersonPence);
  el('save').textContent =
    'Sharing this room saves ' +
    gbp(saving) +
    ' per person over six nights. The other allowances stay at ' +
    gbp((result.totalPence - room) / result.people) +
    ' per person.';
}
function recordEstimateChange() {
  if (valid('room')) window.gtag?.('event', 'budget_estimate_changed', { tool: 'homepage' });
}
for (const id of ['one', 'two']) {
  el(id).onclick = () => {
    if (solo === (id === 'one')) return;
    solo = id === 'one';
    render();
    recordEstimateChange();
  };
}
el('room').oninput = render;
el('room').onchange = recordEstimateChange;
el('open-cost').onclick = () => {
  el('breakdown').showModal();
  window.gtag?.('event', 'budget_breakdown', { tool: 'homepage' });
};
el('reset').onclick = () => {
  solo = false;
  el('room').value = ukExample().costs.accommodation.amount;
  render();
  el('breakdown').close();
};
el('breakdown').querySelector('.close').onclick = () => el('breakdown').close();

function cap() {
  el('balance').textContent = '';
  if (!valid('budget') || !valid('extras')) {
    el('limit').textContent = 'Enter both amounts in pounds, including 0 for no extras.';
    return;
  }
  const { bookingPence, remainingPence, capPence } = spendingLimit({
    people: 2,
    each: el('budget').valueAsNumber,
    extras: el('extras').valueAsNumber,
    quote: valid('offer') && el('offer').value !== '' ? el('offer').valueAsNumber : '',
  });
  if (!valid('offer')) el('balance').textContent = 'Enter a valid total in pounds.';
  else if (remainingPence !== null) {
    const balance =
      remainingPence === 0
        ? 'Exactly on budget.'
        : remainingPence > 0
          ? gbp(remainingPence) + ' left.'
          : gbp(-remainingPence) + ' over budget.';
    el('balance').textContent = gbp(capPence - remainingPence) + ' including extras. ' + balance;
  }
  el('limit').textContent =
    bookingPence < 0
      ? 'Extras alone exceed your budget by ' + gbp(-bookingPence)
      : 'Up to ' +
        gbp(bookingPence) +
        ' for two (' +
        gbp(Math.floor(bookingPence / 2)) +
        ' each' +
        (bookingPence % 2 ? ' rounded down' : '') +
        ')';
}
for (const id of ['budget', 'extras', 'offer']) el(id).oninput = cap;
el('offer').onchange = () => {
  if (el('offer').value && ['budget', 'extras', 'offer'].every(valid))
    window.gtag?.('event', 'quote_checked', { tool: 'homepage' });
};
const slides = [
  ['pordenack-coast', 'Land’s End', 'Cliffs and the sea at Land’s End'],
  ['enys-dodnan-arch', 'Enys Dodnan', 'The arch in the rock at Enys Dodnan'],
  ['longships-lighthouse', 'Longships', 'Longships lighthouse off the granite headland'],
];
let photoIndex = 0;
function photo(delta) {
  photoIndex = (photoIndex + delta + slides.length) % slides.length;
  const [image, title, alt] = slides[photoIndex];
  el('hero').src = '/assets/images/lands-end-' + image + '.webp';
  el('hero').alt = alt;
  el('place').textContent = title + ', Cornwall ↗';
}
el('prev').onclick = () => photo(-1);
el('next').onclick = () => photo(1);
render();
cap();
document
  .querySelectorAll('[data-home-controls],[data-cap-controls],.arrows,.quote,#open-cost')
  .forEach((n) => (n.hidden = false));
