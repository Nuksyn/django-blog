// Tux follows the form: typing opens the mailbox, each finished field draws part of the way, three make Tux salute
const form = document.querySelector('#form'), scene = document.querySelector('#scene');
const update = () => {
  const fields = [...form.querySelectorAll('[required]')], done = fields.filter(f => f.validity.valid).length;
  scene.classList.toggle('typing', fields.some(f => f.value));
  scene.classList.toggle('ready', done === 3);
  scene.style.setProperty('--n', done); scene.style.setProperty('--on', done ? 1 : 0);
};
form.oninput = update; update();

// Sending: one click only, and say what is happening. Back from the thank you page re-enables it.
const send = form.querySelector('.send'), label = send.textContent;
form.addEventListener('submit', () => { send.disabled = true; send.textContent = 'Tux is on his way…'; });
addEventListener('pageshow', () => { send.disabled = false; send.textContent = label; });

// The message limit (5000, as in forms.py) shows once it gets close
const message = form.querySelector('textarea'), left = document.createElement('p');
left.className = 'left muted'; left.setAttribute('aria-live', 'polite');
message.after(left);
const count = () => { const n = message.maxLength - message.value.length; left.textContent = n <= 500 ? `${n} characters left` : ''; };
message.addEventListener('input', count); count();

// After the server sends the form back with errors, start at the first field that needs fixing
form.querySelector('[aria-invalid="true"]')?.focus();
