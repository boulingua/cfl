/* Compare inside the page. No responses leave the device. */
const form = document.querySelector('.selfcheck');
const correct = document.querySelector('details[data-role="key"] .tl');
if (form && correct) {
  const box = form.querySelector('input');
  const message = form.querySelector('output');
  const normal = (s) => s.normalize('NFC').trim().replace(/\s+/g,' ');
  const check = () => {
    const value = normal(box.value);
    const expected = normal(correct.textContent);
    message.textContent = !value ? 'Ergänze zuerst den fehlenden Ausdruck.' :
      value === expected ? 'Richtig. Deine Schreibweise stimmt mit der Vorlage überein.' :
      'Vergleiche noch einmal mit der Vorlage. Achte auch auf Großschreibung und besondere Zeichen.';
  };
  form.querySelector('button').addEventListener('click', check);
  box.addEventListener('input', () => {message.textContent = '';});
  box.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.isComposing) {event.preventDefault(); check();}
  });
  form.classList.add('enabled');
}
