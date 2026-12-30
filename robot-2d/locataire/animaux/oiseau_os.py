"""L'oiseau en os et en muscles (début validé par le créateur le 29 déc. 2026) : il saute de la falaise et il tombe, il n'a pas d'ailes.
À la fin il a des ailes, il vole, et son œil n'est plus le sien. NE PAS MODIFIER."""
from outils import *
def fuseau(a,b,la,lm,lb,pos=.4):
    """contour d'un muscle ou membre entre a et b"""
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy) or 1;u=(dx/L,dy/L);n=(-u[1],u[0])
    m=(a[0]+dx*pos,a[1]+dy*pos)
    f=lambda p,w:(p[0]+n[0]*w,p[1]+n[1]*w)
    return courbe([(a[0]-u[0]*la*.6,a[1]-u[1]*la*.6),f(a,la),f(m,lm),f(b,lb),(b[0]+u[0]*lb*.6,b[1]+u[1]*lb*.6),f(b,-lb),f(m,-lm),f(a,-la)])
def muscle(c,a,b,la,lm,lb,pos=.4,ombre=0,trait=7):
    ch=fuseau(a,b,la,lm,lb,pos);dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy) or 1
    n=(-dy/L,dx/L)
    if n[1]>0:n=(-n[0],-n[1])
    m=((a[0]+b[0])/2,(a[1]+b[1])/2);w=max(la,lm,lb)
    cs=['ff7a63','d92f2f','8d1220'] if not ombre else ['a83438','7d1a26','4d0c18']
    c.drawPath(ch,P('ffffff',shader=grad((m[0]+n[0]*w,m[1]+n[1]*w),(m[0]-n[0]*w,m[1]-n[1]*w),cs)))
    c.save();c.clipPath(ch,skia.ClipOp.kIntersect,True)
    for i in range(-4,5):
        k=i/4.5
        q=courbe([(a[0]+n[0]*la*k,a[1]+n[1]*la*k),(a[0]+dx*pos+n[0]*lm*k,a[1]+dy*pos+n[1]*lm*k),(b[0]+n[0]*lb*k,b[1]+n[1]*lb*k)],False)
        c.drawPath(q,P('5e0a16' if i%2 else 'ffb09a',3,95 if i%2 else 70))
    if not ombre:
        k=.55;c.drawPath(courbe([(a[0]+dx*.12+n[0]*la*k,a[1]+dy*.12+n[1]*la*k),(a[0]+dx*pos+n[0]*lm*.62,a[1]+dy*pos+n[1]*lm*.62),(a[0]+dx*.72+n[0]*lb*k,a[1]+dy*.72+n[1]*lb*k)],False),P('ffe3d6',max(4,w*.17),170))
    c.restore();c.drawPath(ch,P(TRAIT,trait))
def os_(c,a,b,e,ombre=0,trait=6):
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy) or 1;n=(-dy/L,dx/L);r=e*.78
    ch=skia.Path(fuseau(a,b,e*.62,e*.45,e*.62,.5))
    for p in(a,b):
        for s in(1,-1):
            o=skia.Path();o.addCircle(p[0]+n[0]*e*.45*s,p[1]+n[1]*e*.45*s,r*.72);ch=skia.Op(ch,o,skia.PathOp.kUnion_PathOp)
    cs=['fffaf0','f0dfbd','bf9f72'] if not ombre else ['b7a07c','96805f','6d583f']
    s=-1 if n[1]>0 else 1;m=((a[0]+b[0])/2,(a[1]+b[1])/2)
    c.drawPath(ch,P('ffffff',shader=grad((m[0]+n[0]*e*s,m[1]+n[1]*e*s),(m[0]-n[0]*e*s,m[1]-n[1]*e*s),cs)));c.drawPath(ch,P(TRAIT,trait))
