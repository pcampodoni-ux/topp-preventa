// Revisión del pedido de enero, H&M: pegar en una pestaña de www2.hm.com abierta en una página de producto. Misma salida que ene_carters_rev.js; window.__revBlk = no leídos.
(async () => {
  const B = 'https://topp.wowcyk.com/', o = { cache: 'no-store' };
  const idx = await (await fetch(B + 'index.html?t=' + Date.now(), o)).text(), tsv = (await (await fetch(B + 'tools/ene_hm.tsv?t=' + Date.now(), o)).text()).trim().split('\n').map(l => l.split('\t'));
  const h = tsv[0], U = {}; for (const r of tsv.slice(1)) U[r[h.indexOf('code')]] = +r[h.indexOf('usd')];
  const E = {}; for (const m of idx.matchAll(/data-marca="hm"[^>]*data-talles="([^"]*)" data-code="([^"]+)"/g)) E[m[2]] = m[1].split('|');
  const norm = s => { const m = s.match(/\(([^)]+)\)/); s = (m ? m[1] : s).trim(); if (/^[\d½-]+M$/.test(s)) return s; const y = s.match(/^([\d½]+(?:-[\d½]+)?)Y\+?$/); return y ? y[1] + ' años' : s; };
  window.__REV = {}; window.__revBlk = []; window.__revDone = 0; const by = {}; for (const c of Object.keys(E)) (by[c.slice(0, 7)] = by[c.slice(0, 7)] || []).push(c);
  const q = Object.values(by); window.__revTotal = q.length; const sl = ms => new Promise(r => setTimeout(r, ms));
  async function base(codes) {
    const r = await fetch('/en_us/productpage.' + codes[0] + '.html'); if (r.status === 404) { for (const c of codes) window.__REV[c] = { gone: 1 }; return true; }
    const t = await r.text(), m = t.match(/<script id="__NEXT_DATA__"[^>]*>([\s\S]*?)<\/script>/); if (!m) return false;
    const pp = JSON.parse(m[1]).props.pageProps.productPageProps, p = pp && pp.aemData && pp.aemData.productArticleDetails; if (!p) { for (const c of codes) window.__REV[c] = { gone: 1 }; return true; }
    const av = new Set((pp.ssrAvailability && pp.ssrAvailability.availability) || []); if (!av.size) { window.__sinDisp = (window.__sinDisp || 0) + 1; }
    for (const c of codes) { const v = p.variations && p.variations[c]; const s = v ? (v.sizes || []).filter(z => av.has(z.sizeCode)).map(z => norm(z.name)) : []; if (!s.length) { window.__REV[c] = { gone: 1 }; continue; }
      const u = Math.min(...[+v.whitePriceValue, +v.redPriceValue].filter(x => x > 0)), falta = E[c].filter(x => !s.includes(x)); if (falta.length || Math.abs(u - U[c]) > .005) window.__REV[c] = { falta, p: u }; }
    return true;
  }
  async function w() { while (q.length) { const codes = q.shift(); let ok = false;
    for (let k = 0; k < 3 && !ok; k++) { try { ok = await base(codes); } catch (e) {} if (!ok) await sl(4000); }
    if (!ok) window.__revBlk.push(...codes); window.__revDone++; await sl(900); } }
  w(); w(); return window.__revTotal;
})()
