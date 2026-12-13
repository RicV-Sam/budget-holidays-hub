// Progressive enhancement. The link always points at the crawlable archive.
const trigger = document.querySelector('.open-finder');
const stop = new Set(['the', 'and', 'or', 'vs', 'a', 'in', 'to', 'for', 'from']);
function words(text) {
  return text
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/['’]/g, '')
    .replace(/[^a-z0-9]+/g, ' ')
    .split(' ')
    .filter((term) => term && !stop.has(term));
}
let books;
const dialog = document.createElement('dialog');
dialog.id = 'guide-finder';
dialog.setAttribute('aria-labelledby', 'finder-heading');
dialog.innerHTML =
  '<div class="find-top"><h2 id="finder-heading">Find a guide</h2><button type="button" class="dismiss" aria-label="Close search">×</button></div>' +
  '<label for="guide-lookup">Destination, route or budget</label><input autofocus type="search" id="guide-lookup" autocomplete="off" placeholder="Try Greece or Turkey">' +
  '<div class="topics"><button>Winter sun</button><button>Under £500</button><button>London</button><button>All-inclusive</button></div>' +
  '<p role="status"></p><div class="hits"></div>';
const field = dialog.querySelector('input');
const hits = dialog.querySelector('.hits');
const status = dialog.querySelector('[role="status"]');

function search() {
  if (!books) return;
  const terms = words(field.value);
  const found = books.filter((guide) => terms.every((t) => guide.keys.includes(t)));
  status.textContent = found.length
    ? found.length + ' guide' + (found.length === 1 ? '' : 's')
    : 'No matches. Try a place name or a topic above.';
  const results = document.createDocumentFragment();
  for (const { path, title } of found) {
    const a = document.createElement('a');
    a.href = path;
    a.textContent = title;
    const topic = document.createElement('small');
    topic.textContent = path.startsWith('/guides/') ? 'Holidays from the UK' : 'Visiting Britain';
    a.append(topic);
    results.append(a);
  }
  hits.replaceChildren(results);
  hits.scrollTop = 0;
}
hits.addEventListener('click', (event) => {
  const link = event.target.closest('a');
  if (link)
    window.gtag?.('event', 'guide_select', {
      guide_id: link.pathname.split('/').filter(Boolean).pop(),
      source_area: 'header',
      result_count: hits.childElementCount,
    });
});
field.addEventListener('input', search);
field.addEventListener('keydown', (event) => {
  if (event.key === 'Escape') {
    event.preventDefault();
    dialog.close();
  }
  if (event.key === 'Enter' && hits.firstChild) {
    event.preventDefault();
    hits.firstChild.click();
  }
});
dialog.querySelector('.dismiss').onclick = () => dialog.close();
dialog.querySelectorAll('.topics button').forEach(
  (button) =>
    (button.onclick = () => {
      field.value = button.textContent;
      search();
    }),
);
dialog.addEventListener('click', (event) => {
  const r = dialog.getBoundingClientRect();
  if (
    event.target === dialog &&
    (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom)
  )
    dialog.close();
});
if (trigger && typeof dialog.showModal === 'function') {
  document.body.append(dialog);
  trigger.setAttribute('aria-haspopup', 'dialog');
  trigger.addEventListener('click', async (event) => {
    if (event.ctrlKey || event.shiftKey || event.metaKey || event.altKey) return;
    event.preventDefault();
    field.value = '';
    dialog.showModal();
    field.focus();
    if (!books) {
      status.textContent = 'Loading guides…';
      try {
        const response = await fetch('/assets/guide-index.json');
        if (!response.ok) throw new Error();
        const data = await response.json();
        books = data.map(([path, title, tags]) => ({
          path,
          title,
          keys: words(path + ' ' + title + ' ' + tags).join(' '),
        }));
      } catch {
        status.textContent = 'Search couldn’t load. Browse the directories instead.';
        hits.innerHTML = '<a href="/visit-uk/">Visit Britain</a><a href="/guides/">Holidays from the UK</a>';
        return;
      }
    }
    search();
  });
}