def aile(c,S,hanche,f,ombre=0,pli=0):
    """f=1 ailes en haut, f=-1 en bas ; raccourci de perspective au milieu"""
    k=(f+1)/2; ra=lerp(.5,1,abs(f)**.8)
    E=pol(S,120*ra,lerp(125,248,k));Wr=pol(E,170*ra,lerp(78,290,k) if k>.5 else lerp(78,180+110*0,k*2)*1.)
    if k>.5: Wr=pol(E,170*ra,lerp(180,290,(k-.5)*2))
    T=pol(Wr,470*ra,lerp(118,236,k))
    d=[pol(Wr,L*ra,lerp(118+x*.6,236-x,k)) for L,x in((360,24),(270,50))]
    ch=skia.Path();ch.moveTo(*S);ch.lineTo(*E);ch.lineTo(*Wr);ch.lineTo(*T)
    av=T
    for q in d+[hanche]:
        m=((av[0]+q[0])/2,(av[1]+q[1])/2);ch.quadTo(lerp(m[0],Wr[0],.28),lerp(m[1],Wr[1],.28),*q);av=q
    ch.close()
    cs=['f2a35e','c8643a','7e3226'] if not ombre else ['8f4a38','6e3230','4a1f26']
    c.drawPath(ch,P('ffffff',shader=grad(Wr,((T[0]+hanche[0])/2,(T[1]+hanche[1])/2),cs)))
    c.save();c.clipPath(ch,skia.ClipOp.kIntersect,True)
    for i in range(7):
        q=(lerp(T[0],hanche[0],i/6),lerp(T[1],hanche[1],i/6));c.drawPath(courbe([Wr,(lerp(Wr[0],q[0],.5)+18,lerp(Wr[1],q[1],.5)+14),q],False),P('5a1c1c',4,75))
    c.restore();c.drawPath(ch,P(TRAIT,8))
    for q in d:os_(c,Wr,q,11,ombre,5)
    os_(c,Wr,T,19,ombre);muscle(c,E,Wr,24,30,13,.35,ombre);muscle(c,S,E,40,46,24,.4,ombre)
    os_(c,(Wr[0]-5,Wr[1]-5),(Wr[0]+7,Wr[1]+7),21,ombre)
def oeil(c,x,y,r,mode,reg=(0,0),t=0):
    c.drawCircle(x,y,r*1.2,P('6b1420'));c.drawCircle(x,y,r,P('fffdf5'));c.drawCircle(x,y,r,P(TRAIT,6))
    if mode=='parasite':
        c.save();q=skia.Path();q.addCircle(x,y,r);c.clipPath(q,skia.ClipOp.kIntersect,True);c.drawCircle(x,y,r*.74,P('b3121f'));c.drawCircle(x,y,r*.5,P('e2433a'));l=r*(.16+.04*math.sin(t*9));c.drawOval(skia.Rect(x-l,y-r*.66,x+l,y+r*.66),P('0a0204'));c.drawCircle(x-r*.32,y-r*.34,r*.13,P('ffffff'));c.restore();c.drawCircle(x,y,r,P(TRAIT,6));return
    if mode=='ko':
        s=skia.Path()
        for i in range(60):
            a=i*.33+t*9;q=(x+math.cos(a)*r*.86*i/60,y+math.sin(a)*r*.86*i/60);s.moveTo(*q) if i==0 else s.lineTo(*q)
        c.drawPath(s,P('1a0a10',6));return
    pr=r*(.36 if mode=='peur' else .7);px,py=x+reg[0]*(r-pr)*.9,y+reg[1]*(r-pr)*.9
    if mode!='peur':c.drawCircle(px,py,pr*1.12,P('e8981e'))
    c.drawCircle(px,py,pr*.86,P('140a12'));c.drawCircle(px-pr*.3,py-pr*.35,pr*.32,P('ffffff'))
    if mode=='clin':
        c.save();c.clipRect(skia.Rect(x-r*2,y-r*2,x+r*2,y+r*.5));c.drawCircle(x,y,r+3,P('d8b98a'));c.restore();c.drawLine(x-r,y+r*.4,x+r,y+r*.4,P(TRAIT,7))
