#!/usr/bin/env python3
"""28/12/2026 20:09, Patricio: "en el caso que el set salga USD 16 pongámoslo a un precio más alto".
Sets de 2 piezas de USD 15 o más: $49.900 (antes $44.900). Sets de 4 piezas: $54.900 (antes $44.900). Sale el rompecabezas 68784.
Toca index.html en el lugar (no regenerar con armar_pedido.py: perdería la revisión de talles del 28/12) y los ene_*.tsv."""
import csv, os, re
T = os.path.dirname(os.path.abspath(__file__)); IDX = os.path.join(T, '..', 'index.html'); FUERA = {'68784'}
cambios = {}
for f in ('carters', 'gap', 'hm'):
    p = os.path.join(T, f'ene_{f}.tsv'); cols = open(p, encoding='utf-8').readline().rstrip('\n').split('\t'); rows = []
    for r in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
        if r['code'] in FUERA: continue
        if r['cat'] == 'Sets 2 Piezas' and r['fijo'] == '44900' and r['code'] != '1V259010':
            n = '4 Piezas' in r['nombre']; nuevo = 54900 if n else 49900 if float(r['usd']) >= 15 else None
            if nuevo: r['fijo'] = str(nuevo); cambios[r['code']] = (nuevo, float(r['usd']), int(r['costo']), r['nombre'])
        rows.append(r)
    w = csv.DictWriter(open(p, 'w', encoding='utf-8', newline=''), cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
hechos = []
def uno(m):
    b = m[0]; c = re.search(r'data-code="([^"]+)"', b)[1]
    if c in FUERA: hechos.append(c); return ''
    if c not in cambios: return b
    v = cambios[c][0]; assert b.count('data-precio="44900"') == 1 and b.count('<b>$44.900</b>') == 1, c
    hechos.append(c); return b.replace('data-precio="44900"', f'data-precio="{v}"').replace('<b>$44.900</b>', f'<b>${v:,}</b>'.replace(',', '.'))
s = open(IDX, encoding='utf-8').read(); s = re.sub(r'<article class="card".*?</article>\n?', uno, s, flags=re.S); open(IDX, 'w', encoding='utf-8').write(s)
print(len(cambios), 'en los tsv;', len(hechos), 'en la tienda')
for c in hechos: print(c, cambios.get(c, 'FUERA'))
