#!/usr/bin/env python3
"""Pedido Enero (26/12/2026): Carter's, OshKosh y Skip Hop → tools/ene_carters.tsv. Dólar MEP $1.660. Uso: ofertas_26dic_carters.py tools/ene_carters_raw.json
Liquidación hasta USD 20 (el 40% extra ya está en el precio de la web) + packs de bodies, pijamas y sets que no son liquidación, hasta USD 20 y solo si entran en el techo.
Sin cupón FESTIVE: ya no se publica. Fuera: Navidad, Halloween, adelantos (Sneak Peek), un solo talle. Skip Hop: solo liquidación, costo + USD 8."""
import csv, json, os, re, subprocess, sys, collections
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import precio as P, regla_precios as R
COT = 1660; MAX = 20; MIN = 4; P.COT = COT
FIESTA = re.compile(r"christmas|holiday|santa\b|reindeer|xmas|jolly|merry|halloween|pumpkin|snowman|gingerbread|candy ?cane|party monster|hanukkah|ghost|skeleton|costume|\belf\b|grinch|thanksgiving|turkey|nutcracker|snowflake|4th of july|fourth of july|americana|rudolph|1st easter", re.I)
raw = json.load(open(sys.argv[1])); F = {}; conv = []; FUERA_FOTO = set(open(os.path.join(T, 'ene_fuera_fotos.txt')).read().split())   # Navidad/Halloween que el nombre no dice (visto en las fotos)
inf = collections.Counter()
for r in raw:
    if r['code'] in FUERA_FOTO: continue
    if r.get('gone') or not r.get('vs') or not r.get('name'): continue
    segs = set((r.get('seg') or '').split(',')) - {''}
    if FIESTA.search(r['name']): inf['Navidad/Halloween'] += 1; continue
    if r.get('sp'): inf['Sneak Peek'] += 1; continue
    kid = bool(segs) and all(s.startswith('4to14') for s in segs); adult = any('adult' in s or s in ('women', 'men') for s in segs)
    img = r['img'] if r['img'].startswith('http') else 'https://www.carters.com/on/demandware.static/-/Sites-carters_master_catalog/default/' + r['img']
    conv.append({'code': r['code'], 'name': r['name'].replace('Pyjama', 'Pajama'), 'brand': r.get('brand') or 'carters', 'seg': 'Adult' if adult else ('Kid' if kid else ''), 'img': img, 'vs': [{'s': a, 'p': b, 'st': bool(c)} for a, b, c in r['vs']]}); F[r['code']] = r
json.dump(conv, open('/tmp/ene_conv.json', 'w'))
o = subprocess.run([sys.executable, os.path.join(T, 'carters_traducir.py'), '--entrada', '/tmp/ene_conv.json', '--salida', '/tmp/ene_trad.tsv', '--max', '30'], capture_output=True, text=True, cwd=T); print(o.stdout.strip()[:600], o.stderr[-400:])
PESO_SH = [(r'Bottle|Tumbler', 220), (r'Cup|Sippy|Bowl|Plate|Utensil|Spoon|Fork|Snack|Container', 150), (r'Bib', 60), (r'Lunch|Backpack', 400), (r'Bag|Tote|Duffle', 450), (r'Tub', 900), (r'Towel|Hooded', 300), (r'Spout', 100)]
def x900(v): return int(round((v + 100) / 1000)) * 1000 - 100
def costo(usd, g): return (usd * 1.07 + g / 1000 * P.FLETE_KG + .85) * COT
out = []
for r in csv.DictReader(open('/tmp/ene_trad.tsv', encoding='utf-8'), delimiter='\t'):
    f = F[r['code']]; usd = float(r['usd']); cat = r['cat']; cl = bool(f.get('cl')); sh = r['marca'] == 'skiphop'
    if usd > MAX: inf['> USD 20'] += 1; continue
    if sh:
        if not cl: inf['Skip Hop sin oferta'] += 1; continue
        c = costo(usd, next((g for k, g in PESO_SH if re.search(k, f['name'], re.I)), 200)); p = x900(c + 8 * COT)
    else:
        if not cl and cat not in ('Packs de Bodies', 'Pijamas', 'Pijamas de Polar', 'Sets 2 Piezas'): inf['no liquidación, otra categoría'] += 1; continue
        p, c, rol = R.regla(cat, r['nombre'], usd, COT); fijo = None
        if cat == 'Packs de Bodies':
            n = R.n_pack(r['nombre'], 5); fijo = 54900 if n == 3 else (59900 if n in (4, 5) else None)   # 26/12 14:13 (Patricio): packs de 4 y 5 a $59.900 (a la mañana estuvieron a $54.900)
        elif cat == 'Pijamas de Polar': fijo = 35900
        if r['code'] in R.FIJOS and (p is None or p > R.FIJOS[r['code']]): fijo = R.FIJOS[r['code']]
        if r['code'] in R.FORZADOS: fijo = R.FORZADOS[r['code']]
        if fijo and fijo - c >= MIN * COT: p = fijo
        elif p is None: inf['no deja el mínimo dentro del techo'] += 1; continue
    if re.search(r'Pajama Hoodie', f['name']): r['nombre'] = r['nombre'].replace('Pijama de Polar', 'Buzo de Pijama Polar', 1)
    if re.search(r'Pajama Bottoms|Pajama Pants', f['name'], re.I) and not re.search('Set', f['name']): r['nombre'] = r['nombre'].replace('Pijama', 'Pantalón de Pijama', 1)
    r['nombre'] = r['nombre'].replace('Frisa Liviana', 'de Algodón Liviano'); r['fijo'] = str(p); r['promo'] = ''; r['liq'] = '1' if cl else ''; r['en'] = f['name']; r['costo'] = str(round(c)); out.append(r)
cols = ['code', 'cat', 'gen', 'nombre', 'usd', 'talles', 'img', 'fijo', 'marca', 'promo', 'liq', 'en', 'costo']
w = csv.DictWriter(open(os.path.join(T, 'ene_carters.tsv'), 'w', encoding='utf-8', newline=''), cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(out)
print(len(out), dict(inf)); print(collections.Counter((r['marca'], r['cat']) for r in out).most_common(50))