EDGE=330;SOL=2700;VISE=0.;SOUS=[]
IMP=4.12
AILES=True
BAT=7.5
OEIL=None
def etat(t):
    """x, y, rotation, écrasement, battement, oeil"""
    bat=math.sin(t*2*math.pi*BAT)
    if t<1.05:
        ch=AILES and .09*math.exp(-9*(t-.62))*(t>.62)+.09*math.exp(-9*(t-.86))*(t>.86)
        return 0,-215+ch*300,-2+2*math.sin(t*5),1-ch,.62+.08*math.sin(t*9),'clin' if .3<t<.38 else 'ok'
    if t<1.5:k=lisse(t,1.05,1.4);return -40*k,-215+62*k,-8*k,1-.22*k,.7+.3*k,'ok'
    if t<1.95:k=(t-1.5)/.45;e=1-(1-k)**2;return lerp(-40,560,k),lerp(-153,-640,e),lerp(-8,-24,e),1+.14*math.sin(math.pi*k),lerp(1,-1,lisse(k,0,.6)) if k<.6 else lerp(-1,.6,(k-.6)/.4),'ok'
    if t<2.85:
        k=(t-1.95)/.9;return 560+200*k,-640+70*k+22*bat,-14+10*k+4*bat,1,bat,'ok' if k<.5 else 'peur'
    if t<3.12:return 765,-572+4*math.sin(t*60),0,1,1,'peur'
    if t<IMP:
        k=(t-3.12)/(IMP-3.12);return 765+130*k,lerp(-572,SOL-85,k**2.1),62*lisse(k,0,.5),1+.16*k,1-.12*abs(math.sin(t*50)),'peur'
    s=t-IMP;return 895,SOL-85+0*s,8,.5+.38*ressort(s,4,9),-.05+.3*math.exp(-6*s)*math.cos(s*30),'ko'
def camera(t):
    x,y=etat(t)[:2]
    z=lerp(1.3,1.0,lisse(t,1.35,1.8));z=lerp(z,1.42,lisse(t,2.8,2.9));z=lerp(z,.92,lisse(t,3.12,3.4));z=lerp(z,1.2,lisse(t,IMP-.05,IMP+.12))
    xs=np.mean([etat(max(0,t-i*.03))[0] for i in range(5)]);ys=np.mean([etat(max(0,t-i*.02))[1] for i in range(4)])
    if t>IMP:ys=SOL-85
    cx,cy=xs+30,ys-20
    if t>IMP:
        a=46*math.exp(-6*(t-IMP));cx+=a*math.sin(t*95);cy+=a*math.cos(t*81)
    for i0 in(.62,.86):
        if t>i0 and AILES:cy+=14*math.exp(-14*(t-i0))*math.sin(t*90)
    return cx,cy,z
