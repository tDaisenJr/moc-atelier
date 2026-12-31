import json,runpy,os
from PIL import Image
B=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';D=runpy.run_path(B+'designs.py')['D'];M=runpy.run_path(B+'mock.py');G=M['G'];geo=M['geo']
KAP={'logo':dict(n='Zeichen',t='Zehn Logos und Marken: vom kleinen Siegel bis zum Rückenbogen.'),'rider':dict(n='Reiter und Meer',t='Eure rote Tusche, weitererzählt. Eine Farbe, rauer Strich, leere Gesichter.'),'plate':dict(n='Porzellan',t='Zehn Teller für den Rücken. Feine Linien, eigene Tiere, eigene Ränder.'),'comic':dict(n='Der hagere Mann',t='Abenteuercomic mit eurer eigenen Figur. Trockener Titel, vollfarbig.'),'form':dict(n='Neue Formen',t='Runde zwei: Muster, Saum, Seidentuch, Karte und Etikett statt noch mehr Rückenprints.'),'noir':dict(n='Nachtspiel',t='Der Pokertisch als Serie. Schwarz bleibt offen, der Stoff ist die Nacht.')}
out=[]
for d in D:
    if not os.path.exists(B+f'out/print/{d[0]}.png'): print('fehlt',d[0]); continue
    im=Image.open(B+f'out/print/{d[0]}.png'); r=im.height/im.width; w,h,x,y=geo(d,d[3],r)
    mm=round(w/G[d[3]][2]*600/5)*5 if d[3] not in('cap','shorts','tote','scarf') else {'cap':60,'shorts':80,'tote':240,'scarf':900}[d[3]]
    out.append(dict(id=d[0],n=d[2],g=d[3],c=d[4],ink=d[5],w=round(w,4),y=round(y,4),x=round(x,4),r=round(r,4),k=d[13] if len(d)==14 else d[-1],mono=d[-1] in('logo','rider','plate') or d[-1]=='form' and d[0] not in('V07','V10'),inv=os.path.exists(B+f'out/print/{d[0]}_inv_mask.png'),full=d[0] in('V01','V02'),w0=round(min(d[6]*1.3,.64),4),t=d[11],idee=d[12],ref=d[13],mm=mm))
