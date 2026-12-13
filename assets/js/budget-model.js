export const COST_ITEMS = [
  { id: 'accommodation', label: 'Accommodation', unit: 'GBP per room per paid night', basis: 'room-night' },
  { id: 'flights', label: 'Flights / main transport', unit: 'GBP for the whole party, return', basis: 'party' },
  { id: 'baggage', label: 'Baggage and seats', unit: 'GBP for the whole party, return', basis: 'party' },
  { id: 'transfers', label: 'Airport / arrival transfers', unit: 'GBP for the whole party, both directions', basis: 'party' },
  { id: 'local', label: 'Local transport', unit: 'GBP per person per trip day', basis: 'person-day' },
  { id: 'intercity', label: 'Intercity transport', unit: 'GBP for the whole party, all journeys', basis: 'party' },
  { id: 'meals', label: 'Meals and drinks', unit: 'GBP per person per trip day', basis: 'person-day' },
  { id: 'activities', label: 'Activities and tickets', unit: 'GBP for the whole party, entire trip', basis: 'party' },
  { id: 'extras', label: 'Required extras', unit: 'GBP for the whole party, entire trip', basis: 'party' }
];
export const STATUSES = ['known', 'unknown', 'included', 'excluded'];
export const money = pence => new Intl.NumberFormat('en-GB', { style: 'currency', currency: 'GBP' }).format(pence / 100);
const clone = value => JSON.parse(JSON.stringify(value));
export function blankBudget() {
  return { days: 7, nights: 6, rooms: 1, adults: 2, children: 0, ages: [], contingency: 0,
    scope: 'Whole holiday', name: '', dates: '', quoteDate: '', route: '', terms: '', travelMinutes: '',
    costs: Object.fromEntries(COST_ITEMS.map(item => [item.id, { status: 'unknown', amount: '', note: '' }])) };
}
export function ukExample({ solo = false, contingency = 0 } = {}) {
  const budget = blankBudget();
  budget.adults = solo ? 1 : 2;
  budget.scope = 'UK ground budget';
  budget.name = 'Illustrative seven-day UK ground budget';
  budget.contingency = contingency;
  const values = { accommodation: 120, local: 9, meals: 25, transfers: 30 * budget.adults, intercity: 60 * budget.adults, activities: 60 * budget.adults };
  for (const [id, amount] of Object.entries(values)) budget.costs[id] = { status: 'known', amount, note: 'Planning assumption; replace with your quote' };
  for (const id of ['flights', 'baggage', 'extras']) budget.costs[id] = { status: 'excluded', amount: '', note: 'Outside this ground-budget example; price separately' };
  return clone(budget);
}
function numeric(value, label, { integer = false, min = 0, max = 1000000 } = {}) {
  if (value === '' || value === null || value === undefined || typeof value === 'boolean' || !/^\d+(?:\.\d+)?$/.test(String(value))) throw new Error(`${label}: enter a number of ${min} or more.`);
  const number = Number(value);
  if (!Number.isFinite(number) || number < min || number > max || (integer && !Number.isInteger(number))) throw new Error(`${label}: enter ${integer ? 'a whole number' : 'a number'} between ${min} and ${max}.`);
  return number;
}
function poundsToPence(value, label) {
  const amount = numeric(value, label);
  const pence = Math.round(amount * 100);
  if (Math.abs(amount * 100 - pence) > 0.000001) throw new Error(`${label}: use at most two decimal places.`);
  return pence;
}

// Extras and quote cover the whole party. A blank quote means no offer to check yet.
export function spendingLimit({ people, each, extras, quote = '' }) {
  const count = numeric(people, 'Travellers', { integer: true, min: 1, max: 100 });
  const capPence = poundsToPence(each, 'Budget per person') * count;
  const bookingPence = capPence - poundsToPence(extras, 'Extras for everyone');
  const remainingPence = quote === '' ? null : bookingPence - poundsToPence(quote, 'Package quote');
  return { people: count, capPence, bookingPence, remainingPence };
}

