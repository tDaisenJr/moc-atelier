# Runde drei: 40 reine Schrift-Designs, gesetzt mit echten Schriften, ohne Bildgenerator
import math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import importlib.util,os
B=os.path.dirname(os.path.abspath(__file__))+'/'
def F(n,s):
    p={'bl':'grenze-gotisch-latin-700-normal','bl9':'grenze-gotisch-latin-900-normal','uni':'unifrakturcook-latin-700-normal','pir':'pirata-one-latin-400-normal','jac':'jacquard-24-latin-400-normal','tex':'texturina-latin-900-normal','yel':'yellowtail-latin-400-normal','pf':'playfair-display-latin-700-italic','cas':'libre-caslon-text-latin-400-normal','casi':'libre-caslon-text-latin-400-italic','casb':'libre-caslon-text-latin-700-normal','cd':'libre-caslon-display-latin-400-normal','old':'old-standard-tt-latin-400-normal','oldi':'old-standard-tt-latin-400-italic','oldb':'old-standard-tt-latin-700-normal','fell':'im-fell-double-pica-latin-400-normal','felli':'im-fell-double-pica-latin-400-italic','elite':'special-elite-latin-400-normal','cp':'courier-prime-latin-700-normal','sten':'saira-stencil-one-latin-400-normal','bs':'big-shoulders-stencil-text-latin-900-normal','lg':'league-gothic-latin-400-normal','ant':'anton-latin-400-normal','osw':'oswald-latin-700-normal','alfa':'alfa-slab-one-latin-400-normal','ultra':'ultra-latin-400-normal','rye':'rye-latin-400-normal','san':'sancreek-latin-400-normal','mark':'permanent-marker-latin-400-normal','reen':'reenie-beanie-latin-400-normal','arx':'arx','abril':'abril-fatface-latin-400-normal','ins':'instrument-serif-latin-400-italic','dm':'dm-mono-latin-400-normal','cor':'cormorant-garamond-latin-700-italic'}[n]
    return ImageFont.truetype(B+'fonts/'+p+'.ttf',int(s))