GG={k:dict(n=v[1],sc=v[2],x=v[3],y0=v[4],mh=v[5]) for k,v in G.items()}
R=[
dict(n='Chrome Hearts',u='https://www.chromehearts.com/',s='Glas, Düfte, Wäsche, Socken, Magazin, Läden',a='Der Onlineshop zeigt kaum Kleidung: Baccarat-Gläser, Parfum, Unterwäsche, Socken für 345 €. Dazu ein Magazin mit 14 Ausgaben. Ein Kreuz öffnet das Menü und steckt in jedem Ornament.',b='Ein Zeichen, das auf Glas, Knopf und Socke gleich gut sitzt. Dafür ist der Haubenfalke Z01 gebaut.',c='Kreuze, Banner und Lilien. Das ist deren Handschrift.'),
dict(n='HIDDEN',u='https://hiddenppf.com/',s='Startseite, Archiv, vier Produktseiten',a='Rund 50 Teile auf einer Seite, wahlweise als Raster oder Liste. Namen sagen, was drauf ist: Tiger Plate, Radar, Humvee. Baumwolle, stückgefärbt, Siebdruck. Ein Archiv aus 150 Bildern ohne Erklärung.',b='Rundes Tellerformat für den Rücken, nüchterne Namen, ein Archiv als Schaufenster.',c='Den Tiger, das kleine h und Militärgerät.'),
dict(n='One Of These Days',u='https://oneofthesedays.com/',s='Startseite, T-Shirts, Über uns',a='Projekt des Künstlers Matt McCormick. Westernbilder, aber wehmütig, mit Titeln wie „Ship of Fools“. Motive laufen auch über ganze Jacken, Hosen und Decken.',b='Der müde Cowboy statt des Helden, siehe R07. Eine Wolldecke wäre ein starkes Einzelstück.',c='Amerika-Pathos und Mustangs.'),
dict(n='Rhude',u='https://rh-ude.com/',s='Startseite, T-Shirts, Kollektion No Man’s Land',a='Die Vorherbst-Kollektion 2026 erzählt die Rallye Dakar 1991, mit Skizzen aus dem Reisetagebuch und Weinetiketten als Flächenmuster. T-Shirts meist für 245 $.',b='Eine Reise pro Kollektion und Etiketten als Grafik. Daraus kommt die Kursive Z10.',c='Rennsport-Logos und Zigarettenästhetik mit echten Marken.'),
dict(n='Denim Tears',u='https://denimtears.com/',s='Startseite, Oberteile, Geschichten',a='Ein Motiv, der Baumwollkranz, auf allem: gedruckt, geprägt, gewebt, auf Leder und Daune. Dahinter steht eine ernste Geschichte.',b='Ein Motiv in vielen Techniken durchziehen. Der Falke taugt für Druck, Stick, Prägung und Webetikett.',c='Den Kranz und die Symbolik. Die gehören zu einer anderen Geschichte.'),
dict(n='Born X Raised',u='https://www.bornxraised.com/',s='Startseite, T-Shirts, Holiday 2026',a='Schriftzug-Bögen, sogenannte Rocker, in vielen Schriften. T-Shirts meist ab 50 $, daneben Vasen des Künstlers Sayre Gomez für 1.350 $.',b='Der Bogen über den Schultern, siehe Z08. Dazu ein teures Kunststück neben günstigen Shirts.',c='Sportlizenzen und Stadtteil-Codes aus Los Angeles.'),
dict(n='Sporty & Rich',u='https://sportyandrich.com/',s='Startseite, Neuheiten',a='Derselbe Name in mehreren Schriftbildern: Bold, Serif, Signature. Viel Vereinslook, kaum Bilder.',b='Ein Name, drei feste Schriftzüge für verschiedene Zwecke: Siegel, Kursive, Stempel.',c='Wellness-Sprüche.')]
# Runde drei vorne anstellen, Tusche und Schrift gemischt; alte Bildkapitel ins Archiv
from koll_d import KD
TN={'ls':'Longsleeve','tee':'T-Shirt','teef':'T-Shirt','hood':'Hoodie','hoodf':'Hoodie','jacket':'Arbeitsjacke','shorts':'Badehose','towel':'Handtuch','tote':'Tote Bag','cap':'Cap'}
kd=[]; AB=[Image.new('L',(3200,3200),0) for _ in range(2)]
for i,(id,n,sz,ink,art,mm,g,c,idee) in enumerate(KD):
    ink={'#C23A2A':'#B8281C','#A8281C':'#B8281C','#EDE8DC':'#EFEBE1','#1A1714':'#17130F','#22304A':'#1D2A3F'}.get(ink,ink); c={'#17130F':'#141414'}.get(c,c)
    a=Image.open(B+f'out/k/{id}.png').convert('L'); g2='tote' if g=='towel' else g; _,_,sc,x,y0,mh=G[g2]; sc=.8 if g2=='tote' else sc
    w=mm/{'cap':330,'tote':400 if g=='tote' else 700}.get(g2,600)*sc; h=w*a.height/a.width; y=y0+h/2
    if g=='teef': x+=.115; y=.35
    if g=='cap': y=y0+.085
    t=a.copy(); t.thumbnail((632,632),Image.LANCZOS); q=i%25; AB[i//25].paste(t,(q%5*640+(640-t.width)//2,q//5*640+(640-t.height)//2))
    kd.append(dict(id=id,n=n,g=g2,teil=TN[g],c=c,ink=ink,w=round(w,4),y=round(y,4),x=round(x,4),r=round(a.height/a.width,4),k='koll',mono=True,t='Stick' if art=='stick' else 'Siebdruck, 1 Farbe',idee=idee,ref='Rückgrat T05, Dreiteiler T01, M.O.C. T03',mm=mm,inv=False,full=False,w0=round(min(w/sc,.64),4),b=4+i//25,q=q,arc=False))
for b,x in enumerate(AB):
    x=x.crop((0,0,3200,3200)); z=Image.new('RGBA',x.size,(0,0,0,255)); z.putalpha(x.point(lambda v:v//17*17)); z.quantize(16,method=2).save(B+f'site/bogen/a{4+b}.png',optimize=True)
KAP={'koll':dict(n='Rückgrat',t='Kollektion aus 30 Teilen, nur Schrift, klein gesetzt.'),'spot':dict(n='Tusche',t='Rauer Tuschestrich, eine Farbe, ein trockener Satz. Die Linie eurer sechs Favoriten.'),'typo':dict(n='Schrift',t='Nur Schrift: Fraktur, Hausschrift, Schreibmaschine, Schablone.'),**KAP}
for o in out: o['arc']=o['k'] in('plate','comic','noir')
r3=json.load(open(B+'runde3.json')); a=[o for o in r3 if o['k']=='spot']; b=[o for o in r3 if o['k']=='typo']; mix=[]
while a or b: mix+=a[:3]+b[:2]; a=a[3:]; b=b[2:]
out=kd+mix+out; FAV=['R01','R03','Z08','Z10','R04','R05']
json.dump(out,open(B+'designs.json','w'),ensure_ascii=False,indent=1)
open(B+'site/daten.js','w').write('const MOC='+json.dumps(dict(FAV=FAV,T=[d[0] for d in D if os.path.exists(B+f'site/getragen/{d[0]}.jpg')],D=out,G=GG,B=R,KAP=KAP),ensure_ascii=False,indent=0)+';')
print(len(out),{o['k'] for o in out})
