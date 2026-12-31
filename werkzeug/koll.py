# setzt Motive so auf ein Foto, dass sie im Stoff sitzen: Falten, Licht, Webstruktur
import os,sys,json,numpy as np,cv2
from PIL import Image
B=os.path.dirname(os.path.abspath(__file__))+'/'
def hx(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],'float32')/255
def foto(n):
    a=np.asarray(Image.open(B+f'kfoto/{n}.png' if os.path.exists(B+f'kfoto/{n}.png') else B+f'../quelle/kollektion/{n}.jpg').convert('RGB').resize((2400,3200),Image.LANCZOS)).astype('float32')/255; return a
def setz(a,m,cx,cy,w,ink,art='druck',rot=0,seed=3):
    'a: Foto 0..1, m: Maske, cx cy w: Anteile der Bildbreite/-höhe'
    H,W=a.shape[:2]; r=np.random.default_rng(seed); pw=int(w*W); q=m.convert('L').resize((pw,max(1,int(pw*m.height/m.width))),Image.LANCZOS)
    if rot: q=q.rotate(rot,expand=True,resample=Image.BICUBIC)
    M=Image.new('L',(W,H),0); M.paste(q,(int(cx*W-q.width/2),int(cy*H-q.height/2))); M=np.asarray(M).astype('float32')/255
    L=a@np.array([.3,.59,.11],'float32'); s=cv2.GaussianBlur(L,(0,0),14); gx=cv2.Sobel(s,cv2.CV_32F,1,0,ksize=5); gy=cv2.Sobel(s,cv2.CV_32F,0,1,ksize=5); sc=max(.12,float(np.median(L[M>.5])))
    k=5.0/sc*.6; X,Y=np.meshgrid(np.arange(W,dtype='float32'),np.arange(H,dtype='float32')); M=cv2.remap(M,X+np.clip(gx*k,-10,10),Y+np.clip(gy*k,-10,10),cv2.INTER_LINEAR)
    lo=cv2.GaussianBlur(L,(0,0),3); hf=(L-lo); hf/=hf[M>.3].std()+1e-6; ref=float(np.percentile(lo[M>.3],70)); sh=np.clip(lo/ref,.25,1.25)
    I=hx(ink); dark=ref<.35
    if art=='druck':
        g=cv2.GaussianBlur(r.normal(size=(H//2+1,W//2+1)).astype('float32'),(0,0),1.1); g=cv2.resize(g,(W,H)); g/=g.std(); wo=cv2.GaussianBlur(r.normal(size=(H//30+2,W//30+2)).astype('float32'),(0,0),1.6); wo=cv2.resize(wo,(W,H),interpolation=cv2.INTER_CUBIC); wo/=wo.std()
        # Rand läuft minimal in die Fasern, Farbe liegt auf den Garnen und fehlt in den Tälern
        hf=np.clip(hf,-3,3); q0=cv2.GaussianBlur(M,(0,0),1.5); M=np.clip((q0-.5+(hf*.03+g*.03)*(q0>.03))*2.8+.5,0,1)*(q0>.03); al=M*np.clip(.90+hf*(.055 if not dark else .05)+g*.035-np.clip(wo-1.2,0,1)*.13,.45,.97)
        shade=sh**(.95 if not dark else .55); col=I*shade[...,None]*(1+hf[...,None]*(.028 if not dark else .035)); 
        if dark: col=col*.9+.0
        out=a*(1-al[...,None])+col*al[...,None]
    else:
        # Stick: Fadenrichtung, gewölbte Kante, kleiner Schatten
        M=np.clip((cv2.GaussianBlur(M,(0,0),1.1)-.5)*4+.5,0,1); d=cv2.GaussianBlur(M,(0,0),3.6); ex=cv2.Sobel(d,cv2.CV_32F,1,0,ksize=3); ey=cv2.Sobel(d,cv2.CV_32F,0,1,ksize=3)
        th=.5+.5*np.sin((X*.35+Y)*2*np.pi/7+cv2.resize(cv2.GaussianBlur(r.normal(size=(H//8+1,W//8+1)).astype('float32'),(0,0),1),(W,H))*1.6); lit=1+(ex+ey)*.55+(th-.5)*.24
        s2=cv2.GaussianBlur(np.roll(np.roll(M,4,0),3,1),(0,0),3)*(1-M)*.36; out=a*(1-s2[...,None]); col=(I*(sh**.7*lit)[...,None]+np.clip((th-.45)*.10+(ex+ey)*.12,-.05,.15)[...,None]*sh[...,None])*.97; out=out*(1-M[...,None])+col*M[...,None]
    return out.clip(0,1)
# Szene: x-Mitte, Oberkante Druck, Bildbreite je mm, Drehung, zweiter Ausschnitt (x,y,Breite)
SZ={12:(.503,.285,.00099,0),13:(.497,.43,.00097,0),14:(.497,.35,.0008,0),15:(.285,.60,.00125,-8),8:(.495,.37,.0017,0),9:(.503,.42,.0030,0),10:(.513,.35,.00095,0),11:(.60,.40,.00092,0),4:(.517,.30,.00108,0),5:(.52,.535,.0010,0),6:(.507,.57,.00145,0),7:(.508,.215,.00100,0),0:(.522,.335,.00081,0),1:(.528,.335,.000875,0),2:(.505,.17,.00095,0),3:(.524,.475,.00097,0)}
def ton(a,wand=False):
    'ruhige Farbabstimmung: Grünstich der Wand raus, Sättigung etwas runter'
    h=cv2.cvtColor(a,cv2.COLOR_RGB2HLS); H,L,S=h[...,0],h[...,1],h[...,2]; g=np.exp(-((H-(125 if wand else 95))/(68 if wand else 38))**4)*(1 if wand else .0); y=(L*.985)[...,None]*np.array([1.0,.985,.955],'float32'); g=(g*(S>.03))[...,None]
    g=cv2.GaussianBlur(g.astype('float32'),(0,0),2)[...,None]; a=a*(1-g)+y*g; m=a.mean(2,keepdims=True); return (m+(a-m)*.86).clip(0,1).astype('float32')
def bau(d,crop=None):
    id,name,sz,ink,art,mm,*_=d; a=ton(foto(sz),sz in WAND); m=Image.open(B+f'out/k/{id}.png'); cx,y0,s,rot=SZ[sz][:4]; w=mm*s; h=w*m.height/m.width*a.shape[1]/a.shape[0]
    dx,dy=OFF.get(id,(0,0)); r=setz(a,m,cx+dx,y0+dy+h/2,w,ink,art,rot,seed=int(id[1:])); im=Image.fromarray((r*255).astype('uint8'))
    if id in CR: x,y,b=CR[id]; W,H=im.size; im=im.crop((int((x-b/2)*W),int((y-b/2)*H),int((x+b/2)*W),int((y+b/2)*H)))
    return im.resize((1200,1600),Image.LANCZOS)
WAND=(0,3,6)
OFF={}
# Nahaufnahmen: Mitte x, y, Ausschnittgröße
CR={'K19':(.503,.49,.66),'K30':(.497,.48,.6),'K24':(.495,.49,.62),'K28':(.503,.47,.66),'K26':(.513,.44,.58),'K03':(.55,.46,.56),'K21':(.517,.46,.66),'K25':(.52,.66,.62),'K20':(.507,.69,.6),'K29':(.508,.36,.68),'K16':(.522,.47,.6),'K17':(.53,.56,.62),'K22':(.505,.36,.66),'K23':(.53,.46,.6)}
if __name__=='__main__':
    from koll_d import KD
    os.makedirs(B+'site/koll',exist_ok=True)
    for d in KD:
        if (sys.argv[1:] and d[0] not in sys.argv[1:]) or d[2] not in SZ or False: continue
        bau(d).save(B+f'site/koll/{d[0]}.jpg',quality=86,progressive=True)
