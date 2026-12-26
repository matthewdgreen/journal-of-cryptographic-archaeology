const menu = document.querySelector('.menu');
const nav = document.querySelector('nav');
function toggleMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  nav.classList.toggle('open', open);
}
menu.addEventListener('click', () => toggleMenu(!nav.classList.contains('open')));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    toggleMenu(false);
    menu.focus();
  }
});
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) toggleMenu(false);
});

const plate = document.querySelector('#plate');
if (plate) {
  document.querySelector('.engraving').addEventListener('click', () => plate.showModal());
  plate.addEventListener('click', event => {
    if (event.target === plate) plate.close();
  });
}

const search = document.querySelector('#search');
if (search) {
  const normalize = text => text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
  const years = document.querySelectorAll('.year');
  const entries = Array.from(document.querySelectorAll('.entry'), element => ({
    element, text: normalize(element.innerText)
  }));
  function filterArchive() {
    const words = normalize(search.value.trim()).split(/\s+/);
    let count = 0;
    for (const {element, text} of entries) {
      element.hidden = !words.every(word => text.includes(word));
      if (!element.hidden) count++;
    }
    for (const year of years) year.hidden = !year.querySelector('.entry:not([hidden])');
    document.querySelector('#count').textContent = count
      ? count + (count === 1 ? ' article' : ' articles') : 'No matches';
  }
  document.querySelector('.archive-tools').hidden = false;
  search.addEventListener('input', filterArchive);
  filterArchive();
}
