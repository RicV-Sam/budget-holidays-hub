import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync, mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { COST_ITEMS, blankBudget, ukExample, calculateBudget, compareBudgets, budgetCsv, csvCell, spendingLimit, money } from '../assets/js/budget-model.js';

const known = (amount, note = '') => ({ status: 'known', amount, note });
const copy = value => structuredClone(value);

test('fresh LF and CRLF checkouts pass parity while changed worksheet and HTML content fail', () => {
  const temporaryRoot = mkdtempSync(path.join(tmpdir(), 'bhh-budget-lf-'));
  try {
    const files = ['package.json', 'scripts/build-budget-tools.mjs', 'assets/js/budget-model.js',
      'assets/downloads/holiday-budget-worksheet.csv', 'calculator/index.html',
      'planner/index.html', 'visit-uk/uk-trip-cost-7-days/index.html'];
    for (const newline of ['\n', '\r\n']) {
      for (const file of files) {
        const target = path.join(temporaryRoot, file);
        mkdirSync(path.dirname(target), { recursive: true });
        writeFileSync(target, readFileSync(new URL(`../${file}`, import.meta.url), 'utf8').replaceAll('\r\n', '\n').replaceAll('\n', newline));
      }
      execFileSync(process.execPath, ['scripts/build-budget-tools.mjs', '--check'], { cwd: temporaryRoot });
      const worksheet = path.join(temporaryRoot, 'assets/downloads/holiday-budget-worksheet.csv');
      const originalWorksheet = readFileSync(worksheet, 'utf8');
      writeFileSync(worksheet, originalWorksheet.replace('Accommodation', 'Wrong category'));
      assert.throws(() => execFileSync(process.execPath, ['scripts/build-budget-tools.mjs', '--check'],
        { cwd: temporaryRoot, stdio: 'pipe' }), /Command failed/);
      writeFileSync(worksheet, originalWorksheet);
      const calculator = path.join(temporaryRoot, 'calculator/index.html');
      writeFileSync(calculator, readFileSync(calculator, 'utf8').replace('Trip and quote details', 'Wrong generated details'));
      assert.throws(() => execFileSync(process.execPath, ['scripts/build-budget-tools.mjs', '--check'],
        { cwd: temporaryRoot, stdio: 'pipe' }), /Command failed/);
    }
  } finally {
    const resolved = path.resolve(temporaryRoot);
    if (!resolved.startsWith(path.resolve(tmpdir()) + path.sep) || !path.basename(resolved).startsWith('bhh-budget-lf-')) throw new Error('Unexpected test cleanup path');
    rmSync(resolved, { recursive: true, force: true });
  }
});
function completeQuote() {
  const b = ukExample();
  b.dates = '2–8 June 2027';
  b.quoteDate = '17 October 2026';
  b.route = 'London arrival to London departure';
  b.terms = 'One twin room, room only; cancellable; no flights';
  return b;
}

test('UK scope preserves correct sharing, solo and contingency results', () => {
  const shared = calculateBudget(ukExample());
  assert.equal(shared.subtotalPence, 149600);
  assert.equal(shared.perPersonPence, 74800);
  assert.equal(calculateBudget(ukExample({ solo: true })).perPersonPence, 110800);
  const buffered = calculateBudget(ukExample({ contingency: 15 }));
  assert.equal(buffered.perPersonPence, 86020);
  assert.equal(buffered.bufferPence, 22440);
  assert.equal(buffered.totalPence, 172040);
  assert.deepEqual(shared.excluded, ['Flights / main transport', 'Baggage and seats', 'Required extras']);
  assert.equal(shared.rows.find(row => row.id === 'flights').pence, 0);
});

test('room-night and person-day units use distinct values, days and room counts', () => {
  const b = blankBudget();
  Object.assign(b, { days: 8, nights: 7, rooms: 2, adults: 3, children: 1, ages: [9] });
  b.costs.accommodation = known('123.45');
  b.costs.meals = known('17.30');
  b.costs.flights = known('800.01');
  const r = calculateBudget(b);
  assert.equal(r.rows.find(row => row.id === 'accommodation').pence, 172830);
  assert.equal(r.rows.find(row => row.id === 'meals').pence, 55360);
  assert.equal(r.rows.find(row => row.id === 'flights').pence, 80001);
  assert.equal(r.subtotalPence, 308191);
  assert.equal(r.perPersonPence, 77047.75);
});

test('children have no inferred discount, including infants', () => {
  const b = blankBudget();
  Object.assign(b, { days: 3, nights: 2, adults: 1, children: 2, ages: [0, 17] });
  b.costs.meals = known(10);
  b.costs.local = known(4);
  const r = calculateBudget(b);
  assert.equal(r.people, 3);
  assert.equal(r.rows.find(row => row.id === 'meals').pence, 9000);
  assert.equal(r.rows.find(row => row.id === 'local').pence, 3600);
});

