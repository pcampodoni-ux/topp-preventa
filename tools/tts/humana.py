import subprocess,os
os.makedirs('out',exist_ok=True)
L={'1':"¡Ay, qué lindo es verlos estrenar ropa nueva!",'2':"Con diseños hermosos, y de muy buena calidad.",'3':"Cárters, Gap, Óshcosh, y Eich an Em.",'4':"¡Y a un precio buenísimo!",'5':"Remeras a veintidós mil novecientos.",'6':"Vestidos a treinta y cuatro mil novecientos.",'7':"Conjuntos a cuarenta y cuatro mil novecientos.",'8':"Para que jueguen, y disfruten tranquilos.",'9':"Total, después va todo al lavarropas.",'10':"Elegí los que más te gusten, y reservalos con diez mil pesos cada uno.",'11':"¡Hoy es el último día!",'12':"Hasta las diez de la noche."}
RT={'1':('+0%','+6Hz'),'4':('+4%','+8Hz'),'11':('+4%','+8Hz'),'9':('-4%','-3Hz'),'8':('-4%','+0Hz')}
for n,v in dict(elena='es-AR-ElenaNeural',tomas='es-AR-TomasNeural').items():
    for k,t in L.items():
        r,p=RT.get(k,('-1%','+0Hz'))
        subprocess.run(['edge-tts','--voice',v,f'--rate={r}',f'--pitch={p}','--text',t,'--write-media',f'out/{n}_{k}.mp3'],check=True)
