# Kollektion „Rückgrat“: 30 Schriftmotive aus T05, T01 und T03
from typo2 import *
from spots import spot
E=dict(a=.22,b=1.3,holes=.12)
def col(word,f='tex',z=400,g=1.0,w=900):
    im,d=N(w,int(z*g*len(word)+z)); [txt(d,w/2,int(z*.9+i*z*g),c,F(f,z)) for i,c in enumerate(word)]; return im
def ring(t,b,mid,r=880,z=230,sub=None,k=12,kb=20,mz=420,mf='uni'):
    S=2*r+800; im,d=N(S,S); c=S/2; arc(im,t,F('uni',z),c,c,r,-90,k)
    if b: arc(im,b,F('uni',z),c,c,r+z*.62,90,kb,True)
    if mid: txt(d,c,c+mz*.33,mid,F(mf,mz),10)
    if sub: txt(d,c,c+mz*.33+150,sub,F('uni',100),14)
    if b: star(d,c-r*.93,c,58); star(d,c+r*.93,c,58)
    return im
def stk(P,g,al='c'):
    w=max(p.width for p in P); im=Image.new('L',(w,sum(p.height for p in P)+g*(len(P)-1)),0); y=0
    for p in P: im.paste(p,((w-p.width)//2 if al=='c' else 0,y)); y+=p.height+g
    return im
def ln(t,n,z,k=0):
    im,d=N(int(tw(t,F(n,z),k)+z),int(z*2)); txt(d,im.width/2,z*1.35,t,F(n,z),k); return trim(im)
def rule(w,h=14): return Image.new('L',(w,h),255)
def rot(i,a): return i.rotate(a,expand=True,resample=Image.BICUBIC)
def art(id):
    n=int(id[1:])
    if n==1: im=col('OFFSHORE')
    elif n==2: im=ring('Men of Culture','Offshore','454')
    elif n==3: im=stk([ln('M.O.C.','uni',330,16),rule(760),ln('offshore','uni',150,18)],50)
    elif n==4: im=col('CULTURE')
    elif n==5: im=rot(ln('Men of Culture','uni',330,6),-90)
    elif n==6: im=stk([ln('4','tex',620),ln('5','tex',620),ln('4','tex',620)],70)
    elif n==7: im=ln('Offshore','uni',420,4)
    elif n==8: im=ring('Men of Culture',None,None,r=1150,z=250,k=20)
    elif n==9: im=ln('454','uni',420,16)
    elif n==10: im=stk([ln('M','uni',520),ln('O','uni',520),ln('C','uni',520)],110)
    elif n==11: im=ring('Gentlemen at Sea','Offshore','M.O.C.',mz=300,z=210)
    elif n==12: im=stk([ln('Men','uni',360),ln('of','uni',360),ln('Culture','uni',360)],90)
    elif n==13: im=ln('M','uni',700)
    elif n==14:
        im,d=N(3600,900); d.line((100,450,3500,450),fill=255,width=20); q=ln('Offshore','uni',300,10); d.rectangle((1800-q.width/2-90,300,1800+q.width/2+90,600),fill=0); im.paste(q,(int(1800-q.width/2),450-q.height//2))
    elif n==15: im=stk([spot(224,1,0,900),ln('Offshore','uni',230,8)],80)
    elif n==16: im=col('LANDISTEMPORARY'.replace('LANDIS','LAND·IS·'),'tex',300,1.02)
    elif n==17:
        im,d=N(2300,2300); c=1150
        for i,w in enumerate(('North','East','South','West')):
            arc(im,w,F('uni',250),c,c,800,-90+90*i,10)
        txt(d,c,c+125,'454',F('uni',380),12)
    elif n==18: im=stk([ln('Men of Culture','uni',250,8),ln('OFFSHORE No. 454','casb',84,16)],50)
    elif n==19: im=rot(ln('offshore offshore offshore','uni',240,6),-90)
    elif n==20: im=stk([ln('O','uni',760),ln('454','casb',110,30)],70)
    elif n==21: im=stk([ln('Anno','uni',240,6),rule(620),ln('454','uni',420,14),rule(620),ln('Offshore','uni',170,8)],56)
    elif n==22: im=stk([ln('M','tex',420),ln('O','tex',420),ln('C','tex',420),rule(300,12),ln('454','tex',190)],80)
    elif n==23:
        im,d=N(2200,2200); [arc(im,'Men of Culture',F('uni',190),1100,1100,r,-90,8) for r in (900,)]; arc(im,'Men of Culture',F('uni',190),1100,1100,900+118,90,8,True); im.paste(spot(226,1,0,760),(1100-380,1100-280))
    elif n==24: im=stk([ln('Nowhere','uni',330,4),ln('in particular','felli',170)],50)
    elif n==25: im=col('454454454','tex',340,1.03)
    elif n==26: im=stk([spot(224,5,0,820),ln('Men of Culture','uni',200,8)],80)
    elif n==27: im=stk([ln('Land is','uni',250,4),ln('temporary.','uni',250,4)],60,'l')
    elif n==28: im=ln('M.O.C.','uni',420,20)
    elif n==29:
        im,d=N(2300,1500); arc(im,'Offshore',F('uni',330),1150,1500,1150,-90,26); txt(d,1150,900,'M.O.C.  454',F('casb',110),18)
    elif n==30: im=ring('Men of Culture','Offshore','M',r=600,z=250,mz=480)
    return trim(worn(ImageOpsPad(im),**E))
def ImageOpsPad(i):
    o=Image.new('L',(i.width+80,i.height+80),0); o.paste(i,(40,40)); return o
if __name__=='__main__':
    from PIL import ImageOps
    o=Image.new('L',(2400,2000),0)
    for i in range(30):
        a=art(f'K{i+1:02d}'); a.save(B+f'out/k/K{i+1:02d}.png'); a.thumbnail((360,370)); o.paste(a,(20+i%6*400,15+i//6*400))
    ImageOps.invert(o).save('/tmp/x.png')
