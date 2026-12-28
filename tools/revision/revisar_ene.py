#!/usr/bin/env python3
"""Revisión del pedido de ENERO (tools/ene_*.tsv). Reemplaza a revisar.py, que lee el catálogo de noviembre.
Saca de index.html los talles agotados y los productos sin stock. NO cambia ningún precio ni agrega productos: los costos que cambiaron se informan (Patricio, 28/12).
Un producto queda publicado mientras tenga al menos 1 talle en stock.
  --carters /tmp/rev_carters.json  = window.__REV de ene_carters_rev.js
  --hm /tmp/rev_hm.json            = window.__REV de ene_hm_rev.js
  --gap /tmp/rev_gap.json          = lo que devuelve ene_gap_rev.js; los talles de GAP salen de tools/gf_raw.json recién relevado (workflow con max=40). --sin-talles-gap si el workflow falló
  --seco = solo informa. Freno: si saldría más del 15 % de una marca, no aplica nada (salvo --forzar)."""
import argparse, csv, json, os, re, sys, html, collections
R = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(R); IDX = os.path.join(T, '..', 'index.html')
sys.path.insert(0, T); import precio as P
ap = argparse.ArgumentParser()
for x in ('carters', 'hm', 'gap'): ap.add_argument('--' + x)
for x in ('seco', 'forzar', 'sin-talles-gap'): ap.add_argument('--' + x, action='store_true')
a = ap.parse_args(); L = lambda f: json.load(open(f, encoding='utf-8')) if f else {}
rev = {**L(a.carters), **L(a.hm)}; gap = L(a.gap)
tsv = {}
for f in ('ene_carters', 'ene_gap', 'ene_hm'):
    for r in csv.DictReader(open(os.path.join(T, f + '.tsv'), encoding='utf-8'), delimiter='\t'): tsv[r['code']] = r
s = open(IDX, encoding='utf-8').read(); cards = re.findall(r'<article class="card".*?</article>\n?', s, re.S)
at = lambda c, k: re.search(f'data-{k}="([^"]*)"', c).group(1)
if gap:
    src = open(os.path.join(T, 'gf_traducir.py'), encoding='utf-8').read(); raw = {x['pid']: x for x in L(os.path.join(T, 'gf_raw.json'))}
    ns = {}; exec(re.search(r'^SZ = \{.*?\}', src, re.S | re.M).group(0), ns); SZ = ns['SZ']
    for c in cards:
        if at(c, 'marca') != 'gapfactory': continue
        k = at(c, 'code'); d = {}
        if k in gap['no']: rev[k] = {'gone': 1}; continue
        if not a.sin_talles_gap and k not in gap['bajo'] and raw.get(k, {}).get('sizes'):
            if not any(ok for _, ok in raw[k]['sizes']): rev[k] = {'gone': 1}; continue
            hay = {SZ.get(z.upper().strip()) for z, ok in raw[k]['sizes'] if ok}; d['falta'] = [t for t in at(c, 'talles').split('|') if t not in hay]
        if k in gap['dif']: d['p'] = gap['dif'][k][1]
        if d.get('falta') or 'p' in d: rev[k] = d
inf = collections.defaultdict(list); tot = collections.Counter(); sale = collections.Counter(); nuevo = s; n0 = len(cards)
for c in cards:
    k = at(c, 'code'); m = at(c, 'marca'); tot[m] += 1; d = rev.get(k)
    if not d: continue
    nom = f"{html.unescape(at(c, 'nom'))} [{m} {k}]"; tal = at(c, 'talles').split('|'); quedan = [t for t in tal if t not in d.get('falta', [])]
    if d.get('gone') or not quedan: inf['SALIÓ (agotado o fuera del sitio)'].append(nom); sale[m] += 1; nuevo = nuevo.replace(c, '', 1); continue
    if len(quedan) < len(tal):
        fuera = [t for t in tal if t not in quedan]; inf['TALLES AGOTADOS'].append(f"{nom}: {', '.join(fuera)}"); c2 = c.replace(f'data-talles="{"|".join(tal)}"', f'data-talles="{"|".join(quedan)}"', 1)
        for t in fuera: c2 = c2.replace(f'<button class="tl" data-t="{t}">{t}</button>', '')
        c2 = re.sub(r'<p class="lb">(?:(?!</p>).)*</p>\n<div class="tls"></div>\n', '', c2); nuevo = nuevo.replace(c, c2, 1)
    r = tsv.get(k)
    if r and d.get('p') is not None:
        v = float(r['usd']); h = d['p']; pr = int(at(c, 'precio')); dc = (h - v) * 1.07 * P.COT; costo = int(r['costo']) + dc
        if abs(h - v) > .011: inf['SUBIÓ EL COSTO (precio sin tocar)' if h > v else 'BAJÓ EL COSTO (precio sin tocar)'].append(f"{nom} ({at(c, 'cat')}): USD {v:g} → {h:g} · publicado ${pr:,} · deja ${pr - costo:,.0f} (antes ${pr - int(r['costo']):,})".replace(',', '.'))
print('Publicados:', n0, '→', n0 - sum(sale.values()), dict(tot)); print({k: len(v) for k, v in inf.items()})
malas = [m for m in sale if sale[m] > .15 * tot[m]]
json.dump(inf, open('/tmp/informe_ene.json', 'w'), ensure_ascii=False, indent=1)
if malas and not a.forzar: print('FRENO: sale más del 15 % de', malas, '→ no se aplicó nada; revisar a mano'); sys.exit(2)
if not a.seco and nuevo != s:
    p0 = {at(c, 'code'): at(c, 'precio') for c in cards}; p1 = {at(c, 'code'): at(c, 'precio') for c in re.findall(r'<article class="card".*?</article>', nuevo, re.S)}
    assert all(p0[k] == v for k, v in p1.items()) and 'var ABIERTO = true;' in nuevo
    open(IDX, 'w', encoding='utf-8').write(nuevo); print('index.html actualizado')