R=np.random.default_rng(1974)
def worn(im,a=.3,b=1.5,holes=.5):
    'Druckbild: leicht laufende Kante, Aussetzer wie bei zu trockenem Sieb'
    x=np.asarray(im.filter(ImageFilter.GaussianBlur(b)),float)/255; h,w=x.shape
    def nz(s,k): n=cv2.GaussianBlur(R.normal(size=(h//s+2,w//s+2)).astype('float32'),(0,0),k); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); return n/n.std()
    y=x-.5-nz(3,1.2)*.06*a/.3; 
    if holes: y-=np.clip(nz(4,1.1)+nz(60,2)*.55-2.55+.5*(1-holes),0,1)*1.3
    return Image.fromarray((np.clip(y*8+.5,0,1)*255).astype('uint8'))
def trim(a,p=8):
    bb=a.point(lambda v:255 if v>60 else 0).getbbox(); return a.crop((max(0,bb[0]-p),max(0,bb[1]-p),bb[2]+p,bb[3]+p))
def N(w=2400,h=2400): im=Image.new('L',(w,h),0); return im,ImageDraw.Draw(im)
def tw(t,f,k=0): return f.getlength(t)+k*(len(t)-1)
def txt(d,x,y,t,f,k=0,al='c'):
    w=tw(t,f,k); x0=x-(w/2 if al=='c' else w if al=='r' else 0)
    if not k: d.text((x0,y),t,font=f,fill=255,anchor='ls')
    else:
        for i,c in enumerate(t): d.text((x0+f.getlength(t[:i])+k*i,y),c,font=f,fill=255,anchor='ls')
def fit(n,t,w,k=0):
    f=F(n,200); return F(n,200*(w-k*(len(t)-1))/f.getlength(t))
def arc(im,t,f,cx,cy,r,mid=-90,k=0,ins=False):
    adv=[f.getlength(t[:i+1])-f.getlength(t[:i])+k for i in range(len(t))]; tot=sum(adv)-k; s=-tot/2
    for c,wd in zip(t,adv):
        a=math.radians(mid)+(1 if not ins else -1)*(s+(wd-k)/2)/r; s+=wd
        g=Image.new('L',(int(f.size*2.4),)*2,0); ImageDraw.Draw(g).text((g.width/2,g.height/2),c,font=f,fill=255,anchor='ms')
        g=g.rotate(-(math.degrees(a)+90) if not ins else -(math.degrees(a)-90),resample=Image.BICUBIC); x,y=cx+r*math.cos(a),cy+r*math.sin(a); im.paste(255,(int(x-g.width/2),int(y-g.height/2)),g)
def oval(d,b,w=14,a0=0,a1=360,n=1,gap=22):
    'von Hand gezogenes Oval aus vielen Stücken, Strichstärke schwankt'
    x0,y0,x1,y1=b
    for j in range(n):
        q=j*gap; ph=R.uniform(0,6)
        for i in np.arange(a0,a1,.35):
            t=math.radians(i); rr=1+.004*math.sin(3*t+ph); ww=w*(1 if j==0 else .45)*(1+.22*math.sin(2.3*t+ph)); x=(x0+x1)/2+((x1-x0)/2-q)*rr*math.cos(t); y=(y0+y1)/2+((y1-y0)/2-q)*rr*math.sin(t); d.ellipse((x-ww/2,y-ww/2,x+ww/2,y+ww/2),fill=255)
def star(d,x,y,r): d.polygon([(x,y-r),(x+r*.24,y-r*.24),(x+r,y),(x+r*.24,y+r*.24),(x,y+r),(x-r*.24,y+r*.24),(x-r,y),(x-r*.24,y-r*.24)],fill=255)
def lines(L,w=2000,h=3400,x=None,al='c',y=0):
    im,d=N(w,h); x=x if x is not None else (w/2 if al=='c' else 40)
    for t in L:
        s,n,z,*r=t; g=r[0] if r else 1.15; k=r[1] if len(r)>1 else 0; y+=z*g; txt(d,x,y,s,F(n,z),k,al)
    return im
def T(id):
    H=dict(a=.3,b=1.5,holes=.5)
    if id=='T01':
        im,d=N(2400,2400); arc(im,'Men of Culture',F('uni',330),1200,1500,1120,-90,14); arc(im,'Offshore',F('uni',330),1200,620,1240,90,26,True); txt(d,1200,1330,'454',F('uni',420),10); star(d,560,1200,44); star(d,1840,1200,44)
    elif id=='T02':
        im,d=N(2600,1100); txt(d,1300,760,'Culture',fit('bl9','Culture',2300))
    elif id=='T03':
        im,d=N(1200,700); txt(d,600,430,'M.O.C.',F('uni',330),16); d.line((220,520,980,520),fill=255,width=9); txt(d,600,610,'offshore',F('uni',96),16)
    elif id=='T04': im=lines([('Land is','uni',420,1),('temporary.','uni',420,.92)],2400,1200,al='l')
    elif id=='T05':
        im,d=N(900,3400)
        for i,c in enumerate('OFFSHORE'): txt(d,450,360+i*400,{'O':'O','F':'F','S':'S','H':'H','R':'R','E':'E'}[c],F('tex',400))
    elif id=='T06':
        im,d=N(2200,1400); arc(im,'Established nowhere',F('bl',270),1100,1400,1050,-90,6); txt(d,1100,820,'and doing fine',F('felli',150))
    elif id=='T07': im=lines([('Gentlemen','uni',430,1),('of leisure, mostly','felli',170,1.25)],2400,1000)
    elif id=='T08':
        im,d=N(); arc(im,'Men of Culture',F('uni',300),1200,1200,820,-90,8); arc(im,'Offshore',F('uni',300),1200,1200,1010,90,20,True); oval(d,(690,690,1710,1710),12); txt(d,1200,1400,'M',F('uni',560)); star(d,1200-915,1290,40); star(d,1200+915,1290,40)
    elif id=='T09':
        im,d=N(2200,1500); oval(d,(80,120,2120,1380),18,8,350,2,34); txt(d,1060,680,'Offshore',F('yel',430)); txt(d,1330,960,'Social Club',F('yel',230)); txt(d,1100,1150,'MEMBERS & THEIR EXCUSES',F('arx',56),7)
    elif id=='T10':
        im,d=N(1700,2000); d.rounded_rectangle((60,60,1640,1940),70,outline=255,width=16); d.rounded_rectangle((100,100,1600,1900),46,outline=255,width=6); txt(d,850,420,'Culture',F('pf',360)); txt(d,850,560,'EXTRA DRY',F('arx',92),20); d.line((220,640,1480,640),fill=255,width=6); txt(d,850,1160,'454',F('abril',560)); d.line((220,1260,1480,1260),fill=255,width=6)
        for i,s in enumerate(('Bottled at sea,','opened immediately.')): txt(d,850,1430+i*130,s,F('oldi',118))
        txt(d,850,1780,'CONTENTS: SALT, SUN, DOUBT',F('arx',50),6)
    elif id=='T11':
        im,d=N(2200,1400); oval(d,(80,80,2120,1320),20,200,545); txt(d,1100,640,'Marina Bar',F('pf',330)); d.line((420,730,1780,730),fill=255,width=7); txt(d,1100,890,'open till it closes',F('oldi',150)); txt(d,1100,1060,'PIER 4, SECOND LEFT',F('arx',58),8)
    elif id=='T12':
        im,d=N(2700,1400); txt(d,1330,700,'Men of Culture',fit('yel','Men of Culture',2350)); d.polygon([(560,930),(1500,862),(2420,748),(2395,800),(1500,925),(700,985)],fill=255); im=im.rotate(5,expand=True,resample=Image.BICUBIC); d=ImageDraw.Draw(im); txt(d,1720,1230,'OFFSHORE DIVISION',F('arx',84),16)
    elif id=='T13':
        im,d=N(1300,620); oval(d,(40,40,1260,580),13,0,357); txt(d,650,330,'Captain',F('yel',250)); txt(d,650,455,'(retired)',F('felli',110))
    elif id=='T14':
        im,d=N(1300,640); d.rounded_rectangle((40,40,1260,600),280,outline=255,width=20); d.rounded_rectangle((78,78,1222,562),240,outline=255,width=7); txt(d,650,330,'Staff',F('yel',270)); txt(d,650,465,'NOT REALLY',F('arx',64),16)
    elif id=='T15':
        im,d=N(1900,1900); oval(d,(60,60,1840,1840),20); oval(d,(330,330,1570,1570),10); arc(im,'FINEST BOAT WAX',F('arx',170),950,950,690,-90,18); arc(im,'APPLY & LEAVE',F('arx',170),950,950,815,90,18,True); txt(d,950,930,'Culture',F('pf',300)); txt(d,950,1080,'NET WT. 454 g',F('arx',64),6); star(d,950,560,50); star(d,950,1250,50)
    elif id=='T16':
        im,d=N(2400,1500); 
        for i,s in enumerate(('Sorry,','gone','fishing.')): txt(d,200+i*330,420+i*400,s,F('pf',430),0,'l')
        d.line((1000,1420,2150,1420),fill=255,width=12)
    elif id=='T17':
        im=lines([('Men of Culture','cd',300,1),('OFFSHORE ROWING & SMOKING SOCIETY','cas',78,1.9,14)],2400,700); 
    elif id=='T18': im=lines([('Swim.','cas',250,1),('Eat.','cas',250,1.18),('Sleep.','cas',250,1.18),('Deny.','casi',250,1.18)],1500,1500,al='l')
    elif id=='T19':
        im,d=N(1500,1500); txt(d,750,520,'M O C',F('cd',420)); d.line((150,610,1350,610),fill=255,width=8); d.line((150,634,1350,634),fill=255,width=3); txt(d,750,780,'FOUNDED LATE',F('cas',110),26); txt(d,750,930,'left early',F('casi',130))
    elif id=='T20': im=lines([('Offshore,','ins',300,1),('by appointment','ins',300,.86)],2000,900,al='l')
    elif id=='T21':
        im,d=N(2000,1000); txt(d,60,330,'NOTHING',F('elite',300),6,'l'); txt(d,60,640,'TO DECLARE',F('elite',300),6,'l'); txt(d,70,800,'(except the obvious)',F('elite',108),0,'l'); H.update(holes=.8)
    elif id=='T22':
        im,d=N(2000,2000)
        for x in(520,1480): d.polygon([(x,140),(x+260,480),(x+100,480),(x+100,920),(x-100,920),(x-100,480),(x-260,480)],fill=255); d.rectangle((x-14,560,x+14,940),fill=0)
        txt(d,1000,1320,'THIS SIDE UP',fit('sten','THIS SIDE UP',1800)); d.rectangle((100,1400,1900,1424),fill=255); txt(d,1000,1620,'or not. your boat.',F('elite',150)); H.update(holes=.9,b=2)
    elif id=='T23':
        im,d=N(2400,2000); txt(d,1200,620,'HANDLE DRY',fit('bs','HANDLE DRY',2200)); txt(d,1200,1480,'454',fit('bs','454',2100*.62),0); txt(d,1200,1760,'MEN OF CULTURE OFFSHORE',fit('bs','MEN OF CULTURE OFFSHORE',2200)); H.update(holes=1,b=2.2)
    elif id=='T24':
        im,d=N(1900,900); d.rectangle((40,40,1860,860),outline=255,width=26); txt(d,950,400,'PROPERTY OF',fit('osw','PROPERTY OF',1500)); txt(d,950,740,'NOBODY',fit('osw','NOBODY',1120)); im=im.rotate(6,expand=True,resample=Image.BICUBIC); H.update(holes=1.1,b=2)
    elif id=='T25':
        im,d=N(2200,1700)
        for i in range(5):
            x=300+i*340; h=180+i*170; d.rectangle((x,1000-h,x+210,1000),outline=255,width=16)
        txt(d,1100,1440,'NO SIGNAL',fit('arx','NO SIGNAL',1720)); txt(d,1100,1590,'thank god',F('felli',150))
    elif id=='T26':
        im,d=N(2400,2900); txt(d,1200,2150,'454',fit('lg','454',2200)); im=im.resize((2400,3300)); d=ImageDraw.Draw(im); txt(d,1200,2660,'MEN OF CULTURE OFFSHORE',fit('arx','MEN OF CULTURE OFFSHORE',2160)); H.update(holes=1)
    elif id=='T27':
        im,d=N(2000,1900); d.rectangle((40,40,1960,1860),outline=255,width=8); txt(d,100,190,'FORM 454-B',F('arx',88),4,'l'); txt(d,1900,190,'please print',F('oldi',96),0,'r'); d.line((40,250,1960,250),fill=255,width=8); txt(d,100,400,'Purpose of your trip:',F('elite',116),0,'l')
        for i,s in enumerate(('Business','Pleasure','Family','Unclear')):
            y=590+i*200; d.rectangle((120,y-100,230,y+10),outline=255,width=9); txt(d,290,y,s,F('elite',130),0,'l')
            if i==3: d.line((95,y-120,270,y+35),fill=255,width=20); d.line((275,y-135,90,y+30),fill=255,width=20)
        d.line((40,1350,1960,1350),fill=255,width=8); txt(d,100,1500,'Return date:',F('elite',116),0,'l'); txt(d,1010,1520,'no',F('reen',330),0,'l'); txt(d,100,1770,'Signature:',F('elite',116),0,'l'); txt(d,900,1790,'illegible',F('reen',280),0,'l'); H.update(b=1.1,holes=.3)
    elif id=='T28':
        im,d=N(1800,2300); txt(d,900,230,'Tide Table',F('cd',270)); txt(d,900,350,'as observed from the bar',F('oldi',112)); d.line((60,410,1740,410),fill=255,width=8)
        for i,(a,b_,c) in enumerate((('Mon','06.12','in'),('Tue','07.01','out'),('Wed','late','in'),('Thu','later','out'),('Fri','19.00','gin'),('Sat','19.00','gin'),('Sun','—','out'))):
            y=600+i*200; txt(d,90,y,a,F('oldb',140),0,'l'); txt(d,900,y,b_,F('old',140)); txt(d,1710,y,c,F('oldi',140),0,'r'); d.line((60,y+55,1740,y+55),fill=255,width=3)
        txt(d,900,2010,'All times approximate, all drinks actual.',F('oldi',84)); H.update(b=1,holes=.3)
    elif id=='T29':
        im,d=N(1500,2500); L=[('MARINA BAR','cp',130),('table 4 / boat 2','cp',84),None,('2 x COFFEE','8.00'),('2 x COFFEE, IRISH','22.00'),('1 x LUNCH','31.00'),('9 x LUNCH, LIQUID','126.00'),('1 x CHAIR','90.00'),('1 x APOLOGY','0.00'),None,('TOTAL','277.00'),None,('PAID BY: the other guy','cp',84),('thank you, please don\'t','cp',84)]; y=60
        for t in L:
            if t is None: y+=70; [d.rectangle((60+q*46,y-24,60+q*46+26,y-14),fill=255) for q in range(30)]; y+=20; continue
            if len(t)==3: y+=t[2]*1.35; txt(d,750,y,t[0],F('cp',t[2]))
            else: y+=140; txt(d,60,y,t[0],F('cp',92),0,'l'); txt(d,1440,y,t[1],F('cp',92),0,'r')
        H.update(b=1,holes=.3)
    elif id=='T30': im=lines([('Meet me at','oldi',190,1),('0° N, 0° E','cd',420,1.15),('BRING A BOAT','arx',92,1.75,18)],2300,1200)
    elif id=='T31':
        im,d=N(2000,2700); txt(d,1000,330,'Offshore',F('uni',400)); txt(d,1000,500,'WORLD TOUR',F('arx',130),18)
        for i,(a,b_) in enumerate((('JUN 04','Nice'),('JUN 11','Genoa'),('JUN 19','Palma'),('JUL 02','Muscat'),('JUL 09','Aqaba'),('JUL 23','Tangier'),('AUG 05','Lisbon'),('AUG 17','Trieste'))):
            y=740+i*170; txt(d,160,y,a,F('osw',116),0,'l'); txt(d,700,y,b_,F('osw',116),0,'l'); d.line((130,y-42,1500,y-48),fill=255,width=10); txt(d,1860,y,'cancelled',F('felli',112),0,'r')
        txt(d,1000,2230,'nobody told the captain',F('felli',150))
    elif id=='T32':
        im,d=N(2300,2500); txt(d,60,260,'Rules of the boat',F('casb',210),0,'l'); d.line((60,330,2120,330),fill=255,width=9)
        for i,s in enumerate(('The captain is asleep.','Do not wake the captain.','Shoes are a decision.','What you drop, you donate.','No business before noon.','No business after noon.','See rule two.')): txt(d,60,540+i*240,str(i+1)+'.',F('cas',140),0,'l'); txt(d,260,540+i*240,s,F('cas',140),0,'l')
        H.update(b=1.1,holes=.35)
    elif id=='T33': im=lines([('WIND: YES','lg',520,1),('SEA: ALSO','lg',520,.94),('PLANS: NONE','lg',520,.94)],2200,1800,al='l'); H.update(holes=.9)
    elif id=='T34':
        im,d=N(1900,2200); txt(d,950,480,'LOST',fit('mark','LOST',1500)); 
        for i,s in enumerate(('1 yacht, white,','answers to nothing.','last seen leaving')): txt(d,950,760+i*190,s,F('mark',150))
        txt(d,950,1420,'REWARD: LUNCH',F('mark',170)); d.line((300,1470,1620,1450),fill=255,width=16); H.update(b=1.2,holes=.4)
    elif id=='T35':
        im,d=N(1900,1300); d.rectangle((40,40,1860,1260),outline=255,width=8); txt(d,110,260,'FOR SALE',F('oldb',210),0,'l')
        for i,s in enumerate(('Camel, one owner, low mileage.','Swims badly. Bites on Sundays.','Will trade for boat, or silence.','Ask at the harbour for M.O.C.')): txt(d,110,470+i*175,s,F('old',122),0,'l')
        H.update(b=1,holes=.35)
    elif id=='T36':
        im,d=N(1200,2200); d.polygon([(300,60),(900,60),(1140,330),(1140,2140),(60,2140),(60,330)],outline=255,width=16); d.ellipse((520,190,680,350),outline=255,width=16); txt(d,600,640,'TO',F('arx',90),14); txt(d,600,900,'wherever',F('yel',300)); d.line((160,980,1040,980),fill=255,width=6); txt(d,600,1160,'VIA',F('arx',90),14); txt(d,600,1420,'the bar',F('yel',300)); d.line((160,1500,1040,1500),fill=255,width=6); txt(d,600,1880,'454',F('lg',420)); 
    elif id=='T37':
        im,d=N(1900,2600); Y=0
        for s,n,g in (('TONIGHT','ultra',60),('NOTHING','san',80),('HAPPENS','alfa',80),('at the usual place','felli',70),('DOORS 9, OR LATER','lg',90)):
            f=fit(n,s,1780); bb=f.getbbox(s,anchor='ls'); Y+=-bb[1]+g; txt(d,950,Y,s,f); Y+=max(0,bb[3])
        H.update(holes=1,b=1.8)
    elif id=='T38':
        im,d=N(3000,520); txt(d,1500,240,'offshore offshore offshore offshore',fit('uni','offshore offshore offshore offshore',2920)); d.rectangle((40,20,2960,34),fill=255); d.rectangle((40,330,2960,344),fill=255)
    elif id=='T39': im=lines([('If found, please return','felli',170,1),('to the nearest bar.','felli',170,1.1)],2000,600)
    elif id=='T40':
        im,d=N(1700,1500); txt(d,850,200,'CARE INSTRUCTIONS',F('arx',110),8); d.line((80,260,1620,260),fill=255,width=8)
        for i,s in enumerate(('Do not iron.','Do not tumble dry.','Do not work.','If wet, stay wet.')): txt(d,850,480+i*210,s,F('cas',160))
        txt(d,850,1330,'100% culture, 0% cotton guilt',F('casi',96)); H.update(b=1.1)
    return trim(worn(trim(im,40),**H))
if __name__=='__main__':
    import sys; os.makedirs('/tmp/t',exist_ok=True)
    for i in range(1,41):
        k=f'T{i:02d}'; 
        if len(sys.argv)>1 and k not in sys.argv[1:]: continue
        a=T(k); a.save(f'/tmp/t/{k}.png'); print(k,a.size,end=' ')
