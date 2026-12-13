import { blankBudget, ukExample, calculateBudget, compareBudgets, money, budgetCsv, spendingLimit } from './budget-model.js';

const escapeHtml = value => String(value ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const editors = [...document.querySelectorAll('[data-budget-editor]')];
const comparison = document.querySelector('[data-comparison]');

// Only send action names. Do not send a traveller's inputs, totals or notes.
function track(action) {
  if (typeof window.gtag === 'function') window.gtag('event', action);
}

const compactMoney = pence => money(pence).replace(/\.00$/, '');

function setupLimit() {
  const panel = document.querySelector('#spending-limit');
  if (!panel) return;
  const result = panel.querySelector('#limit-result');
  const input = id => panel.querySelector('#limit-' + id);
  function refresh() {
    try {
      const quote = input('quote');
      if (quote.validity.badInput) throw new Error('Enter a price or leave the quote blank.');
      const data = spendingLimit({
        people: input('people').value, each: input('each').value,
        extras: input('extras').value, quote: quote.value
      });
      const { bookingPence, remainingPence, capPence, people } = data;
      const room = bookingPence < 0
        ? `Extras alone exceed the budget by ${compactMoney(-bookingPence)}`
        : `Up to ${compactMoney(bookingPence)} for the booking`;
      const total = remainingPence === null
        ? `${compactMoney(capPence)} total budget for ${people} ${people === 1 ? 'traveller' : 'travellers'}.`
        : `${compactMoney(capPence - remainingPence)} with extras. ${remainingPence === 0 ? 'Exactly on budget.' : compactMoney(Math.abs(remainingPence)) + (remainingPence < 0 ? ' over budget.' : ' left.')}`;
      result.innerHTML = `<strong>${room}</strong>${total}`;
    } catch (error) {
      result.textContent = error.message;
    }
  }
  panel.addEventListener('input', refresh);
  panel.addEventListener('change', () => {
    if (!panel.querySelector('input:invalid')) track('budget_limit_checked');
  });
  refresh();
}

function setupWeek() {
  const input = document.querySelector('#uk-nightly');
  if (!input) return;
  const result = document.querySelector('#week-result');
  const apply = document.querySelector('#use-estimate');
  const buttons = [...document.querySelectorAll('[data-party-size]')];
  let solo = false;
  function estimate() {
    const budget = ukExample({ solo });
    budget.costs.accommodation.amount = input.value;
    budget.costs.accommodation.note = 'Room rate from the seven-day estimate';
    return budget;
  }
  function refresh() {
    for (const button of buttons) button.setAttribute('aria-pressed', String((button.dataset.partySize === '1') === solo));
    try {
      const { totalPence, perPersonPence, rows } = calculateBudget(estimate());
      const saving = rows.find(row => row.id === 'accommodation').pence / 2;
      result.innerHTML = `<strong>${compactMoney(perPersonPence)} ${solo ? 'solo' : 'each'}</strong>${solo ? '' : compactMoney(totalPence) + ' for two. '}Sharing saves ${compactMoney(saving)} per person.`;
      apply.disabled = false;
    } catch (error) {
      result.textContent = error.message;
      apply.disabled = true;
    }
  }
  input.addEventListener('input', refresh);
  input.addEventListener('change', () => { if (input.validity.valid) track('budget_estimate_changed'); });
  for (const button of buttons) button.addEventListener('click', () => {
    solo = button.dataset.partySize === '1';
    refresh();
    if (!apply.disabled) track('budget_estimate_changed');
  });
  apply.addEventListener('click', () => {
    loadBudget(editors[0], estimate());
    document.getElementById('adjust').focus();
  });
  refresh();
}

function readBudget(editor) {
  const budget = blankBudget();
  for (const input of editor.querySelectorAll('[data-field]')) budget[input.dataset.field] = input.value.trim();
  budget.ages = budget.ages === '' ? [] : budget.ages.split(',').map(age => age.trim());
  for (const row of editor.querySelectorAll('[data-cost]')) {
    const cost = {};
    for (const input of row.querySelectorAll('[data-cost-field]')) cost[input.dataset.costField] = input.value.trim();
    budget.costs[row.dataset.cost] = cost;
  }
  return budget;
}

function writeBudget(editor, budget) {
  for (const input of editor.querySelectorAll('[data-field]')) {
    const value = budget[input.dataset.field];
    input.value = Array.isArray(value) ? value.join(', ') : value;
  }
  for (const row of editor.querySelectorAll('[data-cost]')) {
    const cost = budget.costs[row.dataset.cost];
    for (const input of row.querySelectorAll('[data-cost-field]')) input.value = cost[input.dataset.costField];
    row.querySelector('[data-cost-field="amount"]').disabled = cost.status !== 'known';
  }
}

function quantity(value, singular, plural = singular + 's') {
  return value + ' ' + (Number(value) === 1 ? singular : plural);
}

function refreshSummary(editor) {
  const field = key => editor.querySelector(`[data-field="${key}"]`).value || '–';
  editor.querySelector('[data-party]').textContent = `${quantity(field('days'), 'day')} · ${quantity(field('nights'), 'night')} · ${quantity(field('adults'), 'adult')}${field('children') === '0' ? '' : ' · ' + quantity(field('children'), 'child', 'children')}`;
  const unknown = editor.querySelectorAll('[data-cost-field="status"] option:checked[value="unknown"]').length;
  editor.querySelector('[data-progress]').textContent = unknown ? `${unknown} still to price` : 'Check all amounts';
}

function invalidate(editor) {
  refreshSummary(editor);
  editor.querySelector('[data-error]').textContent = '';
  editor.querySelector('[data-result]').textContent = 'Inputs changed. Update the budget to see current totals, or export to calculate and save this quote.';
  if (comparison) {
    document.querySelector('[data-comparable]').checked = false;
    comparison.textContent = 'Quotes changed. Compare again when both are ready.';
  }
}

function renderResult(budget, result) {
  const { priced } = result;
  const title = result.complete ? 'Total for your stated scope' : 'Partial total — prices still missing';
  const statusLabel = { unknown: 'Unknown — still to price', included: 'Included in another entered price', excluded: 'Outside scope — price separately' };
  return `<h4>${title}</h4>
<p class="budget-total">${money(result.totalPence)} <span>whole party</span></p>
<p><strong>${money(result.perPersonPence)} equal share per traveller</strong> (${result.people} ${result.people === 1 ? "person" : "people"}). Per-person shares are rounded to the nearest penny and may not sum exactly to the party total.</p>
<p>${escapeHtml(budget.name || 'Untitled quote')} · ${escapeHtml(budget.scope)} · ${quantity(result.days, 'day')} / ${quantity(result.nights, 'paid night')} / ${quantity(result.rooms, 'room')}. ${quantity(result.adults, 'adult')}, ${quantity(result.children, 'child', 'children')}${result.children ? `; ages ${result.ages.join(', ')}` : ''}.</p>
${budget.dates ? `<p>Travel dates: ${escapeHtml(budget.dates)}</p>` : ''}${budget.quoteDate ? `<p>Quote checked: ${escapeHtml(budget.quoteDate)}</p>` : ''}${budget.route ? `<p>Route: ${escapeHtml(budget.route)}</p>` : ''}${budget.terms ? `<p>Terms: ${escapeHtml(budget.terms)}</p>` : ''}
${!priced ? '<p><strong>Choose Priced for at least one item to see a meaningful total.</strong></p>' : ''}
<p>Known subtotal ${money(result.subtotalPence)} + ${result.contingency}% contingency ${money(result.bufferPence)}. ${result.travelMinutes === null ? 'Travel time not entered.' : `Total travel time: ${result.travelMinutes} minutes, shown separately from money.`}</p>
${result.unknown.length ? `<p><strong>Still unknown:</strong> ${result.unknown.join(', ')}. The partial total excludes these missing costs.</p>` : '<p>Every cost category has a status. Check all quotes and exclusions before booking.</p>'}
${result.excluded.length ? `<p><strong>Outside this scope:</strong> ${result.excluded.join(', ')}. Add these separately before assessing the whole holiday cost.</p>` : ''}
<div class="decision-table-wrap" tabindex="0" role="region" aria-label="Budget breakdown; scroll horizontally if needed"><table class="cost-table"><caption>Whole-party cost breakdown in GBP</caption><thead><tr><th scope="col">Category</th><th scope="col">Party cost / status</th><th scope="col">Source or inclusion note</th></tr></thead><tbody>${result.rows.map(row => `<tr><th scope="row">${row.label}</th><td>${row.status === 'known' ? money(row.pence) : statusLabel[row.status]}</td><td>${escapeHtml(row.note)}</td></tr>`).join('')}</tbody></table></div>`;
}

function update(editor) {
  const error = editor.querySelector('[data-error]');
  try {
    const budget = readBudget(editor);
    const result = calculateBudget(budget);
    error.textContent = '';
    editor.querySelector('[data-result]').innerHTML = renderResult(budget, result);
    return { budget, result };
  } catch (failure) {
    error.textContent = failure.message;
    editor.querySelector('[data-result]').textContent = 'No total available until the input above is corrected.';
    error.focus();
    return null;
  }
}

function download(editor) {
  const updated = update(editor);
  if (!updated) return;
  const blob = new Blob([budgetCsv(updated.budget)], { type: 'text/csv;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = 'holiday-budget-quote.csv';
  anchor.click();
  track('budget_csv_export');
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function loadBudget(editor, budget) {
  writeBudget(editor, budget);
  invalidate(editor);
  if (update(editor)) track('budget_calculated');
}

for (const editor of editors) {
  refreshSummary(editor);
  editor.addEventListener('input', () => invalidate(editor));
  editor.addEventListener('change', event => {
    const row = event.target.closest('[data-cost]');
    if (row) row.querySelector('[data-cost-field="amount"]').disabled = row.querySelector('[data-cost-field="status"]').value !== 'known';
    invalidate(editor);
  });
  editor.querySelector('[data-action="calculate"]').addEventListener('click', () => {
    const current = update(editor);
    if (current?.result.priced) track('budget_calculated');
  });
  editor.querySelector('[data-action="uk"]').addEventListener('click', () => loadBudget(editor, ukExample()));
  editor.querySelector('[data-action="solo"]').addEventListener('click', () => loadBudget(editor, ukExample({ solo: true })));
  editor.querySelector('[data-action="copy"]')?.addEventListener('click', () => {
    const source = readBudget(editors[0]);
    for (const key of ['dates', 'route', 'days', 'nights', 'rooms', 'adults', 'children', 'ages', 'scope', 'contingency']) {
      const value = source[key];
      editor.querySelector(`[data-field="${key}"]`).value = Array.isArray(value) ? value.join(', ') : value;
    }
    invalidate(editor);
    editor.querySelector('[data-result]').textContent = 'Trip details copied. Check B’s own terms and costs before comparing.';
    editor.querySelector('[data-trip]').open = true;
  });
  editor.querySelector('[data-action="reset"]').addEventListener('click', () => {
    writeBudget(editor, blankBudget());
    invalidate(editor);
    editor.querySelector('[data-result]').textContent = 'Quote cleared. All costs are unknown until you enter prices or load the illustrative example.';
  });
  editor.querySelector('[data-action="export"]').addEventListener('click', () => download(editor));
  if (editor.dataset.preset === 'uk') update(editor);
}

document.querySelector('[data-compare]')?.addEventListener('click', () => {
  const first = update(editors[0]), second = update(editors[1]);
  if (!first || !second) {
    comparison.textContent = 'Correct the input error in each quote before comparing.';
    return;
  }
  const compared = compareBudgets(first.budget, second.budget, document.querySelector('[data-comparable]').checked);
  if (compared.comparable) track('budget_comparison_complete');
  const timeText = compared.timeDifferenceMinutes === null ? 'Enter total travel time in both quotes to compare journey time.'
    : compared.timeDifferenceMinutes === 0 ? 'The entered travel times are equal.'
      : `Quote ${compared.timeDifferenceMinutes > 0 ? 'A' : 'B'} takes ${Math.abs(compared.timeDifferenceMinutes)} minutes longer in total.`;
  comparison.innerHTML = `<h3>Your comparison</h3><p>Quote A: ${money(compared.a.totalPence)}. Quote B: ${money(compared.b.totalPence)}. These are totals for their stated scopes.</p>
${compared.comparable ? `<p><strong>${compared.differencePence === 0 ? 'The entered totals are equal.' : `Quote ${compared.differencePence > 0 ? 'B' : 'A'} costs ${money(Math.abs(compared.differencePence))} less for the whole party, on the entered figures.`}</strong> Check the quote notes for trade-offs; this is not a live offer or guaranteed saving.</p>` : `<p><strong>Comparison incomplete; no saving calculated.</strong></p><ul>${compared.reasons.map(reason => `<li>${reason}</li>`).join('')}</ul>`}
<p><strong>Travel time:</strong> ${timeText} No monetary value is assigned to time.</p>`;
});
document.querySelector('[data-comparable]')?.addEventListener('change', () => { comparison.textContent = 'Comparison confirmation changed. Compare again to refresh the result.'; });
for (const button of document.querySelectorAll('[data-print]')) button.addEventListener('click', () => {
  for (const editor of editors) if (!update(editor)) return;
  track('budget_print_requested');
  window.print();
});
setupLimit();
setupWeek();
for (const element of document.querySelectorAll('[data-enhanced]')) element.hidden = false;