export function calculateBudget(budget) {
  const days = numeric(budget.days, 'Trip days', { integer: true, min: 1, max: 365 });
  const nights = numeric(budget.nights, 'Paid nights', { integer: true, max: 365 });
  const rooms = numeric(budget.rooms, 'Rooms', { integer: true, min: 1, max: 100 });
  const adults = numeric(budget.adults, 'Adults', { integer: true, min: 1, max: 100 });
  const children = numeric(budget.children, 'Children', { integer: true, max: 99 });
  if (adults + children > 100) throw new Error('Party: use 100 travellers or fewer.');
  const ages = budget.ages ?? [];
  if (!Array.isArray(ages) || ages.length !== children) throw new Error('Child ages: enter one age for each child.');
  ages.forEach(age => numeric(age, 'Child age', { integer: true, max: 17 }));
  const contingency = numeric(budget.contingency, 'Contingency percentage', { max: 100 });
  const travelMinutes = budget.travelMinutes === '' || budget.travelMinutes === undefined ? null : numeric(budget.travelMinutes, 'Travel time in minutes', { integer: true, max: 100000 });
  const people = adults + children;
  const unknown = [], excluded = [];
  const rows = COST_ITEMS.map(item => {
    const cost = budget.costs?.[item.id];
    if (!cost || !STATUSES.includes(cost.status)) throw new Error(`${item.label}: choose a cost status.`);
    let pence = 0;
    if (cost.status === 'known') {
      const factor = item.basis === 'room-night' ? rooms * nights : item.basis === 'person-day' ? people * days : 1;
      pence = poundsToPence(cost.amount, item.label) * factor;
    }
    if (cost.status === 'included' && !String(cost.note ?? '').trim()) throw new Error(`${item.label}: say which other entered price includes this cost.`);
    if (cost.status === 'unknown') unknown.push(item.label);
    if (cost.status === 'excluded') excluded.push(item.label);
    return { ...item, status: cost.status, amount: cost.amount, note: String(cost.note ?? ''), pence };
  });
  const priced = rows.some(row => row.status === 'known');
  if (rows.some(row => row.status === 'included') && !priced) throw new Error('Included costs: enter at least one covering price as Priced before relying on a total.');
  const subtotalPence = rows.reduce((total, row) => total + row.pence, 0);
  const bufferPence = Math.round(subtotalPence * contingency / 100);
  const totalPence = subtotalPence + bufferPence;
  return { days, nights, rooms, adults, children, ages: ages.map(Number), people, contingency, travelMinutes,
    rows, subtotalPence, bufferPence, totalPence, perPersonPence: totalPence / people,
    unknown, excluded, priced, complete: priced && unknown.length === 0 };
}
export function compareBudgets(first, second, confirmed = false) {
  const a = calculateBudget(first), b = calculateBudget(second);
  const reasons = [];
  if (!confirmed) reasons.push('Confirm matching dates, route, room/board, baggage, transfers and cancellation terms.');
  const sameRecord = key => String(first[key] ?? '').trim().toLowerCase() === String(second[key] ?? '').trim().toLowerCase();
  if (!String(first.dates ?? '').trim() || !String(second.dates ?? '').trim() || !sameRecord('dates')) reasons.push('Record the same travel dates in both quotes, using the same wording.');
  if (!String(first.route ?? '').trim() || !String(second.route ?? '').trim() || !sameRecord('route')) reasons.push('Record the same route and departure airport / station in both quotes.');
  if (!String(first.terms ?? '').trim() || !String(second.terms ?? '').trim()) reasons.push('Record room, board, baggage and cancellation terms in both quotes.');
  if (['days', 'nights', 'rooms', 'adults', 'children'].some(key => a[key] !== b[key]) || a.ages.join(',') !== b.ages.join(',')) reasons.push('Use the same trip length, room count, party and traveller ages for both quotes.');
  if (first.scope !== second.scope) reasons.push('Use the same budget scope for both quotes.');
  if (!a.priced || !b.priced) reasons.push('Enter at least one priced cost in each quote.');
  if (a.unknown.length || b.unknown.length) reasons.push('Price every unknown item before comparing complete totals.');
  if (a.rows.some((row, index) => (row.status === 'excluded') !== (b.rows[index].status === 'excluded'))) reasons.push('Both quotes must cover the same cost categories.');
  if (a.contingency !== b.contingency) reasons.push('Use the same contingency percentage for both quotes.');
  return { a, b, reasons, comparable: reasons.length === 0, differencePence: reasons.length ? null : a.totalPence - b.totalPence,
    timeDifferenceMinutes: a.travelMinutes === null || b.travelMinutes === null ? null : a.travelMinutes - b.travelMinutes };
}
// Spreadsheet text must not be interpreted as a formula when a worksheet is opened.
export function csvCell(value) {
  let text = String(value ?? '');
  if (/^[\s]*[=+\-@]/.test(text)) text = `'${text}`;
  return `"${text.replaceAll('"', '""')}"`;
}
export function budgetCsv(budget) {
  const result = calculateBudget(budget);
  const rows = [ ['Holiday budget worksheet', 'GBP'], ['Quote name', budget.name], ['Travel dates', budget.dates], ['Quote checked date', budget.quoteDate], ['Route / airport', budget.route], ['Scope', budget.scope], ['Room / board / baggage / cancellation terms', budget.terms],
    ['Days', result.days], ['Paid nights', result.nights], ['Rooms', result.rooms], ['Adults', result.adults], ['Children', result.children], ['Child ages', result.ages.join(', ')], ['Travel time, total minutes', result.travelMinutes ?? 'Unknown'],
    ['Category', 'Status', 'Unit', 'Entered GBP', 'Whole-party GBP', 'Notes'],
    ...result.rows.map(row => [row.label, row.status, row.unit, row.status === 'known' ? row.amount : '', row.status === 'known' ? (row.pence / 100).toFixed(2) : '', row.note]),
    ['Known subtotal GBP', (result.subtotalPence / 100).toFixed(2)], ['Contingency percent', result.contingency], ['Contingency GBP', (result.bufferPence / 100).toFixed(2)],
    [result.complete ? 'Total for stated scope GBP' : 'Partial total GBP', (result.totalPence / 100).toFixed(2)], ['Equal share per person GBP (rounded)', (result.perPersonPence / 100).toFixed(2)],
    ['Still unknown', result.unknown.join('; ') || 'None'], ['Outside scope; price separately', result.excluded.join('; ') || 'None'], ['No automatic child discounts', 'All per-person daily rates apply equally to adults and children. Enter actual party ticket quotes in party-total lines.'] ];
  return '\uFEFF' + rows.map(row => row.map(csvCell).join(',')).join('\r\n');
}
