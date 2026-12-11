const menuButton = document.querySelector('.menu-toggle');
menuButton?.addEventListener('click', () => {
  const expanded = menuButton.getAttribute('aria-expanded') === 'true';
  menuButton.setAttribute('aria-expanded', String(!expanded));
  document.querySelector('#nav-links').classList.toggle('is-open', !expanded);
});
document.querySelector('[data-card-search]')?.addEventListener('input', (event) => {
  const query = event.target.value.trim().toLocaleLowerCase();
  const cards = [...document.querySelectorAll('[data-title]')];
  cards.forEach(card => {
    card.hidden = !card.dataset.title.includes(query);
  });
  document.querySelector('[data-no-results]').hidden =
    cards.some(card => !card.hidden) || !cards.length;
});
document.querySelectorAll('.rating-picker input').forEach(input => {
  const update = () => {
    const selected = document.querySelector('.rating-picker input:checked');
    document.querySelectorAll('.rating-choice').forEach(label => {
      label.classList.toggle(
        'filled',
        selected && Number(label.querySelector('input').value) <= Number(selected.value)
      );
    });

    if (selected) {
      document.querySelector('[data-rating-output]').textContent =
        `Your rating: ${selected.value} / 10`;
    }
  };
  input.addEventListener('change', update);
  update();
});
document.querySelectorAll('img').forEach(img => {
  img.addEventListener('error', () => {
    const placeholder = document.createElement('div');
    placeholder.className = 'poster-placeholder';
    placeholder.textContent = img.alt.replace(/ poster$/, '');
    img.replaceWith(placeholder);
  });
});
