// Screenshots in WebKit and Chromium on phone, tablet and desktop sizes; prints layout numbers.
const { webkit, chromium, devices } = require('playwright');
const fs = require('fs');
const BASE = process.env.BASE, OUT = process.env.OUT;
fs.mkdirSync(OUT, { recursive: true });
const VIEWS = [
  ['iphone', webkit, devices['iPhone 15']],
  ['iphone-land', webkit, devices['iPhone 15 landscape']],
  ['ipad-port', webkit, devices['iPad (gen 7)']],
  ['ipad-land', webkit, devices['iPad (gen 7) landscape']],
  ['ipadpro-port', webkit, devices['iPad Pro 11']],
  ['ipadpro-land', webkit, devices['iPad Pro 11 landscape']],
  ['android', chromium, devices['Pixel 7']],
  ['mac-safari', webkit, { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }],
];
const PAGES = [['home', '/'], ['pubs', '/publications/'], ['blog', '/blog/'], ['post', '/blog/2026/PMV-GLMB/']];
(async () => {
  const out = [];
  for (const [vname, engine, dev] of VIEWS) {
    const browser = await engine.launch();
    for (const theme of ['light', 'dark']) {
      const ctx = await browser.newContext({ ...dev, colorScheme: theme });
      await ctx.addInitScript(t => { try { localStorage.setItem('theme', t); } catch (e) {} }, theme);
      for (const [pname, path] of PAGES) {
        if (theme === 'dark' && pname !== 'home' && pname !== 'pubs') continue;
        const page = await ctx.newPage();
        const tag = `${vname}-${theme}-${pname}`;
        try {
          await page.goto(BASE + path, { waitUntil: 'load', timeout: 60000 });
          await page.waitForTimeout(1200);
          const vp = page.viewportSize();
          await page.screenshot({ path: `${OUT}/${tag}-top.png`, clip: { x: 0, y: 0, width: vp.width, height: Math.min(vp.height, 180) } });
          const info = await page.evaluate(() => {
            const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
            const ul = document.querySelector('#navbarNav .navbar-nav');
            const brand = document.querySelector('#navbar .navbar-brand');
            return { w: innerWidth, docW: document.documentElement.scrollWidth, nav: r(document.querySelector('#navbar > .container')),
              ul: r(ul), ulScroll: ul && ul.scrollWidth, toggler: getComputedStyle(document.querySelector('.navbar-toggler')).display,
              brand: brand ? [getComputedStyle(brand).display, r(brand)] : null };
          });
          if (vname === 'iphone' && pname === 'home') {
            await page.click('.navbar-toggler').catch(() => {});
            await page.waitForTimeout(700);
            await page.screenshot({ path: `${OUT}/${tag}-menu.png` });
            await page.click('.navbar-toggler').catch(() => {});
            await page.waitForTimeout(500);
          }
          await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
          await page.waitForTimeout(1200);
          await page.screenshot({ path: `${OUT}/${tag}-bottom.png` });
          info.below = await page.evaluate(() => {
            const sheet = document.querySelector('div[role=main] > *'); const s = sheet.getBoundingClientRect(); const res = [];
            for (const e of document.querySelectorAll('body *')) {
              const b = e.getBoundingClientRect();
              if (b.width > 0 && b.height > 0 && b.bottom > s.bottom - 2 && b.top < innerHeight && !sheet.contains(e) && !e.closest('footer') )
                res.push([e.tagName, e.id, String(e.className).slice(0, 30), getComputedStyle(e).position, Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]);
            }
            return res.slice(0, 15);
          });
          out.push([tag, info]);
        } catch (e) { out.push([tag, String(e).slice(0, 200)]); }
        await page.close();
      }
      await ctx.close();
    }
    await browser.close();
  }
  fs.writeFileSync(`${OUT}/layout.json`, JSON.stringify(out, null, 1));
  for (const o of out) console.log(JSON.stringify(o));
})();
