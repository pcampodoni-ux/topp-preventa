#!/usr/bin/env python3
"""Pedido Enero (26/12/2026): ofertas de GAP Factory y H&M → tools/ene_gap.tsv y tools/ene_hm.tsv. Dólar MEP $1.660.
GAP: costo = precio de la web con el "Extra 50% off" que se aplica solo al pagar (tools/ene_gap_flags.json: 1 = lo lleva). El 10% extra no se descuenta.
H&M: Winter Sale, precio rojo (tools/ene_hm_raw.json). Precio de venta: tools/regla_precios.py. Fuera: Navidad, Halloween, disfraces, calzado, accesorios."""
import csv, json, os, re, subprocess, sys, collections
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import precio as P, regla_precios as R
COT = 1660; MAX = 20; P.COT = COT
FIESTA = re.compile(r"christmas|holi?day|hoilday|fourth of july|americana|4th of july|santa|reindeer|xmas|x-mas|jolly|merry|halloween|pumpkin|snowman|gingerbread|candy ?cane|party monster|hanukkah|ghost|skeleton|skull|costume|\belf\b|grinch|thanksgiving|turkey|boo!|deer crew|spider$|black/spider|gray/spider|/trees|nutcracker|navid|snowflake", re.I)
def x900(v): return int(round((v + 100) / 1000)) * 1000 - 100
def poner(r, inf):
    usd = float(r['usd'])
    p, c, rol = R.regla(r['cat'], r['nombre'], usd, COT)
    if r['cat'] == 'Pijamas' and re.match(r'Pack 2', r['nombre']):      # dos pijamas: doble peso
        c = (usd * 1.07 + .43 * P.FLETE_KG + .85) * COT; p = min(x900(c + 15 * COT), 59900); p = p if p - c >= 5 * COT else None
    if r['cat'] == 'Packs de Bodies':                                   # los de H&M salen por la regla del pack
        n = R.n_pack(r['nombre'], 2); c = (usd * 1.07 + .06 * n * P.FLETE_KG + .85) * COT; p = min(x900(c + 10 * COT), {2: 39900, 3: 49900}.get(n, 59900)); p = p if p - c >= 5 * COT else None
    if p is None: inf['no deja USD 5 dentro del techo'] += 1; return None
    r['fijo'] = str(p); r['costo'] = str(round(c)); return r

MOT = [('moana', 'Moana'), ('peppa', 'Peppa Pig'), ('stitch', 'Lilo & Stitch'), ('/cars', 'Cars'), ('ultimate', ''), ('lilo', 'Lilo & Stitch'), ('hello kitty', 'Hello Kitty'), ('minecraft', 'Minecraft'), ('bluey', 'Bluey'), ('paw patrol', 'Paw Patrol'), ('mickey', 'Mickey'), ('minnie', 'Minnie'), ('lion king', 'El Rey León'), ('winnie', 'Winnie the Pooh'),
       ('snoopy', 'Snoopy'), ('mario', 'Super Mario'), ('sonic', 'Sonic'), ('pok', 'Pokémon'), ('simpson', 'Los Simpson'), ('garfield', 'Garfield'), ('spongebob', 'Bob Esponja'), ('my melody', 'My Melody'), ('kpop', 'KPop Demon Hunters'), ('spider-man', 'Spider-Man'), ('spiderman', 'Spider-Man'),
       ('cinnamoroll', 'Cinnamoroll'), ('gabby', 'La Casa de Gabby'), ('frozen', 'Frozen'), ('squishmallows', 'Squishmallows'), ('miffy', 'Miffy'), ('champions', 'Champions League'), ('nasa', 'NASA'), ('hot wheels', 'Hot Wheels'), ('barbie', 'Barbie'), ('marvel', 'Marvel'), ('disney', 'Disney'), ('princess', 'Princesas'), ('capyfun', 'Carpinchos'), ('smiley', 'Smiley'), ('pochacco', 'Pochacco'), ('honda', 'Honda'),
       ('teddy bear', 'Ositos'), ('bear', 'Ositos'), ('dinosaur', 'Dinosaurios'), ('triceratops', 'Dinosaurios'), ('t. rex', 'Dinosaurios'), ('giraffe', 'Jirafas'), ('cherr', 'Cerezas'), ('heart', 'Corazones'), ('bows', 'Moños'), ('leopard', 'Animal Print'), ('unicorn', 'Unicornios'), ('whale', 'Ballenas'), ('boat', 'Barquitos'), ('raspberr', 'Frambuesas'), ('lemon', 'Limones'), ('panda', 'Pandas'),
       ('floral', 'Flores'), ('flower', 'Flores'), ('roses', 'Rosas'), ('strip', 'Rayas'), ('plaid', 'Escocés'), ('check', 'Escocés'), ('dot', 'Lunares'), ('vehicle', 'Vehículos'), ('cars', 'Autos'), ('space', 'Espacio'), ('fruit', 'Frutas'), ('bird', 'Pajaritos'), ('dog', 'Perritos'), ('horse', 'Caballos'), ('palm', 'Palmeras'), ('robot', 'Robot'), ('rainbow', 'Arcoíris'), ('butterfl', 'Mariposas'), ('star', 'Estrellas'), ('animal', 'Animales')]
