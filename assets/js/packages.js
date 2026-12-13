import { money } from './budget-model.js';

// The offer and extras are already for both adults, including the return leg.
// Keep the total in pennies and never round a missing price down to zero.
function pennies(value) {
  if (typeof value !== 'string' || !/^(?:\d{1,7}(?:\.\d{1,2})?|\.\d{1,2})$/.test(value)) return null;
  return Math.round(Number(value) * 100);
}

export function packageTotal(base, costs) {
  const price = pennies(base);
  if (!price) return { total: null, missing: ['package price'] };
  const missing = [];
  let total = price;
  for (const item of costs) {
    if (item.included) continue;
    const amount = pennies(item.value);
    if (amount === null) missing.push(item.label);
    else total += amount;
  }
  return { total, missing };
}

export function comparisonResult(a, b, matched) {
  if (a.missing.length || b.missing.length) return 'Complete both quotes to see the difference.';
  if (!matched) return 'Confirm the two trips match before comparing them.';
  const difference = a.total - b.total;
  if (!difference)
    return (
      'Both quotes total ' + money(a.total) + ' for two. Compare flight times and the journey to the hotel.'
    );
  return (
    'Quote ' +
    (difference < 0 ? 'A' : 'B') +
    ' costs ' +
    money(Math.abs(difference)) +
    ' less for two, including your extras.'
  );
}

function setup(form) {
  const matched = form.querySelector('#package-matched');
  let counted = false;
  function update() {
    const totals = [...form.querySelectorAll('[data-offer]')].map((offer) => {
      const costs = [...offer.querySelectorAll('[data-extra]')].map((row) => {
        const input = row.querySelector('input[type=number]');
        const included = row.querySelector('input[type=checkbox]').checked;
        input.disabled = included;
        return { included, value: input.value, label: row.dataset.extra };
      });
      const result = packageTotal(offer.querySelector('[data-base]').value, costs);
      const output = offer.querySelector('[data-subtotal]');
      if (result.total === null) output.textContent = 'Enter the price for two.';
      else if (result.missing.length)
        output.textContent =
          money(result.total) + ' so far. Still to price or correct: ' + result.missing.join(', ') + '.';
      else output.textContent = money(result.total) + ' for two, about ' + money(result.total / 2) + ' each.';
      return result;
    });
    form.querySelector('[data-result]').textContent = comparisonResult(...totals, matched.checked);
    if (
      !counted &&
      matched.checked &&
      totals.every((r) => !r.missing.length) &&
      typeof window.gtag === 'function'
    ) {
      window.gtag('event', 'package_comparison_complete');
      counted = true;
    }
  }
  form.addEventListener('input', (event) => {
    if (event.target !== matched) matched.checked = false;
    update();
  });
  form.querySelector('[data-clear]').addEventListener('click', () => {
    form.querySelectorAll('input').forEach((input) => {
      if (input.type === 'checkbox') input.checked = false;
      else input.value = '';
    });
    counted = false;
    update();
    form.querySelector('[data-base]').focus();
  });
  form.hidden = false;
  update();
}
if (typeof document !== 'undefined') document.querySelectorAll('[data-package-tool]').forEach(setup);
