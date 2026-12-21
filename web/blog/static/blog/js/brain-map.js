// Brain map on the tech page: draws the side menu's categories and posts as a moving map.
(() => {
  const svg = document.querySelector('#map'), nodes = [], links = [], byUrl = new Map();
  let ends = 0;
  const make = (tag, parent) => parent.appendChild(document.createElementNS('http://www.w3.org/2000/svg', tag));
  const lineLayer = make('g', svg), nodeLayer = make('g', svg);

  // 1. Read the article tree (_tree.html, hidden on /tech/): each <li> is a dot, each nesting is a line. Same URL twice = same dot.
  function read(li, parent, depth) {
    const link = li.querySelector(':scope > a');
    let n = byUrl.get(link.href);
    if (!n) {
      const post = li.classList.contains('post'), el = make('a', nodeLayer);
      n = { el, r: post ? 7 : [24, 16, 11][Math.min(depth, 2)], near: new Set(), parent, depth, vx: 0, vy: 0 };
      el.setAttribute('href', link.getAttribute('href'));
      el.setAttribute('tabindex', '-1');   // keyboard and screen readers use the list below
      el.setAttribute('class', post ? 'post' : depth ? 'cat' : 'root');
      make('circle', el).setAttribute('r', n.r);
      n.text = make('text', el);
      n.text.textContent = link.textContent;
      n.text.setAttribute('y', n.r + 16);
      byUrl.set(link.href, n);
      nodes.push(n);
      listen(n);
    }
    if (parent) {
      links.push({ a: parent, b: n, el: make('line', lineLayer), signal: make('circle', lineLayer) });
      links.at(-1).signal.setAttribute('r', 2.5);
      parent.near.add(n);
      n.near.add(parent);
    }
    const kids = [...li.querySelectorAll(':scope > ul > li')].map(child => read(child, n, depth + 1));
    // starting direction: each end of a branch gets the next slice of the circle, a parent points between its children
    n.slice ??= kids.length ? kids.reduce((sum, k) => sum + k.slice, 0) / kids.length : ends++;
    return n;
  }

  // 2. Physics: dots push apart, lines pull together, everything drifts to the centre.
  // shortcut: compares every pair and has no zoom, switch to d3-force with zoom past ~60 posts
  let W, H, heat = 0, held = null;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  function tick() {
    const wide = Math.max(1, W / H / 1.15);   // horizontal distances count less, so the map fills a wide hero
    nodes.forEach((a, i) => {
      for (const b of nodes.slice(i + 1)) {
        const dx = (a.x - b.x) / wide || .1, dy = a.y - b.y || .1, d2 = Math.max(dx * dx + dy * dy, 400);
        const push = W / wide * H * .09 * heat / (d2 * Math.sqrt(d2));   // scales with the space available
        let fx = dx * push, fy = dy * push;
        const gap = a.r + b.r + 22 - Math.abs(dy);   // keep labels from covering each other
        if (gap > 0 && Math.abs(dx) * wide < (a.w + b.w) / 2 + 8) fy += Math.sign(dy) * gap * .2;
        a.vx += fx; a.vy += fy; b.vx -= fx; b.vy -= fy;
      }
      a.vx += (W / 2 - a.x) / wide * .012 * heat;
      a.vy += (H / 2 - a.y) * .012 * heat * W / wide / H;
    });
    for (const { a, b } of links) {
      const dx = (b.x - a.x) / wide, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1;
      const pull = (d - a.r * 3 - 40) / d * .12 * heat;
      a.vx += dx * pull; a.vy += dy * pull; b.vx -= dx * pull; b.vy -= dy * pull;
    }
    for (const n of nodes) {
      n.vx *= .6; n.vy *= .6;
      if (n !== held) place(n, n.x + n.vx * wide, n.y + n.vy);
    }
    heat *= .985;
  }
  function place(n, x, y) {
    const side = Math.max(n.w / 2, n.r) + 8;
    n.x = clamp(x, side, W - side);
    n.y = clamp(y, n.r + 8, H - n.r - 26);
  }
  // 3. Motion: grow branch by branch, then float, while signals run along the lines.
  let calm = matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.dataset.motion === 'off', visible = true, running = false;
  let clock = calm ? 9 : 0, last = 0;   // seconds of motion shown so far, 9 = intro already over
  function draw() {
    nodes.forEach((n, i) => {
      const grow = 1 - (1 - clamp((clock - n.depth * .25) / 1.2, 0, 1)) ** 3;   // starts fast, lands softly
      const from = n.parent || { x: W / 2, y: H / 2, gx: W / 2, gy: H / 2 };
      n.gx = from.gx + (n.x - from.x) * grow;   // each dot sprouts from its parent
      n.gy = from.gy + (n.y - from.y) * grow;
      n.sx = n.gx + Math.sin(clock * .7 + i * 2.4) * 5;
      n.sy = n.gy + Math.cos(clock * .9 + i * 1.7) * 5;
      n.el.setAttribute('transform', `translate(${n.sx} ${n.sy})`);
      n.el.style.opacity = grow < 1 ? grow : '';
    });
    links.forEach(({ a, b, el, signal }, i) => {
      el.setAttribute('x1', a.sx); el.setAttribute('y1', a.sy); el.setAttribute('x2', b.sx); el.setAttribute('y2', b.sy);
      const t = (clock * .35 + i * .37) % 1;
      signal.setAttribute('cx', a.sx + (b.sx - a.sx) * t);
      signal.setAttribute('cy', a.sy + (b.sy - a.sy) * t);
    });
  }
  function frame(now) {
    if (!calm) clock += (now - last) / 1000;
    last = now;
    if (heat > .01) tick();
    draw();
    running = visible && (!calm || heat > .01);
    if (running) requestAnimationFrame(frame);
  }
  function wake() {
    if (!running) { running = true; requestAnimationFrame(now => { last = now; frame(now); }); }
  }
  function setCalm(value) {
    calm = value;
    svg.classList.toggle('calm', calm);
    wake();
  }
  // the header's pause button (theme.js) sets data-motion on <html>; follow it
  new MutationObserver(() => setCalm(document.documentElement.dataset.motion === 'off' || matchMedia('(prefers-reduced-motion: reduce)').matches))
    .observe(document.documentElement, { attributeFilter: ['data-motion'] });
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; wake(); }).observe(svg);   // rest when scrolled away
  function layout() {
    W = svg.clientWidth; H = svg.clientHeight;
    for (const n of nodes) {   // no randomness, so the map looks the same on every visit
      const angle = n.slice / ends * 2 * Math.PI, far = n.depth / 7;
      n.w = n.text.getComputedTextLength();
      n.vx = n.vy = 0;
      place(n, W / 2 + Math.cos(angle) * W * far, H / 2 + Math.sin(angle) * H * far);
    }
    heat = 1;
    while (heat > .01) tick();
    draw();
  }
  // 4. Hover lights up the neighbours, drag moves a dot, a plain click follows the link.
  function focus(n) {
    svg.classList.toggle('focus', !!n);
    for (const m of nodes) m.el.classList.toggle('on', !!n && (m === n || n.near.has(m)));
    for (const l of links) for (const el of [l.el, l.signal]) el.classList.toggle('on', !!n && (l.a === n || l.b === n));
  }
  function listen(n) {
    let start = null, moved = false;
    n.el.addEventListener('pointerenter', () => held || focus(n));
    n.el.addEventListener('pointerleave', () => held || focus(null));
    n.el.addEventListener('dragstart', e => e.preventDefault());
    n.el.addEventListener('pointerdown', e => {
      if (e.button) return;
      n.el.setPointerCapture(e.pointerId);
      start = [e.clientX, e.clientY]; moved = false; held = n;
    });
    n.el.addEventListener('pointermove', e => {
      if (held !== n) return;
      if (Math.hypot(e.clientX - start[0], e.clientY - start[1]) > 4) moved = true;
      if (!moved) return;
      const box = svg.getBoundingClientRect();
      place(n, e.clientX - box.left, e.clientY - box.top);
      heat = .4;
      wake();
    });
    n.el.addEventListener('lostpointercapture', () => { held = null; focus(null); });
    n.el.addEventListener('click', e => { if (moved) e.preventDefault(); });
  }

  read(document.querySelector('#tree > li'), null, 0);
  layout();
  setCalm(calm);
  new ResizeObserver(() => { if (svg.clientWidth !== W || svg.clientHeight !== H) { layout(); wake(); } }).observe(svg);
})();
