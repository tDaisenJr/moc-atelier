import sys,os,math,json,runpy
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import cv2
B=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/';D=runpy.run_path(B+'designs.py')['D']
FN={'arx':'arx','pirata':'pirata-one-latin-400-normal','archivo':'archivo-black-latin-400-normal','rye':'rye-latin-400-normal','bodoni':'bodoni-moda-latin-700-italic','anton':'anton-latin-400-normal','frak':'unifrakturcook-latin-700-normal','play':'playfair-display-latin-700-italic'}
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
def fit(i,w,h=None):
    a=mono(i) if isinstance(i,int) else typo(i); q=min(w/a.width,(h or 9e9)/a.height); return a.resize((max(1,int(a.width*q)),max(1,int(a.height*q))),Image.LANCZOS)
def typo(z):
    if z=='V01':
        S=2000; im=Image.new('L',(S,S),0); L=[9,1,13,5,6,80,8,15,2,12,14,4]; c=S/4
        ps=[(x,y) for y in range(4) for x in range(3)]
        for (x,y),i in zip(ps,L):
            a=fit(i,470,360); cx=(x+.5+(.5 if y%2 else 0))*S/3; cy=(y+.5)*c
            for ox in(-S,0,S): im.paste(255,(int(cx-a.width/2+ox),int(cy-a.height/2)),a)
        o=Image.new('L',(S*2,S*2),0); [o.paste(im,(x*S,y*S)) for x in(0,1) for y in(0,1)]; return o.resize((2400,2400),Image.LANCZOS)
    if z=='V02':
        S=2400; im=Image.new('L',(S,S),0); f=mono(63); f=trim(f); bb=np.where((np.asarray(f)>120)[:int(f.height*.8)].any(0))[0]; f=f.crop((bb[0],0,bb[-1],f.height)); f=f.resize((1640,int(f.height*1640/f.width)),Image.LANCZOS)
        for k in range(4): t=Image.new('L',(S,S),0); t.paste(f,((S-1640)//2,190)); im=ImageChops.lighter(im,t.rotate(90*k,resample=Image.BICUBIC))
        a=fit(5,900,900); im.paste(255,((S-a.width)//2,(S-a.height)//2),a); a=fit(1,250,270)
        for k in range(4): t=Image.new('L',(S,S),0); t.paste(255,(300-a.width//2,300-a.height//2),a.rotate(45,resample=Image.BICUBIC,expand=False)); im=ImageChops.lighter(im,t.rotate(-90*k))
        d=ImageDraw.Draw(im); [d.rectangle((q,q,S-q,S-q),outline=255,width=w) for q,w in((60,30),(120,8))]; return im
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
    d.text((900,1052),'OFFSHORE  No. 454',font=font('arx',62),fill=255,anchor='mm')
    return trim(rough(im,.42,1.6,4))
def panel(i):
    im=Image.open(B+f'raw/{i}.png').convert('RGB'); 
    if i in(29,35): im=im.crop((int(im.width*.052),int(im.height*.04),int(im.width*.948),int(im.height*.958)))
    a=np.asarray(im,float); # trim plain margins
    g=np.abs(a-np.median(a[:4].reshape(-1,3),0)).max(2)
    if (a[:6].std((0,1)).max()<9): 
        ys,xs=np.where(g>30); im=im.crop((xs.min()+4,ys.min()+4,xs.max()-4,ys.max()-4)) if len(xs) else im
    w,h=im.size; im=im.resize((1300,int(h*1300/w)),Image.LANCZOS); m=Image.new('L',im.size,0)
    ImageDraw.Draw(m).rounded_rectangle((3,3,im.width-4,im.height-4),44,fill=255); return im,rough(m,.12,1.5)
def noir(i):
    im=Image.open(B+f'raw/{i}.png').convert('RGB'); w,h=im.size; im=im.resize((1300,int(h*1300/w)),Image.LANCZOS)
    a=np.asarray(im,float)/255; l=cv2.GaussianBlur(a.max(2).astype('float32'),(0,0),1.2); al=np.clip((l-.07)*4.5,0,1)
    H,W=l.shape; yy,xx=np.mgrid[0:H,0:W]; nz=cv2.resize(cv2.GaussianBlur(np.random.default_rng(i).normal(size=(H//6+1,W//6+1)).astype('float32'),(0,0),9),(W,H)); nz/=nz.std(); e=(np.minimum.reduce([xx,yy*.62,W-1-xx,H-1-yy])+nz*9)/190; e=np.clip(e,0,1); al*=e*e*(3-2*e)
    return im,Image.fromarray((al*255).astype('uint8'))
def rgb(h): return tuple(int(h[k:k+2],16) for k in(1,3,5))
def art(d):
    id,raw,name,ga,sh,ink,w,y,top,bot,fk,*_,ch=d
    if id in('V07','V10'):
        im=Image.open(B+f'raw/{raw}.png').convert('RGB').resize((2000,int(2000*Image.open(B+f'raw/{raw}.png').height/Image.open(B+f'raw/{raw}.png').width)),Image.LANCZOS); x=np.asarray(im,float); g=np.median(x[4:40].reshape(-1,3),0); al=np.clip((np.abs(cv2.GaussianBlur(x,(0,0),1)-g).max(2)-42)/40,0,1); al=Image.fromarray((al*255).astype('uint8')); im.putalpha(al); bb=al.point(lambda v:255 if v>90 else 0).getbbox(); return im.crop(bb),None
    if ch in('comic','noir'):
        im,al=(panel if ch=='comic' else noir)(raw)
        if ch=='noir':
            z=np.asarray(al)>70; ys=np.where(z.mean(1)>.012)[0]; xs=np.where(z.mean(0)>.012)[0]; bx=(max(0,xs[0]-20),max(0,ys[0]-20),min(1300,xs[-1]+20),min(im.height,ys[-1]+20)); im=im.crop(bx);al=al.crop(bx); q=1300/im.width; im=im.resize((1300,int(im.height*q)),Image.LANCZOS); al=al.resize(im.size,Image.LANCZOS)
        fk='arx' if ch=='comic' else 'play'; fs=72 if ch=='comic' else 128; cap=line(bot,fk,font(fk,fs).getlength(bot),rg=.12)
        gap=46; o=Image.new('RGBA',(1300,im.height+gap+cap.height),(0,0,0,0)); im.putalpha(al); o.paste(im,(0,0))
        c=Image.new('RGBA',cap.size,rgb(ink)+(255,)); c.putalpha(cap); o.paste(c,((1300-cap.width)//2,im.height+gap)); return o,None
    a=typo(id) if raw is None else mono(raw)
    if id=='Z04':
        m=np.asarray(a).copy(); n,lab,st,ce=cv2.connectedComponentsWithStats((m>120).astype('uint8')); H,W=m.shape
        for q in range(1,n):
            if abs(ce[q][0]-W/2)<W*.06 and ce[q][1]<H*.36 and st[q][4]>300 and st[q][2]<W*.2: m[lab==q]=0; m[st[q][1]-6:st[q][1]+st[q][3]+6,st[q][0]-6:st[q][0]+st[q][2]+6]=0
        a=Image.fromarray(m[::-1].copy()); dd=ImageDraw.Draw(a); cx,cy,r=W/2,H*.165,W*.05
        dd.polygon([(cx+(r if q%2==0 else r*.42)*math.sin(q*math.pi/5),cy-(r if q%2==0 else r*.42)*math.cos(q*math.pi/5)) for q in range(10)],fill=255)
    if id=='Z01':
        s=1080; a=a.resize((s,int(a.height*s/a.width)),Image.LANCZOS) if a.width>=a.height else a.resize((int(a.width*s/a.height),s),Image.LANCZOS)
        im=Image.new('L',(2000,2000),0); d2=ImageDraw.Draw(im)
        for r,w0 in((985,30),(655,16)): d2.ellipse((1000-r,1000-r,1000+r,1000+r),outline=255,width=w0)
        glyphrun(im,'MEN OF CULTURE',font('arx',196),1000,1000,752,-90,22); glyphrun(im,'OFFSHORE',font('arx',196),1000,1000,890,90,22,True)
        for q in(-1,1): d2.regular_polygon((1000+q*820,1000+130,34),4,fill=255)
        im=rough(im,.3,1.5); g=Image.new('L',im.size,0); g.paste(a,(1000-a.width//2,1000-a.height//2)); a=trim(ImageChops.lighter(im,g))
    elif id=='V04':
        q=np.asarray(a); bb=np.where((q>120)[:int(a.height*.8)].any(0))[0]; a=a.crop((bb[0]-30,0,bb[-1]+30,a.height)); o=Image.new('L',(a.width*2,a.height),0); o.paste(a,(0,0)); o.paste(a,(a.width,0)); a=o
    elif bot: a=stack([a,line(bot,fk,int(a.width*.92),14)],int(a.width*.06))
    return a,'mono'
def inv(a,k):
    m=(np.asarray(a)>120).astype('uint8'); H,W=m.shape; s=1000/max(H,W); q=cv2.resize(m*255,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); q=(q>40).astype('uint8'); q=cv2.copyMakeBorder(q,40,40,40,40,cv2.BORDER_CONSTANT)
    e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)); q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,e); c,_=cv2.findContours(q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=[x for x in c if cv2.contourArea(x)>400]
    f=cv2.drawContours(np.zeros_like(q),c,-1,255,-1)[40:-40,40:-40]; f=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC); f=cv2.GaussianBlur(f.astype('float32'),(0,0),3/s*.6); f=np.clip((f/255-.5)*6+.5,0,1)
    return Image.fromarray((np.clip(f-np.asarray(a,float)/255*(f>.0),0,1)*255).astype('uint8'))
def lum(h): r=rgb(h); return (r[0]*.3+r[1]*.59+r[2]*.11)/255
INV={**{f'P{i:02d}':9 for i in range(1,11)},'R01':61,'R05':31,'R09':31,'R02':15,'Z03':31,'Z07':41,'V05':9,'V06':9,'V08':9,'V09':9}
if __name__=='__main__':
    os.makedirs(B+'out/print',exist_ok=True); os.makedirs(B+'out/svg',exist_ok=True)
    only=sys.argv[1:]; mono(80).save(B+'out/print/kopf_mask.png')
    for d in D:
        if only and d[0] not in only: continue
        if d[1] is not None and not os.path.exists(B+f'raw/{d[1]}.png'): print('fehlt',d[0]); continue
        a,k=art(d)
        if k:
            if a.width*a.height>2400*3200: a.thumbnail((2400,3200),Image.LANCZOS)
            if d[0] in INV:
                v=inv(a,INV[d[0]]); v.save(B+f'out/print/{d[0]}_inv_mask.png')
                if lum(d[5])>.55 and lum(d[4])<.4: a.save(B+f'out/print/{d[0]}_mask.png'); c=Image.new('RGBA',v.size,rgb(d[5])+(255,)); c.putalpha(v); c.save(B+f'out/print/{d[0]}.png'); print(d[0],'umgekehrt'); continue
            c=Image.new('RGBA',a.size,rgb(d[5])+(255,)); c.putalpha(a); a.save(B+f'out/print/{d[0]}_mask.png'); a=c
        a.save(B+f'out/print/{d[0]}.png'); print(d[0],a.size)
