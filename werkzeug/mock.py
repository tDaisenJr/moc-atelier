import os,json,runpy,sys,numpy as np,cv2
from PIL import Image
B=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';D=runpy.run_path(B+'designs.py')['D'];S=B+'site/'
# raw, Name, Torso-Breite im Bild, x, Oberkante Druck, max. Höhe
G={'tee':(48,'T-Shirt Rücken',.5,.5,.19,.55),'teef':(47,'T-Shirt vorne',.5,.5,.24,.46),'ls':(49,'Longsleeve Rücken',.54,.5,.18,.54),'hood':(50,'Hoodie Rücken',.5,.5,.36,.42),'hoodf':(51,'Hoodie vorne',.5,.5,.38,.24),'jacket':(55,'Arbeitsjacke Rücken',.5,.5,.24,.46),'shorts':(53,'Badehose',.5,.30,.5,.3),'cap':(52,'Cap',.5,.5,.3,.3),'tote':(54,'Tote Bag',.6,.5,.42,.42),'scarf':(90,'Seidentuch',.93,.5,.06,.88)}
if os.path.exists(B+'garm.json'):
    for k,v in json.load(open(B+'garm.json')).items(): G[k]=G[k][:2]+tuple(v)
# feste Plätze für Runde zwei: Breite, Höhe, x, y
OV={'V01':lambda r:(1.0,1.0,.5,.5),'V02':lambda r:(.90,.90*r,.5,.5),'V03':lambda r:(.70/r,.70,.5,.53),'V04':lambda r:(.50,.50*r,.5,.925-.25*r)}
def prep(k):
    r=G[k][0]; p=B+f'raw/{r}.png'
    if not os.path.exists(p): return None
    a=np.asarray(Image.open(p).convert('RGB')).astype('float32')/255; l=a.mean(2); H,W=l.shape
    if os.path.exists(B+f'raw/{r}.keep'): pass
    m=(l>.22).astype('uint8'); f=np.zeros((H+2,W+2),'uint8'); inv=(1-m); 
    n,lab,st,_=cv2.connectedComponentsWithStats(m); 
    big=[i for i in range(1,n) if st[i,4]>.004*H*W]; m=np.isin(lab,big).astype('uint8')
    c,_=cv2.findContours(m,cv2.RETR_CCOMP if k=='tote' else cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    if k!='tote': m=cv2.drawContours(np.zeros_like(m),c,-1,1,-1)
    m=(cv2.GaussianBlur(m.astype('float32'),(0,0),4)>.5).astype('uint8'); m=cv2.erode(m,np.ones((3,3),'uint8')); al=cv2.GaussianBlur(m.astype('float32'),(0,0),1.1)
    ys,xs=np.where(m>0); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); s=1200*.93/max(x1-x0,y1-y0)
    M=np.float32([[s,0,600-s*(x0+x1)/2],[0,s,600-s*(y0+y1)/2]]); al=cv2.warpAffine(al,M,(1200,1200),flags=cv2.INTER_CUBIC).clip(0,1)
    l=cv2.warpAffine(np.where(m>0,l,np.median(l[m>0])),M,(1200,1200),flags=cv2.INTER_CUBIC,borderValue=1)
    ref=np.percentile(l[al>.9],72); sh=np.clip(l/ref,.5,1)**1.35; loc=cv2.GaussianBlur(l,(0,0),28); hi=np.clip((l-loc)*3.2+np.clip(l/ref-.93,0,1)*1.1,0,.55)
    return al,sh,hi
def rgb(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],'float32')/255
def lum(h): return float((rgb(h)*[.3,.59,.11]).sum())
def geo(d,k,r,same=True):
    _,_,sc,x,y0,mh=G[k]; w=min(d[6]*1.3,.64)*sc if k not in('cap','shorts','tote') else d[6]*sc/.5
    h=w*r
    if h>mh: h=mh; w=h/r
    y=y0+h/2; dx=0
    if d[0] in OV and k==d[3]: return OV[d[0]](r)
    if d[0] in('Z01','Z03') and k=='teef': y=.33; dx=.115
    return w,h,x+dx,y
def comp(d,p,k,bg=(236,234,229)):
    al,sh,hi=p; base=np.ones((1200,1200,3),'float32')*rgb(d[4]); im=Image.open(B+f'out/print/{d[0]}.png'); w,h,x,y=geo(d,k,im.height/im.width)
    im=im.resize((max(1,int(w*1200)),max(1,int(h*1200))),Image.LANCZOS); o=Image.new('RGBA',(1200,1200),(0,0,0,0)); o.paste(im,(int(x*1200-im.width/2),int(y*1200-im.height/2)))
    o=np.asarray(o).astype('float32')/255; a=o[...,3:]*.96; base=base*(1-a)+o[...,:3]*a
    base*=sh[...,None]; q=.5 if lum(d[4])<.35 else .12; base=base*(1-hi[...,None]*q)+hi[...,None]*q
    bgc=np.ones_like(base)*np.array(bg,'float32')/255; s=cv2.GaussianBlur(np.roll(al,14,0),(0,0),16)[...,None]*.16; bgc*=1-s
    return Image.fromarray(((base*al[...,None]+bgc*(1-al[...,None])).clip(0,1)*255).astype('uint8'))
if __name__=='__main__':
    for q in('mock','teil','art'): os.makedirs(S+q,exist_ok=True)
    P={}
    for k in G:
        P[k]=prep(k)
        if P[k]:
            al,sh,hi=P[k]
            def sv(rgbv,a,n): Image.fromarray(np.dstack([np.full((1200,1200,3),255,'uint8') if rgbv is None else (rgbv*255).astype('uint8')[...,None].repeat(3,2),(a*255).astype('uint8')])).resize((900,900),Image.LANCZOS).save(S+f'teil/{k}_{n}.png',optimize=True)
            sv(None,al,'a'); sv(sh,al,'s'); sv(None,hi*al,'h')
        else: print('Teil fehlt',k)
    only=sys.argv[1:]
    for d in D:
        f=B+f'out/print/{d[0]}.png'
        if (only and d[0] not in only) or not os.path.exists(f) or P[d[3]] is None: print('-',d[0]); continue
        comp(d,P[d[3]],d[3]).resize((800,800),Image.LANCZOS).save(S+f'mock/{d[0]}.jpg',quality=86)
        im=Image.open(f); im.thumbnail((900,1100),Image.LANCZOS)
        if os.path.exists(B+f'out/print/{d[0]}_mask.png'):
            im.quantize(64,method=2).save(S+f'art/{d[0]}.png',optimize=True); q=Image.open(B+f'out/print/{d[0]}_mask.png').convert('L'); q.thumbnail((900,1100),Image.LANCZOS); m=Image.new('RGBA',q.size,(0,0,0,255)); m.putalpha(q); m.quantize(32,method=2).save(S+f'art/{d[0]}_mask.png',optimize=True)
        else: im.quantize(256,method=2).save(S+f'art/{d[0]}.png',optimize=True)
