/* Match character sequences even when a search index treats a clause as one word. */
(() => {
  const input = document.querySelector('pagefind-input');
  const config = document.querySelector('pagefind-config');
  if (!input || !config) return;
  const root = new URL(config.getAttribute('base-url'), location.href);
  const section = document.createElement('section');
  section.className = 'character-matches';
  section.hidden = true;
  section.setAttribute('aria-labelledby', 'character-heading');
  const heading = document.createElement('h2');
  heading.id = 'character-heading';
  heading.textContent = 'Zeichenfolge in Lesetexten';
  const summary = document.createElement('p');
  summary.setAttribute('role', 'status');
  const list = document.createElement('ol');
  const next = document.createElement('button');
  next.type = 'button';
  next.textContent = 'Weitere Treffer';
  section.append(heading, summary, list, next);
  input.after(section);

  let version = 0;
  let cache;
  let timer;
  let matches = [];
  let query = '';
  let shown = 0;
  function more() {
    const end = Math.min(shown + 6, matches.length);
    for (; shown < end; shown++) {
      const [path, title, source, lang] = matches[shown];
      const item = document.createElement('li');
      const link = document.createElement('a');
      link.href = new URL(path, root).href;
      link.textContent = title;
      const excerpt = document.createElement('p');
      excerpt.lang = lang;
      const pos = source.indexOf(query);
      const left = Array.from(source.slice(0, pos));
      const right = Array.from(source.slice(pos + query.length));
      const mark = document.createElement('mark');
      mark.textContent = query;
      excerpt.append((left.length > 12 ? '…' : '') + left.slice(-12).join(''),
        mark, right.slice(0, 20).join('') + (right.length > 20 ? '…' : ''));
      item.append(link, excerpt);
      list.append(item);
    }
    next.hidden = shown === matches.length;
    summary.textContent = shown + ' von ' + matches.length + ' Treffern in den Vorlagen';
  }
  next.addEventListener('click', () => {
    const offset = shown;
    more();
    list.children[offset]?.querySelector('a').focus();
  });
  async function find(value, serial) {
    try {
      cache ??= fetch(new URL('lesetexte.json', root)).then(response => {
        if (!response.ok) throw new Error('Text catalogue unavailable');
        return response.json();
      });
      const entries = await cache;
      if (serial !== version) return;
      query = value;
      matches = entries.filter(row => row[2].includes(query));
      shown = 0;
      section.hidden = false;
      more();
    } catch {
      cache = undefined;
      if (serial !== version) return;
      section.hidden = false;
      next.hidden = true;
      summary.textContent = 'Die Zeichenfolgensuche ist derzeit nicht verfügbar. Verwende die Volltextsuche unten.';
    }
  }
  function update() {
    const value = input.querySelector('input')?.value.normalize('NFKC').trim() || '';
    const serial = ++version;
    clearTimeout(timer);
    section.hidden = true;
    list.replaceChildren();
    if (/[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}]/u.test(value))
      timer = setTimeout(() => find(value, serial), 150);
  }
  input.addEventListener('input', update);
  input.addEventListener('click', () => setTimeout(update, 0));
  customElements.whenDefined('pagefind-input').then(update);
})();
