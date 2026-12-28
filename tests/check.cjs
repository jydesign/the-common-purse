// Opens the page in a real browser, uses every lens at desktop and phone size, and looks for anything broken.
// Run from this folder: npm install, npx playwright install chromium, npm test
// CHROMIUM=/path/to/chrome uses a browser you already have. SHOTS=folder also saves pictures to look at.
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..'), D3 = path.join(__dirname, 'node_modules/d3/dist/d3.min.js');
const TYPES = {'.html': 'text/html', '.json': 'application/json', '.svg': 'image/svg+xml'};
const server = http.createServer((q, r) => {
  const f = q.url.split(/[?#]/)[0], file = {'/': 'index.html', '/budget.json': 'budget.json'}[f];
  if (!file) { r.statusCode = 404; return r.end(); }
  r.setHeader('content-type', TYPES[path.extname(file)]); r.end(fs.readFileSync(path.join(ROOT, file)));
});
let failed = 0, passed = 0;
const check = (ok, what, more = '') => { ok ? passed++ : (failed++, console.log('FAIL', what, more)); };

// every address the page answers to, and the lens it should open
const VIEWS = {spending: 'Spending', 'yearly-vote': 'Yearly vote', 'defense-and-the-rest': 'Yearly vote', 'tax-breaks': 'Spending',
  'tax-breaks-homes': 'Spending', defense: 'Spending', 'money-in': 'Source', borrowing: 'Source', 'who-pays': 'People', wealth: 'Wealth',
  'wealth-by-race': 'Wealth', 'what-counts': 'Definition', massachusetts: 'States', 'texas-and-ohio': 'States', 'north-dakota-alone': 'States',
  'whole-purse': 'Whole', 'whole-purse-by-topic': 'Whole'};
const TILES = ['whole-purse', 'massachusetts', 'spending', 'yearly-vote', 'tax-breaks', 'money-in', 'who-pays', 'wealth', 'what-counts'];

(async () => {
  await new Promise(r => server.listen(0, r));
  const base = `http://localhost:${server.address().port}/`;
  const browser = await chromium.launch(process.env.CHROMIUM ? {executablePath: process.env.CHROMIUM} : {});

  async function open(size, hash = '') {
    const p = await browser.newPage({viewport: {width: size[0], height: size[1]}, reducedMotion: 'reduce'});
    p.setDefaultTimeout(5000);
    p.on('pageerror', e => check(false, 'script error', `${size[0]} #${hash} ${e.message}`));
    await p.route('**/d3.min.js', r => r.fulfill({path: D3, contentType: 'text/javascript'}));
    await p.route('**/fonts.g*/**', r => r.abort());  // the layout must hold with the fallback font too
    await go(p, hash);
    return p;
  }
  async function go(p, hash) {
    await p.goto('about:blank'); await p.goto(base + (hash ? '#' + hash : ''));
    await p.waitForFunction(() => !/^Loading/.test(document.getElementById('side').textContent)); await p.waitForTimeout(150);
  }
  // what the visitor sees now, and whether any of it is broken
  const state = p => p.evaluate(() => {
    const $ = i => document.getElementById(i);
    return {home: !$('start').hidden, lens: document.querySelector('#lens [aria-pressed=true]')?.textContent, title: $('title').textContent,
      reset: !$('reset').hidden, wide: document.documentElement.scrollWidth - innerWidth,
      broken: /NaN|undefined|Infinity/.test($('side').textContent + $('start').innerHTML + ['own', 'place', 'whole', 'brk'].map(i => $(i).innerHTML).join('')),
      layers: ['lab', 'own', 'place', 'whole', 'brk'].filter(i => !$(i).hidden).length,
      text: JSON.stringify([location.hash, $('sub').textContent, $('yr').textContent, $('cmp').value, $('kt').textContent, $('side').textContent.slice(0, 80), $('side').textContent.length])};
  });
  const click = (p, s) => p.evaluate(s => document.querySelector(s).click(), s);
  const set = (p, id, v, e = 'change') => p.evaluate(([id, v, e]) => { const x = document.getElementById(id); x.value = v; x.dispatchEvent(new Event(e)); }, [id, v, e]);

  async function links(name, size) {
    const p = await open(size);
    check((await state(p)).home, `${name}: the bare address opens home`);
    if (process.env.SHOTS) await p.screenshot({path: path.join(process.env.SHOTS, `${name}-home.png`)});
    for (const [hash, lens] of Object.entries(VIEWS)) {
      await go(p, hash); const s = await state(p);
      check(!s.home && s.lens === lens, `${name}: #${hash} opens ${lens}`, s.lens);
      check(!s.broken && s.layers < 2, `${name}: #${hash} draws cleanly`);
      check(s.wide <= 0, `${name}: #${hash} fits the width`, `${s.wide}px over`);
      if (TILES.includes(hash)) check(!s.reset, `${name}: #${hash} starts with no Reset button`);
      if (process.env.SHOTS) await p.screenshot({path: path.join(process.env.SHOTS, `${name}-${hash}.png`)});
    }
    await go(p, '');
    for (const t of TILES) {
      await click(p, `#start a[href="#${t}"]`); await p.waitForTimeout(60);
      check(!(await state(p)).home, `${name}: the ${t} tile opens its view`);
      await click(p, 'header a.brand'); await p.waitForTimeout(60);
      check((await state(p)).home, `${name}: the logo goes home from ${t}`);
    }
    await set(p, 's-pick', 'ohio'); await p.waitForTimeout(80);
    check(await p.evaluate(() => location.hash) === '#ohio', `${name}: the state picker opens Ohio`);
    await p.close();
  }

  // change things in each lens, then Reset must bring back exactly the opening view
  async function resets(name, size) {
    const p = await open(size, 'spending');
    const cases = {
      spending: [() => set(p, 'y', 2010, 'input'), () => set(p, 'cmp', '10'), () => click(p, '#ma'), () => click(p, '#tabs button:nth-child(3)'), () => set(p, 'q', 'navy', 'input')],
      'money-in': [() => set(p, 'cmp', '1')], 'who-pays': [() => click(p, '#mi'), () => set(p, 'y', 1985, 'input')],
      wealth: [() => click(p, '#om [data-k=avg]'), () => click(p, '#oby [data-k=race]')], 'what-counts': [() => click(p, '#lg')],
      'whole-purse': [() => click(p, '#wb [data-k=topic]')], massachusetts: [() => set(p, 'pr', 1, 'input')], 'tax-breaks': [() => set(p, 'brg', 2005, 'input')]};
    for (const [hash, acts] of Object.entries(cases)) {
      await go(p, hash); const before = (await state(p)).text;
      for (const a of acts) { await a(); await p.waitForTimeout(40); }
      check((await state(p)).reset, `${name}: Reset shows after a change in ${hash}`);
      await click(p, '#reset'); await p.waitForTimeout(120);
      const s = await state(p);
      check(s.text === before && !s.reset, `${name}: Reset restores ${hash}`, `\n  ${before}\n  ${s.text}`);
    }
    await p.close();
  }

  // press things in a random but repeatable order
  async function wander(name, size, seed) {
    const p = await open(size, 'spending'), log = [];
    const next = n => (seed = (seed * 1103515245 + 12345) % 2147483648) % n;
    for (let i = 0; i < 150; i++) {
      log.push(await p.evaluate(([r, t]) => {
        const seen = e => e.offsetParent && !e.closest('[inert]') && !e.disabled;
        const home = !document.getElementById('start').hidden;
        const all = [...document.querySelectorAll(home ? '#start .in a, #s-pick' : 'body>header a.brand, #lens button, .modes button, .modes select, #tabs button, #reset, #pane button, main button, main input[type=range], main select, #ps .b, #bs .b, #ws .b')].filter(e => e.ownerSVGElement ? !e.closest('[hidden]') : seen(e));
        const e = all[r % all.length];
        if (e.tagName === 'SELECT') { const o = [...e.options].filter(o => !o.disabled); e.value = o[t % o.length].value; e.dispatchEvent(new Event('change')); }
        else if (e.type === 'range') { e.value = +e.min + t % (e.max - e.min + 1); e.dispatchEvent(new Event('input')); }
        else e.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true}));
        return e.id || e.dataset.l || e.dataset.k || e.getAttribute('href') || e.tagName;
      }, [next(100000), next(1000)]));
      await p.waitForTimeout(8);
      const s = await state(p);
      if (s.broken || s.layers > 1 || s.wide > 0) { check(false, `${name}: after ${log.slice(-5).join(', ')}`, JSON.stringify({...s, text: undefined})); break; }
    }
    check(true, `${name}: wandered`);
    await p.close();
  }

  async function phone() {
    const p = await open([390, 664], 'spending');
    const shown = id => p.evaluate(id => getComputedStyle(document.getElementById(id)).visibility === 'visible', id);
    check(await shown('stage') && !await shown('side'), 'phone: opens on Circles');
    await click(p, '#pd'); check(await shown('side') && !await shown('stage'), 'phone: Details takes over the space');
    await click(p, '#pm'); await set(p, 'q', 'navy', 'input'); await p.waitForTimeout(80);
    check(await shown('side'), 'phone: searching opens Details');
    await p.close();
  }

  const DESK = [1440, 900], PHONE = [390, 664];
  await Promise.all([links('desktop', DESK), links('phone', PHONE), resets('desktop', DESK), resets('phone', PHONE), wander('desktop', DESK, 11), wander('desktop', DESK, 23), wander('phone', PHONE, 37), phone()]);
  console.log(`${passed} passed, ${failed} failed`);
  await browser.close(); server.close(); process.exit(failed ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