def decor(c,cx,cy,z,t):
    h=clamp((cy+700)/3400)
    c.drawRect(skia.Rect(0,0,W,H),P('ffffff',shader=grad((0,0),(0,H),['2f9be6','8fd6f7','fff0c9'])))
    c.save();c.translate(820,330-120*h);c.rotate(t*7)
    for i in range(12):
        c.rotate(30);p=skia.Path();p.moveTo(0,0);p.lineTo(1500,-120);p.lineTo(1500,120);p.close();c.drawPath(p,P('fff6c8',a=34))
    c.restore();c.drawCircle(820,330-120*h,95,P('fff3b0'));
    def couche(p,f):
        c.save();c.translate(W/2,H/2);c.scale(lerp(1,z,p),lerp(1,z,p));c.translate(-cx*p,-cy*p);f();c.restore()
    r=random.Random(4)
    couche(.22,lambda:[nuage(c,r.uniform(-900,1200),r.uniform(-1100,500),r.uniform(.7,1.3)) for _ in range(9)])
    def mesas(col1,col2,base,seed):
        q=random.Random(seed);x=-1700
        while x<2300:
            w=q.uniform(220,420);hh=q.uniform(180,520);p=skia.Path();p.moveTo(x,base+1500);p.lineTo(x+18,base-hh);p.lineTo(x+w-18,base-hh+q.uniform(-20,20));p.lineTo(x+w,base+1500);p.close()
            c.drawPath(p,P('ffffff',shader=grad((x,0),(x+w,0),[col1,col1,col2],[0,.55,.56])))
            for i in range(3):c.drawLine(x+12,base-hh+70+i*85,x+w-12,base-hh+78+i*85,P(col2,9,90))
            x+=w+q.uniform(60,260)
    couche(.38,lambda:mesas('e7b58f','d29a7c',1180,3))
    couche(.6,lambda:mesas('d98a55','b9663f',1900,8))
    def monde():
        c.drawRect(skia.Rect(-3000,SOL,4000,SOL+1500),P('ffffff',shader=grad((0,SOL),(0,SOL+700),['f2cd86','d79a55','a5663a'])))
        c.drawLine(-3000,SOL,4000,SOL,P(TRAIT,8))
        q=random.Random(6)
        for i in range(60):
            x=q.uniform(-600,2400);y=SOL+q.uniform(40,650);s=q.uniform(10,42);c.drawOval(skia.Rect(x,y,x+s*2,y+s),P('a8683c',a=170))
        for i in range(26):
            x=q.uniform(-300,2200)
            for k in range(5):c.drawLine(x,SOL,x+(k-2)*15,SOL-q.uniform(30,70),P('4d8a35',9))
        # falaise
        p=courbe([(-1600,-6),(-600,-10),(EDGE-60,-6),(EDGE,30),(EDGE-45,260),(EDGE+15,600),(EDGE-70,1100),(EDGE-10,1700),(EDGE+60,SOL+20)],False);p.lineTo(-1600,SOL+20);p.close()
        c.drawPath(p,P('ffffff',shader=grad((EDGE-520,0),(EDGE+20,0),['e39a5f','c9723f','9c4a2c'])))
        c.save();c.clipPath(p,skia.ClipOp.kIntersect,True)
        for i in range(24):
            y=130+i*118;c.drawPath(courbe([(-1600,y),(-700,y+22),(-100,y-14),(EDGE+80,y+20)],False),P('7d3522',12,85));c.drawPath(courbe([(-1600,y+18),(-700,y+40),(-100,y+4),(EDGE+80,y+38)],False),P('ffc48a',6,90))
        c.restore();c.drawPath(p,P(TRAIT,9))
        g=[(-1600,-8)]+[(-1600+i*48,(34 if i%2 else 60)+q.uniform(-8,12)) for i in range(1,40)]+[(EDGE+14,8),(EDGE-50,-26),(-600,-30),(-1600,-30)]
        gp=courbe(g);c.drawPath(gp,P('ffffff',shader=grad((0,-30),(0,70),['a6d94e','5da23a'])));c.drawPath(gp,P(TRAIT,8))
        for i in range(38):
            x=q.uniform(-700,EDGE-30);b=6*math.sin(t*4+x*.02)
            for k in range(4):c.drawLine(x+k*9,-22,x+k*9+(k-1.5)*9+b,-22-q.uniform(22,52),P('6fb53d' if k%2 else '4b8c30',7))
    couche(1,monde)
def patte(c,h,sol,ombre,plie,air):
    g=(h[0]+48,h[1]+72-20*plie);ch=(h[0]-4,h[1]+140-45*plie);pi=(h[0]+16,h[1]+192-62*plie)
    if air:g=(h[0]-40,h[1]+60);ch=(h[0]-120,h[1]+66);pi=(h[0]-175,h[1]+92)
    os_(c,ch,pi,13,ombre,5)
    for a in(-14,10,34):os_(c,pi,pol(pi,48,a+(150 if air else 0)),8,ombre,4)
    muscle(c,g,ch,23,25,9,.3,ombre);muscle(c,h,g,42,46,22,.35,ombre)
