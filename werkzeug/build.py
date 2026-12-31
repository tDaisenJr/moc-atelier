import sys,os,math,json,runpy
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import cv2
B=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';D=runpy.run_path(B+'designs.py')['D']
FN={'pirata':'pirata-one-latin-400-normal','archivo':'archivo-black-latin-400-normal','rye':'rye-latin-400-normal','bodoni':'bodoni-moda-latin-700-italic','anton':'anton-latin-400-normal','frak':'unifrakturcook-latin-700-normal','play':'playfair-display-latin-700-italic'}
def font(k,s): return ImageFont.truetype(B+'fonts/'+FN[k]+'.ttf',s)
rng=np.random.default_rng(454)
def rough(a,amt=.35,blur=2.2,scale=3):
    a=a.filter(ImageFilter.GaussianBlur(blur)); x=np.asarray(a,float)/255
    h,w=x.shape; n=rng.normal(size=(h//scale+1,w//scale+1)); n=cv2.resize(cv2.GaussianBlur(n,(0,0),1.3),(w,h)); n/=n.std()
    s=cv2.resize(cv2.GaussianBlur(rng.normal(size=(h//2+1,w//12+1)),(0,0),1),(w,h)); s/=s.std()
    y=x-.5-n*amt*.22-(s>2.1)*.6*amt/.35*(amt>.2)
    return Image.fromarray((np.clip(y*9+.5,0,1)*255).astype('uint8'))
def glyphrun(img,text,f,cx,cy,r,mid,track=0,inside=False):
    # mid: degrees, -90 = top. inside -> text reads along the bottom
    ws=[f.getlength(c)+track for c in text]; tot=sum(ws); s=-tot/2
    asc,desc=f.getmetrics()
    for c,wd in zip(text,ws):
        t=(s+wd/2)/r; s+=wd
        a=math.radians(mid)+(t if not inside else -t)
        g=Image.new('L',(int(wd+f.size*2),int(f.size*3)),0); ImageDraw.Draw(g).text((g.width/2,g.height/2),c,font=f,fill=255,anchor='ms')
        rot=-(math.degrees(a)+90) if not inside else -(math.degrees(a)-90)
        g=g.rotate(rot,resample=Image.BICUBIC)
        x,y=cx+r*math.cos(a),cy+r*math.sin(a)
        img.paste(255,(int(x-g.width/2),int(y-g.height/2)),g)
def trim(a,p=6):
    bb=a.point(lambda v:255 if v>40 else 0).getbbox(); return a.crop((max(0,bb[0]-p),max(0,bb[1]-p),bb[2]+p,bb[3]+p))
def mono(i):
    im=Image.open(B+f'raw/{i}.png').convert('RGB'); a=np.asarray(im,float)
    d=255-a.min(2); hi=np.percentile(d,99); d=d/hi
    d=cv2.resize(d,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    m=np.clip((d-.42)*5+.5,0,1); b=(m>.5).astype('uint8')
    n,lab,st,_=cv2.connectedComponentsWithStats(b)
    H,W=b.shape; keep=np.ones(n,bool)
    for k in range(1,n):
        x,y,w,h,ar=st[k]
        if ar<40 or (x<=2 or y<=2 or x+w>=W-2 or y+h>=H-2) and ar<.02*H*W: keep[k]=False
    m*=np.where(cv2.dilate((keep[lab]&(lab>0)).astype('uint8'),np.ones((5,5)))>0,1,0)
    return trim(Image.fromarray((m*255).astype('uint8')))
def line(text,k,w,track=0,rg=.25):
    s=200; f=font(k,s); L=f.getlength(text)+track*len(text); s=int(s*w/L*.98); f=font(k,s)
    im=Image.new('L',(int(w*1.1),int(s*1.8)),0); d=ImageDraw.Draw(im); x=w*.05
    for c in text: d.text((x,s*1.3),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+track*s/200
    return trim(rough(im,rg,1.4))
def stack(parts,gap):
    w=max(p.width for p in parts); h=sum(p.height for p in parts)+gap*(len(parts)-1); o=Image.new('L',(w,h),0); y=0
    for p in parts: o.paste(p,((w-p.width)//2,y)); y+=p.height+gap
    return o
def typo(z):
    if z=='Z08':
        im=Image.new('L',(2000,1500),0); f=font('frak',300); glyphrun(im,'Men of Culture',f,1000,1500,1080,-90,6)
        f=font('frak',150); glyphrun(im,'Offshore',f,1000,1500,860,-90,10)
        d=ImageDraw.Draw(im)
        for s in(-1,1):
            x=1000+s*430;y=790;d.polygon([(x,y-46),(x+15,y-15),(x+46,y),(x+15,y+15),(x,y+46),(x-15,y+15),(x-46,y),(x-15,y-15)],fill=255)
        return trim(rough(im,.4,1.8,4))
    if z=='Z09':
        im=Image.new('L',(1500,1500),0); d=ImageDraw.Draw(im); d.rectangle((60,60,1440,1440),outline=255,width=26); d.rectangle((110,110,1390,1390),outline=255,width=8)
        d.text((750,250),'MEN OF CULTURE',font=font('anton',190),fill=255,anchor='mm'); d.line((110,390,1390,390),fill=255,width=10)
        d.text((750,790),'454',font=font('anton',760),fill=255,anchor='mm'); d.line((110,1190,1390,1190),fill=255,width=10)
        d.text((750,1290),'OFFSHORE / HANDLE DRY',font=font('anton',118),fill=255,anchor='mm')
        for x in (520,750,985): d.rectangle((x-11,440,x+11,1140),fill=0)
        return trim(rough(im,.62,2,5))
    im=Image.new('L',(1800,1300),0); d=ImageDraw.Draw(im)
    for k in range(3):
        o=k*9; d.arc((60+o,60-o//2,1740-o,1240+o//2),12*k,342+6*k,fill=255,width=15)
    d.text((880,500),'Men of',font=font('play',330),fill=255,anchor='mm'); d.text((930,790),'Culture',font=font('play',380),fill=255,anchor='mm')
    d.text((900,1050),'société offshore, no. 454',font=font('play',82),fill=255,anchor='mm')
    return trim(rough(im,.42,1.6,4))
def panel(i):
    im=Image.open(B+f'raw/{i}.png').convert('RGB'); 
    a=np.asarray(im,float); # trim plain margins
    g=np.abs(a-np.median(a[:4].reshape(-1,3),0)).max(2)
    if (a[:6].std((0,1)).max()<9): 
        ys,xs=np.where(g>30); im=im.crop((xs.min()+4,ys.min()+4,xs.max()-4,ys.max()-4)) if len(xs) else im
    w,h=im.size; im=im.resize((1300,int(h*1300/w)),Image.LANCZOS); m=Image.new('L',im.size,0)
    ImageDraw.Draw(m).rounded_rectangle((3,3,im.width-4,im.height-4),44,fill=255); return im,rough(m,.12,1.5)
def noir(i):
    im=Image.open(B+f'raw/{i}.png').convert('RGB'); w,h=im.size; im=im.resize((1300,int(h*1300/w)),Image.LANCZOS)
    a=np.asarray(im,float)/255; l=cv2.GaussianBlur(a.max(2).astype('float32'),(0,0),1.2); al=np.clip((l-.07)*4.5,0,1)
    H,W=l.shape; yy,xx=np.mgrid[0:H,0:W]; e=np.minimum.reduce([xx,yy,W-1-xx,H-1-yy])/60; al*=np.clip(e,0,1)
    return im,Image.fromarray((al*255).astype('uint8'))
def rgb(h): return tuple(int(h[k:k+2],16) for k in(1,3,5))
def art(d):
    id,raw,name,ga,sh,ink,w,y,top,bot,fk,*_,ch=d
    if ch in('comic','noir'):
        im,al=(panel if ch=='comic' else noir)(raw)
        if ch=='noir':
            z=np.asarray(al)>70; ys=np.where(z.mean(1)>.012)[0]; xs=np.where(z.mean(0)>.012)[0]; bx=(max(0,xs[0]-20),max(0,ys[0]-20),min(1300,xs[-1]+20),min(im.height,ys[-1]+20)); im=im.crop(bx);al=al.crop(bx); q=1300/im.width; im=im.resize((1300,int(im.height*q)),Image.LANCZOS); al=al.resize(im.size,Image.LANCZOS)
        cap=line(bot,fk,1300*(1 if fk=='archivo' and len(bot)>14 else .62),rg=.2)
        if cap.height>150: cap=cap.resize((int(cap.width*150/cap.height),150))
        gap=46; o=Image.new('RGBA',(1300,im.height+gap+cap.height),(0,0,0,0)); im.putalpha(al); o.paste(im,(0,0))
        c=Image.new('RGBA',cap.size,rgb(ink)+(255,)); c.putalpha(cap); o.paste(c,((1300-cap.width)//2,im.height+gap)); return o,None
    a=typo(id) if raw is None else mono(raw)
    if id=='Z01':
        s=1000; a=a.resize((s,int(a.height*s/a.width)),Image.LANCZOS); im=Image.new('L',(1700,1700),0); im.paste(a,(850-s//2,850-a.height//2))
        t=Image.new('L',im.size,0); glyphrun(t,top,font(fk,205),850,850,560,-90,14); glyphrun(t,bot,font(fk,205),850,850,695,90,14,True)
        im=ImageChops.lighter(im,rough(t,.3,1.4)); a=trim(im)
    elif bot: a=stack([a,line(bot,fk,int(a.width*.92),14)],int(a.width*.06))
    return a,'mono'
if __name__=='__main__':
    os.makedirs(B+'out/print',exist_ok=True); os.makedirs(B+'out/svg',exist_ok=True)
    only=sys.argv[1:]
    for d in D:
        if only and d[0] not in only: continue
        if d[1] is not None and not os.path.exists(B+f'raw/{d[1]}.png'): print('fehlt',d[0]); continue
        a,k=art(d)
        if k:
            c=Image.new('RGBA',a.size,rgb(d[5])+(255,)); c.putalpha(a); a.save(B+f'out/print/{d[0]}_mask.png'); a=c
        a.save(B+f'out/print/{d[0]}.png'); print(d[0],a.size)
