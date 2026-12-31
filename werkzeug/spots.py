# Runde drei: Tuschezeichnungen aus den Bögen schneiden und mit echter Schrift zusammensetzen
import os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageOps,ImageFilter
from typo2 import F,N,T,trim,worn,arc,oval,star,txt,tw,fit
B=os.path.dirname(os.path.abspath(__file__))+'/'; C={}
SPALTEN={(206,0):(.42,2/3)} # Zeichnungen, die über ihre Zelle hinausragen
def sheet(s):
    if s in C: return C[s]
    a=np.asarray(Image.open(B+f'raw/{s}.png' if os.path.exists(B+f'raw/{s}.png') else B+f'../quelle/{s}.png').convert('RGB'),float); d=255-a.min(2); d=d/np.percentile(d[d>90],80)
    m=np.clip((d-.40)*4+.5,0,1).astype('float32'); H,W=m.shape; b=(m>.5).astype('uint8')
    n,lab,st,ce=cv2.connectedComponentsWithStats(b); k=np.zeros(n,int)-1
    for i in range(1,n):
        if st[i,4]<60 or st[i,2]>W*.6: continue
        r=int(ce[i][1]>H/2); u,v=SPALTEN.get((s,r),(1/3,2/3)); k[i]=r*3+int(ce[i][0]/W>u)+int(ce[i][0]/W>v)
    def rein(q):
        z=np.where(k[lab]==q,m,0); y=cv2.resize((z>.4).astype('uint8'),(W//8,H//8),interpolation=cv2.INTER_NEAREST); y=cv2.resize((cv2.GaussianBlur(z,(0,0),3)>.12).astype('uint8'),(W//8,H//8),interpolation=cv2.INTER_NEAREST); e=cv2.dilate(y,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19))); nn,l2,s2,_=cv2.connectedComponentsWithStats(e); g=np.isin(l2,[i for i in range(1,nn) if s2[i,4]>.12*s2[1:,4].max()]).astype('uint8'); return z*(cv2.resize(g,(W,H),interpolation=cv2.INTER_NEAREST)>0)
    C[s]=[trim(Image.fromarray((rein(q)*255).astype('uint8'))) for q in range(6)]; return C[s]
def spot(s,i,t=0,h=1300):
    a=sheet(s)[i]; q=h/max(a.size); a=a.resize((int(a.width*q),int(a.height*q)),Image.LANCZOS)
    if t: x=cv2.dilate(np.asarray(a),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(t,t))); x=cv2.GaussianBlur(x,(0,0),1.6).astype(float)/255; a=Image.fromarray((np.clip((x-.5)*5+.5,0,1)*255).astype('uint8'))
    return a
def put(im,a,x,y): im.paste(255,(int(x-a.width/2),int(y-a.height/2)),a)
def label(t,n,w,k=0,mx=150):
    f=fit(n,t,w,k); f=F(n,min(mx,f.size)); im,d=N(int(tw(t,f,k)+80),int(f.size*2)); txt(d,im.width/2,f.size*1.35,t,f,k); return worn(trim(im,30))
def stack(P,g):
    w=max(p.width for p in P); im=Image.new('L',(w,sum(p.height for p in P)+sum(g[:len(P)-1])),0); y=0
    for p,q in zip(P,list(g)+[0]): im.paste(p,((w-p.width)//2,y)); y+=p.height+q
    return im
def make(kind,src,text='',t=5,**o):
    t=o.get("t",t); H0=o.get("h"); A=[spot(*s[:2],t,**({'h':s[2]} if len(s)>2 else {"h":H0} if H0 else {})) for s in src]; a=A[0]
    if kind=='solo': return a
    if kind in('cap','felli','uni'):
        n={'cap':'arx','felli':'felli','uni':'uni'}[kind]; L=text.split('|'); mx={'cap':104,'felli':168,'uni':250}[kind]*(1 if len(L)==1 else .9)
        return stack([a]+[label(x,n,1700,8 if n=='arx' else 0,mx) for x in L],[70]+[34]*len(L))
    if kind=='oval':
        w,h=a.width*1.5,a.height*1.42; im,d=N(int(w+80),int(h+80)); oval(d,(40,40,40+w,40+h),17,o.get('a0',4),o.get('a1',352)); put(im,a,im.width/2+o.get('dx',0),im.height/2+o.get('dy',0)); im=worn(im,holes=.7)
        return im if not text else stack([im,label(text,'arx',w*.8,8,100)],[60])
    if kind=='arch':
        r=max(a.width*.72,760)+190; im,d=N(int(r*2+500),int(r*2+500)); cx=im.width/2; cy=r+250; arc(im,text,F('uni',o.get('fs',215)),cx,cy,r,-90,6); im=worn(im); put(im,a,cx,cy-r*.36+a.height*.5-o.get('up',0)); return trim(im)
    if kind=='mirror':
        g=o.get('g',-20); im,d=N(a.width*2+g,a.height); im.paste(255,(0,0),a); im.paste(255,(a.width+g,0),ImageOps.mirror(a))
        if o.get('ov'): w,h=im.width*1.28,im.height*1.6; q,d=N(int(w+60),int(h+60)); oval(d,(30,30,30+w,30+h),17); q=worn(q,holes=.7); put(q,im,q.width/2,q.height/2); im=q
        return im if not text else stack([im,label(text,'arx',im.width*.7,8,o.get('mx',100))],[60])
    if kind=='row':
        g=o.get('g',90); h=max(x.height for x in A); im,d=N(sum(x.width for x in A)+g*(len(A)-1),h); x0=0
        for x in A: im.paste(255,(x0,h-x.height),x); x0+=x.width+g
        return im if not text else stack([im,label(text,o.get('n','arx'),im.width*.6,8 if o.get('n','arx')=='arx' else 0,o.get('mx',110))],[80])
    if kind=='grid':
        c=o['c']; z=o.get('z',720); R=-(-len(A)//c); im,d=N(c*z,R*z)
        for i,x in enumerate(A): put(im,x,(i%c+.5)*z,(i//c+.5)*z)
        return im if not text else stack([im,label(text,o.get('n','arx'),c*z*.7,8,o.get('mx',110))],[60])
    if kind=='side':
        L=[label(x,o.get('n','felli'),1500,0,o.get('mx',210)) for x in text.split('|')]; w=max(l.width for l in L); hh=sum(l.height+44 for l in L); im,d=N(a.width+130+w,max(a.height,hh)); im.paste(255,(0,(im.height-a.height)//2),a); y=(im.height-hh)//2
        for l in L: im.paste(255,(a.width+130,y),l); y+=l.height+44
        return im
