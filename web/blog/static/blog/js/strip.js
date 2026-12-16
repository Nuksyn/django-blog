// Home page: scrolls the strip of cards, tilts them and settles on the nearest one.
document.querySelectorAll('.strip').forEach(el => {
  const cards = [...el.querySelectorAll('.card')], o = el.dataset, box = el.closest('.strip-box');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const P = k => still && k !== 'scale' && k !== 'op' ? 0 : +(o[k] || 0);
  const deg = P('deg'), sc = +(o.scale || 1), op = +(o.op || 1), z = P('z'), bl = P('blur'), arc = P('arc'), rz = P('rz');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const max = () => el.scrollWidth - el.clientWidth;
  const pos = c => c.offsetLeft + c.offsetWidth / 2 - el.clientWidth / 2;
  const step = () => cards[1] ? pos(cards[1]) - pos(cards[0]) : 1;
  let target = el.scrollLeft, raf = 0, idle, dir = 1, touching = false, last = el.scrollLeft;
  // No CSS scroll-snap: it fought the eased scrolling below and made phones shake. Snapping is done here instead.

  function paint() {
    const s = el.scrollLeft, st = step();
    cards.forEach(c => {
      const d = clamp((pos(c) - s) / st, -2.5, 2.5), a = Math.min(Math.abs(d), 1.5) / 1.5;
      c.style.transform = `perspective(1100px) translateZ(${-z * Math.abs(d)}px) translateY(${arc * d * d}px) rotateY(${deg * clamp(d, -1.5, 1.5)}deg) rotateZ(${rz * d}deg) scale(${1 - (1 - sc) * a})`;
      c.style.opacity = 1 - (1 - op) * a;
      if (bl) c.style.filter = `blur(${bl * a}px)`;
      c.classList.toggle('on', Math.abs(d) < .5);
    });
    box && box.style.setProperty('--p', max() ? s / max() : 0);
  }
  function loop() {                       // ease the real scroll position towards the target
    const diff = target - el.scrollLeft;
    if (Math.abs(diff) < .5) { el.scrollLeft = target; raf = 0; return; }
    el.scrollLeft += still ? diff : diff * .14;
    raf = requestAnimationFrame(loop);
  }
  const go = t => { target = clamp(t, 0, max()); if (!raf) raf = requestAnimationFrame(loop); };
  function snap(m = 1) {                  // settle on a card in the scroll direction; m = how far back still counts as 'stay'
    const ps = cards.map(pos);
    const t = dir > 0 ? ps.find(p => p >= target - m) ?? ps.at(-1) : [...ps].reverse().find(p => p <= target + m) ?? ps[0];
    go(t);
  }
  el.addEventListener('wheel', e => {
    const d = (Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY) * (e.deltaMode ? 40 : 1);
    if ((d > 0 && target >= max() - 1) || (d < 0 && target <= 1)) return;   // at an end: let the page scroll
    e.preventDefault(); dir = Math.sign(d); go(target + d);
    clearTimeout(idle); idle = setTimeout(() => snap(), 140);
  }, { passive: false });
  el.addEventListener('scroll', () => {
    if (!raf) {                           // finger or momentum is moving it: follow, then settle once it stops
      target = el.scrollLeft; const d = el.scrollLeft - last; if (d) dir = Math.sign(d);
      clearTimeout(idle); if (!touching) idle = setTimeout(() => snap(.15 * step()), 120);
    }
    last = el.scrollLeft; paint();
  }, { passive: true });
  el.addEventListener('touchstart', () => { touching = true; clearTimeout(idle); cancelAnimationFrame(raf); raf = 0; }, { passive: true });
  el.addEventListener('touchend', () => { touching = false; clearTimeout(idle); idle = setTimeout(() => snap(.15 * step()), 120); }, { passive: true });
  el.addEventListener('keydown', e => { const k = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (k) { e.preventDefault(); dir = k; go(target + k * step()); } });
  box && box.querySelectorAll('[data-go]').forEach(b => b.onclick = () => { dir = +b.dataset.go; go(target + dir * step()); });
  addEventListener('resize', paint); paint();
});