test('unknown, true zero, included and excluded remain different states', () => {
  const b = blankBudget();
  b.costs.flights = known(0, 'No flight needed');
  b.costs.baggage = { status: 'included', amount: 999, note: 'Included in the entered rail quote' };
  b.costs.extras = { status: 'excluded', amount: 888, note: 'Insured separately' };
  const r = calculateBudget(b);
  assert.equal(r.subtotalPence, 0);
  assert.equal(r.complete, false);
  assert.ok(r.unknown.includes('Accommodation'));
  assert.ok(!r.unknown.includes('Flights / main transport'));
  assert.ok(!r.unknown.includes('Baggage and seats'));
  assert.deepEqual(r.excluded, ['Required extras']);
  b.costs.baggage.note = '';
  assert.throws(() => calculateBudget(b), /which other entered price includes/);
});

test('a whole-party package is counted once with included hotel, meals and bags', () => {
  const b = blankBudget();
  for (const item of COST_ITEMS) b.costs[item.id] = known(0);
  b.costs.flights = known(1379.50, 'Whole party package: flights, hotel, food and bags');
  for (const id of ['accommodation', 'meals', 'baggage']) b.costs[id] = { status: 'included', amount: 1000, note: 'Included in flights package line' };
  assert.equal(calculateBudget(b).totalPence, 137950);
  b.rooms = 2;
  b.nights = 14;
  assert.equal(calculateBudget(b).totalPence, 137950);
});

test('included lines require an entered covering price, not only inclusion notes', () => {
  const b = blankBudget();
  for (const item of COST_ITEMS) b.costs[item.id] = { status: 'included', amount: '', note: 'Included in package' };
  assert.throws(() => calculateBudget(b), /at least one covering price as Priced/);
  b.costs.flights = known(950, 'Whole party package');
  assert.equal(calculateBudget(b).totalPence, 95000);
  assert.equal(calculateBudget(b).complete, true);
});

test('zero paid nights does not erase daily spend or party transport', () => {
  const b = blankBudget();
  b.days = 1;
  b.nights = 0;
  b.costs.accommodation = known(100);
  b.costs.meals = known(20);
  b.costs.flights = known(70);
  assert.equal(calculateBudget(b).subtotalPence, 11000);
});

test('invalid and missing inputs fail instead of becoming zero or NaN', () => {
  for (const [field, value] of [['days', 0], ['days', ''], ['days', 2.5], ['nights', -1], ['rooms', 0], ['adults', 0], ['children', -1], ['contingency', 101], ['travelMinutes', -1]]) {
    const b = blankBudget(); b[field] = value;
    assert.throws(() => calculateBudget(b), undefined, `${field}=${value}`);
  }
  for (const amount of ['', null, -0.01, Infinity, NaN, '1e6', '0x10', '1.001', 1000001]) {
    const b = blankBudget(); b.costs.meals = known(amount);
    assert.throws(() => calculateBudget(b), undefined, `invalid amount ${amount}`);
  }
  for (const ages of [[], [18], [''], [-1], [1, 2]]) {
    const b = blankBudget(); b.children = 1; b.ages = ages;
    assert.throws(() => calculateBudget(b));
  }
});

test('comparison holds unknown or different scopes and party boundaries', () => {
  const first = completeQuote(), second = completeQuote();
  assert.equal(compareBudgets(first, second, false).comparable, false);
  for (const changed of [
    b => { b.days = 8; }, b => { b.rooms = 2; }, b => { b.adults = 1; }, b => { b.scope = 'Whole holiday'; },
    b => { b.costs.meals.status = 'unknown'; }, b => { b.costs.flights = known(0); },
    b => { b.contingency = 15; }, b => { b.dates = ''; }, b => { b.route = ''; },
    b => { b.dates = 'Another week'; }, b => { b.route = 'Another airport'; }, b => { b.terms = ''; }
  ]) {
    const b = copy(second); changed(b);
    const r = compareBudgets(first, b, true);
    assert.equal(r.comparable, false);
    assert.equal(r.differencePence, null);
    assert.ok(r.reasons.length);
  }
});

test('comparable entered budgets show money difference and time independently', () => {
  const a = completeQuote(), b = completeQuote();
  a.travelMinutes = 140;
  b.travelMinutes = 260;
  b.costs.accommodation.amount = 100;
  const r = compareBudgets(a, b, true);
  assert.equal(r.comparable, true);
  assert.equal(r.differencePence, 12000);
  assert.equal(r.timeDifferenceMinutes, -120);
  b.travelMinutes = '';
  assert.equal(compareBudgets(a, b, true).timeDifferenceMinutes, null);
});

