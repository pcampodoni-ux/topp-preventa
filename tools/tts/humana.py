import subprocess,sys,os,traceback
os.makedirs('out',exist_ok=True)
L={'h1':"¡Ay, qué lindo es verlos estrenar ropa nueva!",
'h2':"Con diseños hermosos, y de muy buena calidad. Cárters, Gap, Óshkosh, y Eich and Em.",
'h3':"¡Y a un precio buenísimo! Remeras a veintidós mil novecientos. Vestidos a treinta y cuatro mil novecientos. Conjuntos a cuarenta y cuatro mil novecientos.",
'h4':"Para que jueguen, y disfruten tranquilos.",
'h5':"Total... después va todo al lavarropas.",
'h6':"Elegí los que más te gusten, y reservalos con diez mil pesos cada uno.",
'h7':"¡Hoy es el último día! Hasta las diez de la noche, en top, punto, uáusik, punto com."}
E={**L,'h2':"Con diseños hermosos, y de muy buena calidad: Carter's, GAP, OshKosh, y H&M.",'h7':"¡Hoy es el último día! Hasta las diez de la noche, en topp punto wowcyk punto com."}
for n,v in dict(ava='en-US-AvaMultilingualNeural',emma='en-US-EmmaMultilingualNeural',thalita='pt-BR-ThalitaMultilingualNeural').items():
    for k,t in E.items():
        r=subprocess.run(['edge-tts','--voice',v,'--rate=+4%','--text',t,'--write-media',f'out/{n}_{k}.mp3']);print(n,k,r.returncode,flush=True)
