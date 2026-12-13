import { COST_ITEMS, calculateBudget, ukExample, money, csvCell } from '../assets/js/budget-model.js';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const checkOnly = process.argv.includes('--check');
const esc = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
function input(prefix, name, label, value, options = {}) {
  const { type = 'text', min, max, step, hint = '' } = options;
  return `<div class="budget-field"><label for="${prefix}-${name}">${label}</label><input id="${prefix}-${name}" data-field="${name}" type="${type}" value="${esc(value)}"${min !== undefined ? ` min="${min}"` : ''}${max !== undefined ? ` max="${max}"` : ''}${step ? ` step="${step}"` : ''}${hint ? ` aria-describedby="${prefix}-${name}-hint"` : ''}>${hint ? `<small id="${prefix}-${name}-hint">${hint}</small>` : ''}</div>`;
}
function editor(prefix, heading, preset = 'blank') {
  const b = preset === 'uk' ? ukExample() : { days: 7, nights: 6, rooms: 1, adults: 2, children: 0, scope: 'Whole holiday', costs: {} };
  return `<section class="budget-editor" data-budget-editor data-preset="${preset}">
<h3>${heading}</h3>
<div class="budget-fields">
<div class="budget-actions budget-presets" data-enhanced hidden>
${prefix === 'quote-b' ? '<button type="button" data-action="copy">Copy trip details from A</button>' : ''}
<button type="button" data-action="uk">UK example for two</button>
<button type="button" data-action="solo">UK solo example</button>
</div>
<p class="budget-instructions">${prefix === 'quote-b' ? 'Copy the dates, route, party, rooms, scope and contingency, then enter B’s own prices and terms. ' : ''}Loading an example replaces this quote. Save your figures as a CSV first if you need them.</p>
<details class="budget-panel" data-trip>
<summary>Trip and quote details <span data-party></span></summary>
<p>Use GBP. Daily rates apply to every traveller, including children. Check whole-party quotes again after changing the dates or party size. These amounts stay as you entered them.</p>
<div class="budget-grid">
${input(prefix, 'name', 'Quote / trip name', b.name ?? '')}
${input(prefix, 'dates', 'Travel dates', '', { hint: 'Try 2–8 June 2027. Use identical dates in both quotes.' })}
${input(prefix, 'quoteDate', 'Quote checked date', '', { hint: 'When did you see this price?' })}
${input(prefix, 'route', 'Route and departure airport / station', '')}
<div class="budget-field"><label for="${prefix}-scope">Budget scope</label><select id="${prefix}-scope" data-field="scope"><option${b.scope === 'Whole holiday' ? ' selected' : ''}>Whole holiday</option><option${b.scope === 'UK ground budget' ? ' selected' : ''}>UK ground budget</option></select></div>
${input(prefix, 'days', 'Trip days', b.days, { type: 'number', min: 1, max: 365, step: 1 })}
${input(prefix, 'nights', 'Paid nights', b.nights, { type: 'number', min: 0, max: 365, step: 1 })}
${input(prefix, 'rooms', 'Rooms per night', b.rooms, { type: 'number', min: 1, max: 100, step: 1 })}
${input(prefix, 'adults', 'Adults (18+)', b.adults, { type: 'number', min: 1, max: 100, step: 1 })}
${input(prefix, 'children', 'Children (0–17)', b.children, { type: 'number', min: 0, max: 99, step: 1 })}
${input(prefix, 'ages', 'Child ages at travel, separated by commas', '', { hint: 'One age per child, e.g. 4, 10. Check each fare yourself.' })}
${input(prefix, 'travelMinutes', 'Total travel time, minutes (optional)', '', { type: 'number', min: 0, max: 100000, step: 1, hint: 'Include both directions and transfers. Time is shown separately from money.' })}
${input(prefix, 'contingency', 'Optional contingency (%)', 0, { type: 'number', min: 0, max: 100, step: '0.01', hint: 'Applied once to the known subtotal only.' })}
</div>
${input(prefix, 'terms', 'Room type, board, baggage and cancellation terms', '', { hint: 'Record what is included, room occupancy, arrival times and any non-refundable restrictions.' })}
</details>
<details class="budget-panel" data-prices>
<summary>Enter costs <span data-progress></span></summary>
<p>Choose <strong>Priced</strong> to enter a cost, including a real £0. Keep missing prices <strong>Unknown</strong>. <strong>Outside scope</strong> leaves an item out of the total.</p>
<details class="budget-help"><summary>Package holidays and split stays</summary>
<p>For a package, enter the total for everyone under Flights / main transport. Set any costs it covers to <strong>Included elsewhere</strong> and name the package in each note. For multiple hotels, divide the room bill by the total room nights and record the split below.</p></details>
<div class="budget-costs">${COST_ITEMS.map(item => {
  const cost = b.costs[item.id] ?? { status: 'unknown', amount: '', note: '' };
  return `<div class="budget-cost" data-cost="${item.id}"><h4>${item.label}</h4><p class="budget-unit">${item.unit}</p><div class="budget-cost-controls"><div class="budget-field"><label for="${prefix}-${item.id}-status"><span class="budget-sr">${item.label} </span>Status</label><select id="${prefix}-${item.id}-status" data-cost-field="status"><option value="unknown"${cost.status === 'unknown' ? ' selected' : ''}>Unknown</option><option value="known"${cost.status === 'known' ? ' selected' : ''}>Priced</option><option value="included">Included elsewhere</option><option value="excluded"${cost.status === 'excluded' ? ' selected' : ''}>Outside scope</option></select></div><div class="budget-field"><label for="${prefix}-${item.id}-amount"><span class="budget-sr">${item.label} </span>Amount (£)</label><input id="${prefix}-${item.id}-amount" data-cost-field="amount" inputmode="decimal" type="number" min="0" max="1000000" step="0.01" value="${cost.amount}"${cost.status !== 'known' ? ' disabled' : ''}></div><div class="budget-field budget-note"><label for="${prefix}-${item.id}-note"><span class="budget-sr">${item.label} </span>Source or inclusion note</label><input id="${prefix}-${item.id}-note" data-cost-field="note" type="text" value="${esc(cost.note)}"></div></div></div>`;
}).join('\n')}</div></details>
</div>
<div class="budget-actions" data-enhanced hidden><button type="button" data-action="calculate" class="budget-primary">Update budget</button><button type="button" data-action="export">Save CSV</button><button type="button" data-action="reset">Clear quote</button></div>
<p class="budget-error" role="alert" tabindex="-1" data-error></p>
<div data-result class="budget-result" aria-live="polite" aria-atomic="true"><p>Open the sections above to enter details and costs. Choose Update budget to see the breakdown.</p></div>
</section>`;
}
function example() {
  const sharing = calculateBudget(ukExample());
  const solo = calculateBudget(ukExample({ solo: true }));
  const buffered = calculateBudget(ukExample({ contingency: 15 }));
  return `<section id="worked-example" class="budget-static-example"><h2>A seven-day UK ground-budget example</h2><p>These are illustrative planning assumptions, not market averages or live offers: seven days, six paid nights, two adults sharing one £120 room per night. International flights, baggage, entry permission, insurance and other required extras are outside this example.</p>
<div class="decision-table-wrap" tabindex="0" role="region" aria-label="UK budget example; scroll horizontally if needed"><table class="cost-table"><caption>GBP allowances for two adults sharing; replace with your own quotes</caption><thead><tr><th scope="col">Cost</th><th scope="col">Input and unit</th><th scope="col">Whole party</th><th scope="col">Equal share per adult</th></tr></thead><tbody>${sharing.rows.filter(row => row.status === 'known').map(row => `<tr><th scope="row">${row.label}</th><td>${money(Math.round(Number(row.amount) * 100))} · ${row.unit.replace('GBP ', '')}</td><td>${money(row.pence)}</td><td>${money(row.pence / sharing.people)}</td></tr>`).join('')}<tr><th scope="row">Base total</th><td>Before contingency</td><td>${money(sharing.totalPence)}</td><td>${money(sharing.perPersonPence)}</td></tr></tbody></table></div>
<p>Sharing adult: <strong>${money(sharing.perPersonPence)}</strong>. Solo traveller paying for the same room: <strong>${money(solo.perPersonPence)}</strong>. Adding 15% contingency to the sharing example gives <strong>${money(buffered.perPersonPence)} each</strong>, or <strong>${money(buffered.totalPence)} for two</strong>. This buffer is a planning choice, not a guaranteed price. The equal share is an arithmetic split of the party total, not an adult or child fare.</p></section>`;
}
function worksheet() {
  return `<section id="worksheet" class="budget-worksheet"><h2>Printable holiday cost worksheet</h2><p><a href="/assets/downloads/holiday-budget-worksheet.csv" download>Download the blank worksheet (CSV)</a>, or print this page from your browser. With JavaScript, you can also export each completed quote above. No sign-up is needed.</p><p class="worksheet-lines">Dates: ____________________ &nbsp; Days: ____ Nights: ____ Rooms: ____<br>Adults: ____ Children and ages: ____________________<br>Route / airports: ____________________ &nbsp; Quote checked: ____________________<br>Room, board, baggage and cancellation terms: ____________________</p><div class="decision-table-wrap" tabindex="0" role="region" aria-label="Blank worksheet; scroll horizontally if needed"><table class="cost-table"><caption>Record status, quote source and what each price includes</caption><thead><tr><th scope="col">Cost and unit</th><th scope="col">Priced / unknown / included / excluded</th><th scope="col">Entered GBP</th><th scope="col">Party GBP / source note</th></tr></thead><tbody>${COST_ITEMS.map(item => `<tr><th scope="row">${item.label}<br><small>${item.unit}</small></th><td>________________</td><td>________</td><td>________________</td></tr>`).join('')}<tr><th scope="row">Known subtotal</th><td colspan="3">________________</td></tr><tr><th scope="row">Optional contingency</th><td>____ % of known subtotal</td><td colspan="2">________________</td></tr><tr><th scope="row">Party total / equal share</th><td colspan="3">________________ / ________________</td></tr></tbody></table></div><p>Keep unknown items on your checklist; do not enter zero to make a total look complete. Add visa/ETA, insurance, taxes, card fees, mobile data, departure-airport travel and any mandatory resort fees under Required extras as appropriate. If priced elsewhere, mark the corresponding line Included elsewhere to avoid counting it twice.</p></section>`;
}
async function replace(relative, marker, html) {
  const target = path.join(root, relative);
  const source = (await readFile(target, 'utf8')).replaceAll('\r\n', '\n');
  const expression = new RegExp(`<!-- ${marker}:start -->[\\s\\S]*?<!-- ${marker}:end -->`);
  if (!expression.test(source)) throw new Error(`Missing ${marker} markers in ${relative}`);
  const generated = source.replace(expression, `<!-- ${marker}:start -->\n${html}\n<!-- ${marker}:end -->`);
  if (checkOnly) {
    if (generated !== source) throw new Error(`Stale ${marker} in ${relative}; run node scripts/build-budget-tools.mjs`);
  } else if (generated !== source) await writeFile(target, generated);
}
await replace('calculator/index.html', 'budget-tool', editor('calc', 'Your holiday budget'));
await replace('calculator/index.html', 'budget-example', example());
await replace('calculator/index.html', 'budget-worksheet', worksheet());
await replace('planner/index.html', 'budget-comparison', `${editor('quote-a', 'Quote A')}${editor('quote-b', 'Quote B')}<div class="budget-compare-actions" data-enhanced hidden><p><label class="budget-checkbox"><input type="checkbox" data-comparable> I’ve matched the dates, travellers, route, room, meals, bags, transfers and cancellation terms.</label></p><button type="button" class="budget-primary" data-compare>Compare the two quotes</button><div data-comparison aria-live="polite" aria-atomic="true" tabindex="-1"></div></div>`);
await replace('planner/index.html', 'budget-worksheet', worksheet());
await replace('visit-uk/uk-trip-cost-7-days/index.html', 'budget-tool', `${editor('uk', 'Your detailed UK budget', 'uk')}`);
await replace('visit-uk/uk-trip-cost-7-days/index.html', 'budget-example', example());
if (!checkOnly) await mkdir(path.join(root, 'assets/downloads'), { recursive: true });
const blankRows = [['Holiday budget worksheet (GBP)'], ['Dates', ''], ['Quote checked date', ''], ['Days', ''], ['Paid nights', ''], ['Rooms', ''], ['Adults', ''], ['Children and ages', ''], ['Route / airport', ''], ['Room / board / baggage / cancellation terms', ''], ['Category', 'Unit', 'Status: priced / unknown / included / excluded', 'Entered GBP', 'Whole-party GBP', 'Source / inclusion note'], ...COST_ITEMS.map(item => [item.label, item.unit, 'unknown', '', '', '']), ['Known subtotal GBP', ''], ['Optional contingency %', ''], ['Contingency GBP', ''], ['Party total GBP', ''], ['Equal share per traveller GBP', ''], ['Unknown items still to price', ''], ['Items outside scope', ''], ['Travel time total minutes (both directions)', ''], ['Formula', 'Accommodation × rooms × nights; meals and local transport × all travellers × days; other lines are whole-party totals. Add contingency once to known subtotal. No automatic child discounts.']];
const csv = '\uFEFF' + blankRows.map(row => row.map(csvCell).join(',')).join('\r\n');
const csvPath = path.join(root, 'assets/downloads/holiday-budget-worksheet.csv');
if (checkOnly) {
  // Git may check text out as LF on Linux or CRLF on Windows. Compare the
  // worksheet content without treating that transport difference as stale data.
  if ((await readFile(csvPath, 'utf8')).replaceAll('\r\n', '\n') !== csv.replaceAll('\r\n', '\n')) throw new Error('Stale blank worksheet; run node scripts/build-budget-tools.mjs');
} else {
  const existing = await readFile(csvPath, 'utf8').catch(error => {
    if (error.code !== 'ENOENT') throw error;
    return '';
  });
  if (existing.replaceAll('\r\n', '\n') !== csv.replaceAll('\r\n', '\n')) await writeFile(csvPath, csv);
}
console.log(checkOnly ? 'Static budget controls, UK examples and blank CSV match the shared model.' : 'Generated static budget controls, UK examples and blank CSV worksheet.');
