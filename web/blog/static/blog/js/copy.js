// Posts: a "Copy" button on every code block, so commands can be pasted without selecting by hand.
document.querySelectorAll('.article pre').forEach(pre => {
  const button = document.createElement('button');
  button.type = 'button'; button.className = 'copy'; button.textContent = 'Copy';
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText((pre.querySelector('code') || pre).innerText);
      button.textContent = 'Copied';
    } catch {
      button.textContent = 'Press Ctrl+C';   // clipboard needs HTTPS or localhost
      getSelection().selectAllChildren(pre.querySelector('code') || pre);
    }
    setTimeout(() => { button.textContent = 'Copy'; }, 1600);
  });
  pre.append(button);
});
