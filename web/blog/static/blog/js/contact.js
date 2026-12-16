// Tux follows the form: typing opens the mailbox, each finished field draws part of the way, three make Tux salute
const form = document.querySelector('#form'), scene = document.querySelector('#scene');
const update = () => {
  const fields = [...form.querySelectorAll('[required]')], done = fields.filter(f => f.validity.valid).length;
  scene.classList.toggle('typing', fields.some(f => f.value));
  scene.classList.toggle('ready', done === 3);
  scene.style.setProperty('--n', done); scene.style.setProperty('--on', done ? 1 : 0);
};
form.oninput = update; update();
