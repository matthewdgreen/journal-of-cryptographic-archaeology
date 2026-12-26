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
