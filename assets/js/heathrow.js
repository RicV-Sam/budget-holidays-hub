for (const picker of document.querySelectorAll('[data-airport-picker]')) {
  const select = picker.querySelector('select');
  const answer = picker.querySelector('#train');
  const guidance = {
    Paddington:
      'Compare the Elizabeth line with Heathrow Express. Both serve Paddington, so check the fare against the time saved.',
    'Leicester Square':
      'Take a look at the Piccadilly line. It goes straight to Leicester Square, avoiding a change at Paddington.',
    'King’s Cross St Pancras':
      'Try a direct Piccadilly line train. Check the correct exit for King’s Cross or St Pancras before the walk to your hotel.',
    Victoria:
      'Allow for a change. Compare the Express to Paddington and the Circle line with a route suggested by TfL.',
  };
  function route() {
    answer.textContent =
      guidance[select.value] ||
      'Check the Elizabeth line first. A direct train to ' + select.value + ' saves a change at Paddington.';
  }
  select.addEventListener('change', () => {
    route();
    window.gtag?.('event', 'airport_route_selected', { airport: 'LHR' });
  });
  route();
  select.hidden = false;
  picker.querySelector('label').hidden = false;
}