LIC = MOT[:MOT.index(('teddy bear', 'Ositos'))] + [('star wars', 'Star Wars'), ('batman', 'Batman'), ('superman', 'Superman'), ('toy story', 'Toy Story'), ('elsa', 'Frozen'), ('peanuts', 'Snoopy'), ('harry potter', 'Harry Potter'), ('jurassic', 'Jurassic World'), ('transformers', 'Transformers'), ('barbie', 'Barbie')]

FUERA_FOTO = set(open(os.path.join(T, 'ene_fuera_fotos.txt')).read().split())   # Navidad/Halloween que el nombre no dice (visto en las fotos)

# ---------- GAP ----------
subprocess.run([sys.executable, os.path.join(T, 'gf_traducir.py')], env={**os.environ, 'GAP_MAX': '40'}, check=True, stdout=subprocess.DEVNULL)
raw = {a['pid']: a for a in json.load(open(os.path.join(T, 'gf_raw.json')))}
fl = json.load(open(os.path.join(T, 'ene_gap_flags.json'))); inf = collections.Counter(); out = []; seenG = collections.Counter()
for r in csv.DictReader(open(os.path.join(T, 'gapfactory.tsv'), encoding='utf-8'), delimiter='\t'):
    if r['code'] in FUERA_FOTO: continue
    a = raw[r['code']]; f = fl.get(r['code'])
    if not f: inf['sin dato de promo'] += 1; continue
    if r['cat'] in ('Accesorios', 'Medias', 'Packs de Bodies'): inf['accesorios y medias'] += 1; continue
    if FIESTA.search(a['name'] + ' ' + a['color']): inf['Navidad/Halloween'] += 1; continue
    lista = float(r['usd']); r['usd_lista'] = f'{lista:g}'; r['usd'] = f'{lista * (.5 if f[0] == 1 else 1):.2f}'
    if float(r['usd']) > MAX: inf['> USD 20'] += 1; continue
    r['marca'] = 'gapfactory'; r['nombre'] = r['nombre'].replace('Frisa', 'Algodón')
    if re.search(r'Sweater Shorts', a['name']): inf['short de sweater'] += 1; continue
    lic = next((es for en, es in LIC if es and en != '/cars' and en in (a['name'] + ' ' + a['color']).lower()), '')
    if not lic and re.search('disney', a['name'], re.I): lic = 'Disney'
    if lic and lic not in r['nombre']: r['nombre'] = re.sub(r' \((?!modelo)[^)]*\)$', '', r['nombre']).replace(' Estampada', f' {lic} Estampada', 1).replace(' Estampado', f' {lic} Estampado', 1); r['nombre'] += '' if lic in r['nombre'] else f' {lic}'
    seenG[r['nombre']] += 1
    if seenG[r['nombre']] > 1: r['nombre'] = re.sub(r' \(modelo \d+\)$', '', r['nombre']) + f" (modelo {seenG[r['nombre']]})"
    r = poner(r, inf)
    if r: r['off'] = str(round(100 * (1 - float(r['usd']) / a['reg']))) if a.get('reg') else ''; r['en'] = a['name'] + ' - ' + a['color']; r['orig'] = f"{a.get('reg', '')}"; out.append(r)