test('CSV handles quotes, newlines, missing prices and formula injection', () => {
  assert.equal(csvCell('a,"b"\nc'), '"a,""b""\nc"');
  for (const text of ['=HYPERLINK("x")', '+cmd', '-cmd', '@SUM(A1)', '  =1+1', '\t=1+1']) assert.ok(csvCell(text).startsWith('"\''));
  const b = blankBudget();
  b.name = '=1+1';
  b.costs.flights = known(0);
  const csv = budgetCsv(b);
  assert.ok(csv.startsWith('\uFEFF'));
  assert.ok(csv.includes('"\'=1+1"'));
  assert.ok(csv.includes('"Accommodation","unknown","GBP per room per paid night","",""'));
  assert.ok(csv.includes('"Flights / main transport","known","GBP for the whole party, return","0","0.00"'));
  assert.ok(csv.includes('"Partial total GBP"'));
});

test('static controls and no-JS examples match the shared module without rewriting files', () => {
  const root = fileURLToPath(new URL('../', import.meta.url));
  execFileSync(process.execPath, ['scripts/build-budget-tools.mjs', '--check'], { cwd: root });
  for (const page of ['calculator', 'planner', 'visit-uk/uk-trip-cost-7-days']) {
    const html = readFileSync(new URL(`../${page}/index.html`, import.meta.url), 'utf8');
    assert.ok(html.includes('src="/assets/js/budget-tools.js"'));
    assert.ok(html.includes(`href="https://budgetholidayshub.com/${page}/"`));
    assert.equal((html.match(/gtag\('config', 'G-VEDYHTE156'\)/g) || []).length, 1);
    assert.ok(!html.includes('20% saving'));
  }
  const html = readFileSync(new URL('../calculator/index.html', import.meta.url), 'utf8');
  for (const value of ['£748.00', '£1,108.00', '£860.20', '£1,720.40']) assert.ok(html.includes(value));
});

test('spending cap reserves party extras once, handles odd pennies and optional quotes', () => {
  assert.deepEqual(spendingLimit({ people: 2, each: 500, extras: 140 }), {
    people: 2, capPence: 100000, bookingPence: 86000, remainingPence: null
  });
  assert.equal(spendingLimit({ people: '3', each: '100.01', extras: '0.02', quote: '300' }).remainingPence, 1);
  assert.equal(spendingLimit({ people: 1, each: 100, extras: 10, quote: 90 }).remainingPence, 0);
  assert.equal(spendingLimit({ people: 1, each: 100, extras: 0, quote: 150 }).remainingPence, -5000);
  assert.equal(spendingLimit({ people: 2, each: 25, extras: 70, quote: 0 }).bookingPence, -2000);
  for (const [field, value] of [['people', 0], ['people', 1.5], ['people', 101], ['each', ''], ['extras', ''], ['quote', -1], ['each', '0.001']]) {
    assert.throws(() => spendingLimit({ people: 2, each: 500, extras: 140, [field]: value }));
  }
});

test('empty budgets cannot tie, but a genuine zero price is valid', () => {
  const a = completeQuote();
  for (const cost of Object.values(a.costs)) cost.status = 'excluded';
  assert.equal(calculateBudget(a).complete, false);
  assert.match(budgetCsv(a), /Partial total GBP/);
  const result = compareBudgets(a, copy(a), true);
  assert.equal(result.comparable, false);
  assert.equal(result.differencePence, null);
  assert.match(result.reasons.join(' '), /at least one priced cost/);
  a.costs.transfers = known(0);
  assert.equal(compareBudgets(a, copy(a), true).differencePence, 0);
});

test('Readers without scripts see the same examples as the homepage controls', () => {
  const page = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
  const value = id => Number(page.match(new RegExp('<input [^>]*id="' + id + '"[^>]+value="([0-9.]+)"'))[1]);
  const visible = id => page.match(new RegExp('id="' + id + '"[^>]*>([^<]+)<'))[1];
  const price = pence => money(pence).replace(/\.00$/, '');
  const room = ukExample();
  assert.equal(value('room'), room.costs.accommodation.amount);
  const result = calculateBudget(room);
  assert.equal(visible('amount'), price(result.perPersonPence));
  assert.equal(visible('total'), price(result.totalPence) + ' for two');
  const limit = spendingLimit({ people: 2, each: value('budget'), extras: value('extras') });
  assert.equal(visible('limit'), 'Up to ' + price(limit.bookingPence) + ' for two (' +
    price(Math.floor(limit.bookingPence / 2)) + ' each)');
});