def tete(c,p,mode,t,rot,bec):
    c.save();c.translate(*p);c.rotate(rot)
    def b(pts,cs):
        q=courbe(pts);c.drawPath(q,P('ffffff',shader=grad((0,-60),(0,60),cs)));c.drawPath(q,P(TRAIT,7))
    c.save();c.translate(20,28);c.rotate(bec);b([(-10,-12),(60,-6),(158,4),(60,26),(-14,20)],['e8b45c','c07f34','8b4f24']);c.restore()
    b([(20,-24),(90,-16),(186,14),(90,26),(10,30)],['ffd98a','eaa844','b06a2c'])
    b([(-74,-6),(-50,-56),(6,-68),(56,-40),(62,2),(24,38),(-34,40)],['fffaf0','f2e2c2','c7a87a'])
    c.drawPath(courbe([(-52,26),(-20,34),(14,28)],False),P('a08058',5,150));c.drawOval(skia.Rect(96,-6,112,2),P(TRAIT))
    muscle(c,(-52,20),(8,30),14,17,8,.4,0,5)
    oeil(c,4,-14,37,mode,(.45,.1) if mode=='ok' else(0,0),t)
    if mode=='peur':
        for i,(dx,dy) in enumerate([(-70,-90),(-105,-40),(10,-125)]):
            o=(t*170+i*40)%60;q=courbe([(dx-o*.4,dy-o-16),(dx-o*.4+11,dy-o+8),(dx-o*.4,dy-o+18),(dx-o*.4-11,dy-o+8)]);c.drawPath(q,P('7fdcff'));c.drawPath(q,P('17496b',4))
    c.restore()
def creature(c,t):
    x,y,rot,sq,f,mode=etat(t)
    if OEIL:mode=OEIL
    c.save();c.translate(x,y);c.rotate(rot);c.scale(1/max(.55,sq)**.55,sq)
    S=(62,-46);h=(-112,40);air=t>1.55;plie=(1-sq)*1.6 if t<1.55 else 0
    # chaque aile arrive en volant puis se clipse
    def ai(t0,ombre,dx):
        k=clamp((t-(t0-.4))/.4)
        if k<=0 or not AILES:return
        e=1-(1-k**2.4);c.save();c.translate(lerp(-900,dx,e),lerp(-780,0,e));c.rotate(lerp(-140,0,e));aile(c,S,(h[0]-20,h[1]-20),f if t>1.05 else f,ombre);c.restore()
    ai(.86,1,46)
    patte(c,(h[0]+46,h[1]-6),0,1,plie,air)
    os_(c,(-150,14),(-232,28+8*math.sin(t*8)),17);
    tw=8*math.sin(t*7);N=(182,-118+tw*.5)
    muscle(c,(92,-34),N,56,44,30,.45)
    for i in range(5):
        k=i/4;q=(lerp(86,166,k)-22,lerp(-78,-146,k));os_(c,q,(q[0]-13,q[1]-15),12,0,4)
    corps=courbe([(-168,18),(-128,-42),(-20,-74),(82,-78),(140,-22),(112,50),(20,84),(-90,74)])
    c.drawPath(corps,P('ffffff',shader=grad((0,-80),(0,90),['ff7a63','cf2a2d','7c0f1d'])))
    c.save();c.clipPath(corps,skia.ClipOp.kIntersect,True)
    for i in range(9):c.drawPath(courbe([(-180,-40+i*18),(-40,-66+i*20),(150,-50+i*16)],False),P('5e0a16',4,90))
    c.drawPath(courbe([(-120,-28),(-20,-56),(74,-60)],False),P('ffe3d6',13,150));c.restore();c.drawPath(corps,P(TRAIT,8))
    for i in range(6):
        k=i/5;a=(lerp(-78,84,k),-62+abs(k-.6)*18);p=courbe([a,(a[0]+22,a[1]+48),(a[0]+6,a[1]+112-abs(k-.55)*46)],False);c.drawPath(p,P(TRAIT,25));c.drawPath(p,P('ecd9b4',14));c.drawPath(p,P('fffaf0',5))
    for i in range(8):
        k=i/7;q=(lerp(-150,88,k),lerp(-20,-78,math.sin(k*1.6)));os_(c,q,(q[0]-7,q[1]-22),14,0,4)
    patte(c,h,0,0,plie,air)
    os_(c,(-150,8),(-92,34),27)
    c.drawCircle(S[0],S[1],25,P('f0dfbd'));c.drawCircle(S[0],S[1],25,P(TRAIT,6));c.drawCircle(S[0],S[1],11,P('5e0a16'))
    bec=6+4*math.sin(t*8) if t<2.4 else 26 if t<IMP else 34
    tete(c,(N[0]+24,N[1]-34),mode,t,-rot*.55+(6*math.sin(t*6) if t<1.05 else 0)+(24 if t>IMP else 0),bec)
    ai(.62,0,0);c.restore()
