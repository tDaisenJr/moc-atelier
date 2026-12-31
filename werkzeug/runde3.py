# baut Runde drei: Druckmotive, Mockups, Sammelbögen für die Galerie
import os,sys,json,runpy,numpy as np,cv2
from PIL import Image
B=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,B)
from typo2 import T as typo
from spots import make
from neu_t import T as TT
try: from neu_d import S as SS
except ImportError: SS=[]
M=runpy.run_path(B+'mock.py'); G=M['G']; O=B+'out/r3/'; os.makedirs(O,exist_ok=True)
MM={'tee':600,'teef':600,'ls':600,'hood':620,'hoodf':620,'jacket':600,'cap':330,'shorts':600,'tote':400}
def platz(d,r):
    'Breite in mm -> Lage im Bild (Anteile)'
    k,mm,pl=d[2],d[5],d[6]; _,_,sc,x,y0,mh=G[k]
    if k=='tote': sc=.8; 
    w=mm/MM[k]*sc; h=w*r
    mh2={'spine':.66}.get(pl,mh)
    if h>mh2: h=mh2; w=h/r
    y=y0+h/2
    if pl=='chest': x+=.115; y=.33 if k=='teef' else .36
    elif pl=='nape': y={'tee':.155,'ls':.15,'hood':.4}[k]+h/2
    elif pl=='hem': y={'tee':.90,'ls':.90,'hood':.80,'teef':.80}[k]-h/2; x=x if len(d)<11 else x+d[10]
    elif pl=='low': y=.70
    if k=='cap': y=y0+.085
    return round(w,4),round(h,4),round(x,4),round(y,4)
def alle():
    R=[]
    for d in TT: R.append((d,'typo',lambda d=d:typo(d[0])))
    for s in SS: d,spec=s; R.append((d,'spot',lambda spec=spec:make(*spec[0],**spec[1])))
    return R
if __name__=='__main__':
    P={k:M['prep'](k) for k in G}; L=alle(); only=sys.argv[1:]; data=[]; os.makedirs(B+'site/bogen',exist_ok=True); os.makedirs(B+'out/mock3',exist_ok=True)
    n=-(-len(L)//25); MB=[Image.new('RGB',(3000,3000),'#f3f3f1') for _ in range(n)]; AB=[Image.new('L',(3200,3200),0) for _ in range(n)]
    for i,(d,k,f) in enumerate(L):
        p=O+d[0]+'_mask.png'
        if not os.path.exists(p) or d[0] in only or 'alle' in only:
            a=f(); a.thumbnail((2600,3000),Image.LANCZOS); a.save(p)
        a=Image.open(p).convert('L'); r=a.height/a.width; w,h,x,y=platz(d,r)
        im=Image.new('RGBA',a.size,tuple(int(d[4][j:j+2],16) for j in(1,3,5))+(255,)); im.putalpha(a); im.save(O+d[0]+'.png')
        # gleiche Stoff-Rechnung wie mock.py, nur mit eigener Lage
        al,sh,hi=P[d[2]]; q=M['comp'].__globals__; q['geo']=lambda *_:(w,h,x,y); D=B+'out/print/'+d[0]+'.png'
        im.save(D); m=M['comp']((d[0],0,0,d[2],d[3]),P[d[2]],d[2],bg=(243,243,241)); os.replace(D,O+d[0]+'.png')
        m.resize((1000,1000),Image.LANCZOS).save(B+f'out/mock3/{d[0]}.jpg',quality=88); b,c=i//25,i%25
        MB[b].paste(m.resize((600,600),Image.LANCZOS),(c%5*600,c//5*600)); t=a.copy(); t.thumbnail((632,632),Image.LANCZOS); AB[b].paste(t,(c%5*640+(640-t.width)//2,c//5*640+(640-t.height)//2))
        sc=G[d[2]][2] if d[2]!='tote' else .8
        data.append(dict(id=d[0],n=d[1],g=d[2],c=d[3],ink=d[4],w=w,y=y,x=x,r=round(r,4),k=k,mono=True,t=d[7],idee=d[8],ref=d[9],mm=round(w/sc*MM[d[2]]/5)*5,inv=False,full=False,w0=round(min(w/sc,.64),4),neu=1,b=b,q=c))
    for b in range(n):
        MB[b].save(B+f'site/bogen/m{b}.jpg',quality=84,progressive=True); z=Image.new('RGBA',(3200,3200),(0,0,0,255)); z.putalpha(AB[b].point(lambda v:v//17*17)); z.quantize(16,method=2).save(B+f'site/bogen/a{b}.png',optimize=True)
    json.dump(data,open(B+'runde3.json','w'),ensure_ascii=False); print(len(data))
