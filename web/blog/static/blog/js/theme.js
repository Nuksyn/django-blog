// Dark and light mode: follows the system until the visitor picks one, then remembers it.
// Motion: the hero drawings loop; "Pause motion" stops them and is remembered too.
// Loaded in <head>, so the saved choices are set before the page is drawn.
const root = document.documentElement;
const saved = localStorage.getItem('theme');
if (saved) root.dataset.theme = saved;
if (localStorage.getItem('motion') === 'off') root.dataset.motion = 'off';

document.addEventListener('DOMContentLoaded', () => {
  const theme = document.querySelector('#theme'), motion = document.querySelector('#motion');
  const mode = () => root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  const showTheme = () => theme.setAttribute('aria-pressed', mode() === 'dark');
  theme.addEventListener('click', () => {
    root.dataset.theme = mode() === 'dark' ? 'light' : 'dark';
    localStorage.setItem('theme', root.dataset.theme);
    showTheme();
  });
  showTheme();

  const showMotion = () => {
    const off = root.dataset.motion === 'off';
    motion.setAttribute('aria-pressed', off);   // pressed = paused; the icon turns into a play triangle
  };
  motion.addEventListener('click', () => {
    if (root.dataset.motion === 'off') delete root.dataset.motion; else root.dataset.motion = 'off';
    localStorage.setItem('motion', root.dataset.motion || 'on');
    showMotion();
  });
  showMotion();
});