def eclat(c,x,y,s,coul='fff3a0'):
    if not 0<=s<.22:return
    k=s/.22
    for i in range(12):
        a=i*30+8;c.drawLine(*pol((x,y),70+190*k,a),*pol((x,y),110+260*k,a),P(TRAIT,22*(1-k)+2));c.drawLine(*pol((x,y),70+190*k,a),*pol((x,y),110+260*k,a),P(coul,13*(1-k)+1))
REEL=[0,.75,.99,1.65,2.2,3.75,4.35,5.2,6.4]
SCENE=[0,.62,.86,1.5,1.95,2.85,3.12,4.12,5.32]
def image_libre(t,tr,gr):return image(tr,gr,t)
def image(tr,gr,t=None):
    if t is None:t=float(np.interp(tr,REEL,SCENE))
    s=skia.Surface(W,H);c=s.getCanvas();cx,cy,z=camera(t);cx,cy,z=vise(t,cx,cy,z);decor(c,cx,cy,z,t)
    c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-cx,-cy)
    x,y=etat(t)[:2]
    if t<1.6:c.drawOval(skia.Rect(-210,-24,190,10),P('2c5a1a',a=110))
    if t>IMP:
        c.drawOval(skia.Rect(560,SOL-34,1230,SOL+66),P('6d3d22'));c.drawOval(skia.Rect(560,SOL-34,1230,SOL+66),P(TRAIT,8))
        q=random.Random(2)
        for i in range(9):
            a=q.uniform(0,360);p=(895+math.cos(math.radians(a))*330,SOL+16+math.sin(math.radians(a))*50);c.drawPath(courbe([p,(p[0]+math.cos(math.radians(a))*60+12,p[1]+14),(p[0]+math.cos(math.radians(a))*150,p[1]+math.sin(math.radians(a))*60)],False),P(TRAIT,8))
    elif t>3.12:
        k=clamp((t-3.12));w=90+230*k;c.drawOval(skia.Rect(895-w,SOL-10,895+w,SOL+36),P('4a2414',a=120))
    creature(c,t)
    if AILES:eclat(c,62,y-46,t-.62);eclat(c,108,y-46,t-.86)
    if t>IMP:
        u=t-IMP;q=random.Random(9)
        for i in range(26):
            a=q.choice([q.uniform(178,212),q.uniform(328,362)]);v=q.uniform(380,760);r=q.uniform(40,95);e=1-math.exp(-5*u);p=pol((895,SOL-10),v*e,a);r*=clamp(1-u/.8);al=255
            if r>4:c.drawCircle(p[0],p[1]*1,r*(.5+e*.8),P('c98f55',a=al));c.drawCircle(p[0]-8,p[1]-10,r*(.42+e*.7),P('f3cf95',a=al))
        for i in range(14):
            a=math.radians(q.uniform(205,335));v=q.uniform(600,1300);px=895+math.cos(a)*v*u;py=SOL-20+math.sin(a)*v*u+1500*u*u
            if py<SOL+10:c.save();c.translate(px,py);c.rotate(u*500+i*40);r=q.uniform(12,30);pp=courbe([(-r,-r*.6),(r*.8,-r),(r,r*.7),(-r*.7,r)]);c.drawPath(pp,P('a8683c'));c.drawPath(pp,P(TRAIT,5));c.restore()
        for i in range(4):
            a=u*330+i*90;px=1010+math.cos(math.radians(a))*120;py=SOL-300+math.sin(math.radians(a))*32
            st=skia.Path()
            for j in range(10):
                m=pol((px,py),24 if j%2==0 else 10,j*36-90);st.moveTo(*m) if j==0 else st.lineTo(*m)
            st.close();c.drawPath(st,P('ffd93b'));c.drawPath(st,P(TRAIT,5))
    c.restore()
    if 1.5<t<1.95 or 3.2<t<IMP:
        q=random.Random(int(t*30));v=t>3
        for i in range(22 if v else 12):
            X,Y,L=q.uniform(0,W),q.uniform(0,H),q.uniform(160,460)
            c.drawLine(X,Y,X+(20 if v else -L),Y-(L if v else -L*.5),P('ffffff',q.uniform(4,10),150))
    # textes
    for a,b,m in SOUS:
        if a<=tr<b:texte(c,m,W/2,1390,98,'ffffff',.8+.2*ressort(tr-a,4,14))
    if AILES and t>2.9 and 4.2<tr<4.6:
        texte(c,'90 KG',W/2,400,150,'ff4a3d',.6+.4*ressort(tr-4.2,4,10),-4)
    if AILES and t>2.9 and tr>=4.6 and t<IMP:
        alt=max(0,int(round(40*(1-((t-3.12)/(IMP-3.12))**2.1))));texte(c,f'{alt} M',W/2,400,150)
    if t>IMP+.12:
        e=ressort(t-IMP-.12,4,9);c.save();c.translate(W/2,420);c.scale(e,e);c.rotate(-5)
        for col,ep in(('ffffff',74),(TRAIT,58),('ff3b30',40)):c.drawLine(-95,-95,95,95,P(col,ep));c.drawLine(95,-95,-95,95,P(col,ep))
        c.restore()
    if IMP<=t<IMP+.05:c.drawRect(skia.Rect(0,0,W,H),P('ffffff',a=170))
    im=s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32)
    return np.clip(im+gr,0,255).astype(np.uint8)
