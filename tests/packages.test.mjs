import test from 'node:test';
import assert from 'node:assert/strict';
import { packageTotal, comparisonResult } from '../assets/js/packages.js';

test('Only complete, confirmed package totals are compared', () => {
  const a = packageTotal('1800', [
    { label: 'bags', value: '51.20' },
    { label: 'transfer', included: true, value: '90' },
  ]);
  assert.deepEqual(a, { total: 185120, missing: [] });
  const b = packageTotal('1850', [{ label: 'tax', value: '0' }]);
  assert.match(comparisonResult(a, b, false), /Confirm/);
  assert.match(comparisonResult(a, b, true), /Quote B costs £1.20 less for two/);
  assert.match(comparisonResult(a, a, true), /Both quotes total/);
  const partial = packageTotal('1800', [{ label: 'bags', value: '' }]);
  assert.deepEqual(partial.missing, ['bags']);
  assert.match(comparisonResult(b, partial, true), /Complete/);
});

test('A free extra counts as known but a zero or missing package is not an offer', () => {
  for (const amount of ['0', '', '  ', '-3', '4.999', 'Infinity', '1e9', '1,234', '0.00']) {
    const quote = packageTotal(amount, [{ label: 'fees', value: '0' }]);
    assert.equal(quote.total, null);
    assert.match(comparisonResult(quote, quote, true), /Complete/);
  }
  assert.equal(packageTotal('1500.03', [{ label: 'fee', value: '.03' }]).total, 150006);
});