print('GAP', len(out), dict(inf), dict(collections.Counter(r['cat'] for r in out)))
cols = ['code', 'cat', 'gen', 'nombre', 'usd', 'talles', 'img', 'fijo', 'marca', 'usd_lista', 'orig', 'off', 'en', 'costo']
w = csv.DictWriter(open(os.path.join(T, 'ene_gap.tsv'), 'w', encoding='utf-8', newline=''), cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(out)

# ---------- H&M ----------
src = open(os.path.join(T, 'hm.py'), encoding='utf-8').read().split('raw = json.load')[0]
H = {'__file__': os.path.join(T, 'hm.py')}; exec(src, H)
H['COLOR'][:0] = [('dark red', 'Bordó'), ('dark plum', 'Ciruela'), ('charcoal', 'Gris Oscuro'), ('taupe', 'Topo'), ('mint green', 'Verde Agua'), ('khaki green', 'Verde Militar'), ('peach', 'Durazno'), ('denim', 'Jean'), ('dusty rose', 'Rosa Viejo')]
TIP = [(r'pajama jumpsuit|sleepsuit', 'Pijamas', 'Pijama'), (r'pajama|pyjama', 'Pijamas', 'Pijama'), (r'boxer|briefs|underwear', 'Ropa interior', 'Bóxers'), (r'swim|bikini|rash', None, None),
       (r'\bset\b|sweatsuit|piece', 'Sets 2 Piezas', 'Set'), (r'bodysuit', 'Bodies', 'Body'), (r'romper|jumpsuit|dungaree|overalls?$', 'Enteritos', 'Enterito'), (r'dress(?!y)', 'Vestidos', 'Vestido'), (r'skort|skirt', 'Vestidos', 'Pollera'),
       (r'hoodie|hooded', 'Buzos', 'Buzo Canguro'), (r'sweatshirt', 'Buzos', 'Buzo'), (r'cardigan|sweater', 'Buzos', 'Cárdigan'), (r'shorts', 'Shorts', 'Short'), (r'leggings|treggings', 'Pantalones', 'Calza'), (r'jeans|jeggings', 'Pantalones', 'Jean'),
       (r'joggers|sweatpant', 'Pantalones', 'Pantalón Jogging'), (r'pants|trousers|chinos', 'Pantalones', 'Pantalón'), (r'jacket|coat|parka', 'Camperas', 'Campera'), (r'overshirt|shirt\b(?<!t-shirt)|blouse', 'Remeras', 'Camisa'), (r'tank|vest top', 'Remeras', 'Musculosa'), (r't-shirts?|henley|tops?\b', 'Remeras', 'Remera')]
PLUR = {'Bóxers': 'Bóxers', 'Body': 'Bodies', 'Pijama': 'Pijamas', 'Remera': 'Remeras', 'Camisa': 'Camisas', 'Buzo': 'Buzos', 'Buzo Canguro': 'Buzos Canguro', 'Calza': 'Calzas', 'Short': 'Shorts', 'Pantalón Jogging': 'Pantalones Jogging', 'Pantalón': 'Pantalones', 'Musculosa': 'Musculosas', 'Jean': 'Jeans', 'Vestido': 'Vestidos'}
def talle(s):
    m = re.search(r'\(([^)]+)\)', s); s = (m.group(1) if m else s).strip()
    if re.fullmatch(r'[\d½-]+M', s): return s
    m = re.fullmatch(r'([\d½]+(?:-[\d½]+)?)Y\+?', s); return f'{m.group(1)} años' if m else None
inf = collections.Counter(); out = []; seen = collections.Counter()
for code, t, cat, sr, sw, w0, red, img, sizes in json.load(open(os.path.join(T, 'ene_hm_raw.json'))):
    if code in FUERA_FOTO: continue
    if FIESTA.search(t + ' ' + sw): inf['Navidad/Halloween'] += 1; continue
    if re.search(r'shoes|slipper|accessor|hats|sock|tights|outerwear|scarves|characters|sleepingbag|sports?$|bath|toys|bedding|blazer', cat) or re.search(r'case|slipper|tights|socks|hat\b|cap\b|beanie|mitten|bib|blanket|vest\b|padded', t, re.I): inf['calzado, accesorios y abrigo'] += 1; continue
    tal = list(dict.fromkeys(x for x in map(talle, sizes.split('|')) if x))
    if len(tal) < 2: inf['menos de 2 talles'] += 1; continue
    c = b = None
    for pat, c1, b1 in TIP:
        if re.search(pat, t, re.I): c, b = c1, b1; break
    if re.search(r'swim|bikini', t, re.I):
        if re.search(r'swimsuit|swim (shorts|trunks)|rash|upf', t, re.I): c, b = 'Mallas', ('Malla' if re.search('swimsuit', t, re.I) else 'Short de Baño')
    if not c: inf['sin tipo'] += 1; continue
    n = re.search(r'(\d+)-pack', t, re.I); np = re.search(r'(\d)-piece', t, re.I)
    if c == 'Sets 2 Piezas': b = f'Set {np.group(1) if np else 2} Piezas'
    elif n: b = f'Pack {n.group(1)} {PLUR.get(b, b)}'
    if c == 'Bodies' and n: c = 'Packs de Bodies'
    ex = []
    if c == 'Sets 2 Piezas':
        for pat, es in [(r'blouse and leggings', 'Blusa y Calza'), (r'shirt and bow', 'Camisa y Moñito'), (r'hoodie and jog', 'Buzo Canguro y Jogging'), (r'sweatshirt and jog', 'Buzo y Jogging'), (r'sweatshirt and legg', 'Buzo y Calza'), (r'bodysuit and legg', 'Body y Calza'), (r'overall dress', 'Jardinero y Remera'), (r'sweatsuit', 'Buzo y Jogging'), (r'dressy', 'de Vestir')]:
            if re.search(pat, t, re.I): ex.append(es); break
    for pat, es in [(r'corduroy', 'de Corderoy'), (r'denim', 'de Jean'), (r'flannel', 'de Franela'), (r'linen', 'de Lino'), (r'muslin', 'de Muselina'), (r'pointelle', 'Calado'), (r'ribbed|rib-knit', 'Morley'), (r'flared', 'Oxford'), (r'tulle', 'de Tul'), (r'sequin', 'de Lentejuelas'), (r'long-sleeved', 'Manga Larga'), (r'ruffle', 'con Volados'), (r'henley', 'con Botones'), (r'cargo', 'Cargo'), (r'zip', 'con Cierre')]:
        if re.search(pat, t, re.I) and len(ex) < 2: ex.append(es)
    mot = next((es for en, es in MOT if en in (sw + ' ' + t).lower()), ''); col = next((es for en, es in H['COLOR'] if en in sw.split('/')[0].lower()), '')
    if col == 'Jean' and ('de Jean' in ex or b == 'Jean'): col = ''
    nom = ' '.join(x for x in [b] + ex + [mot, col] if x)
    if b.split()[0] in ('Remera', 'Camisa', 'Calza', 'Campera', 'Malla', 'Pollera', 'Musculosa'): nom = nom.replace('Calado', 'Calada')
    for a_, f_ in [('Blanco', 'Blanca'), ('Negro', 'Negra'), ('Rojo', 'Roja'), ('Amarillo', 'Amarilla')]:
        if b in ('Remera', 'Camisa', 'Calza', 'Campera', 'Malla', 'Pollera', 'Musculosa'): nom = nom.replace(a_, f_)
    seen[nom] += 1
    if seen[nom] > 1: nom += f' (modelo {seen[nom]})'
    gen = 'Nena' if ('girl' in cat or c == 'Vestidos') else ('Nene' if re.match('boys|olderboys', cat) else 'Unisex')
    eds = sorted({H['edad'](z) for z in tal}, key=['Bebés', 'Niños', 'Grandes'].index)
    r = poner(dict(code=code, cat=c, gen=gen, nombre=nom, usd=f'{red:g}', talles='|'.join(tal), img=f'https://image.hm.com/assets/hm/{img[:2]}/{img[2:4]}/{img}.jpg', marca='hm', grupo='h', edad='|'.join(eds), pdp=f'/en_us/productpage.{code}.html', orig=f'{w0:g}', off=str(round(100 * (1 - red / w0))), en=t + ' - ' + sw), inf)
    if r: out.append(r)
print('H&M', len(out), dict(inf), dict(collections.Counter(r['cat'] for r in out)))
cols = ['code', 'cat', 'gen', 'nombre', 'usd', 'talles', 'img', 'fijo', 'marca', 'grupo', 'edad', 'pdp', 'orig', 'off', 'en', 'costo']
w = csv.DictWriter(open(os.path.join(T, 'ene_hm.tsv'), 'w', encoding='utf-8', newline=''), cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(out)