def vise(t,cx,cy,z):
    """fin : la caméra fonce sur l'œil"""
    if not VISE:return cx,cy,z
    x,y,rot=etat(t)[:3];a=math.radians(rot);px,py=210,-168;return lerp(cx,x+px*math.cos(a)-py*math.sin(a),VISE),lerp(cy,y+px*math.sin(a)+py*math.cos(a)+30,VISE),z*(1+2.2*VISE)
def silhouette(c):
    global AILES
    AILES=False;c.save();c.translate(0,215);creature(c,0);c.restore()
def debut(u,vole,tombe,coupe,gr):
    """vole, tombe : instants où ces mots sont dits ; coupe : instant du bug"""
    global AILES,OEIL,VISE
    AILES=False;OEIL=None;VISE=0.;t=float(np.interp(u,[0,vole-.42,vole-.02,vole+.33,tombe,tombe+.16,coupe,coupe+1.2],[0,1.05,1.5,1.95,2.85,3.12,3.98,4.1]));return image(9,gr,t)
def fin(u,quelqu_un,zoom,gr):
    """quelqu_un : l'œil change ; zoom : la caméra fonce dessus"""
    global AILES,OEIL,VISE,BAT
    AILES=True;BAT=34;OEIL='parasite' if u>quelqu_un else None;VISE=.35*lisse(u,quelqu_un-.15,quelqu_un+.1)+.65*lisse(u,zoom,zoom+.45);return image(9,gr,float(np.interp(u,[-1,4.5],[1.96,2.37])))
