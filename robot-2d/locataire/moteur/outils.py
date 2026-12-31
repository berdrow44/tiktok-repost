"""Outils de dessin communs (Le Locataire). NE PAS MODIFIER."""
import os,sys,math,random,subprocess,numpy as np,cv2,skia
ICI=os.path.dirname(os.path.abspath(__file__));W,H=1080,1920;TRAIT="2a0d12"
def C(h,a=255): return skia.Color(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),int(a))
def lerp(a,b,k): return a+(b-a)*k
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def lisse(t,a,b):
    k=clamp((t-a)/(b-a)); return k*k*(3-2*k)
def ressort(t,f=5,d=6): return 0 if t<0 else 1-math.exp(-d*t)*math.cos(2*math.pi*f*t)
def P(coul,ep=0,a=255,flou=0,shader=None):
    p=skia.Paint(AntiAlias=True,Color=C(coul,a))
    if ep: p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(ep);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    if flou: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,flou))
    if shader: p.setShader(shader)
    return p
def grad(p0,p1,cs,pos=None): return skia.GradientShader.MakeLinear([skia.Point(*p0),skia.Point(*p1)],[C(c) for c in cs],pos)
def courbe(pts,ferme=True):
    b=skia.Path(); n=len(pts); b.moveTo(*pts[0])
    for i in range(n if ferme else n-1):
        g=(lambda j:pts[j%n]) if ferme else (lambda j:pts[max(0,min(n-1,j))])
        a,p,q,r=g(i-1),g(i),g(i+1),g(i+2)
        b.cubicTo(p[0]+(q[0]-a[0])/6,p[1]+(q[1]-a[1])/6,q[0]-(r[0]-p[0])/6,q[1]-(r[1]-p[1])/6,*q)
    if ferme:b.close()
    return b
def pol(p,L,deg): r=math.radians(deg);return(p[0]+L*math.cos(r),p[1]+L*math.sin(r))
def nuage(c,x,y,s,a=255):
    b=[(-150,10,70),(-70,-40,95),(40,-60,115),(140,-5,80),(0,20,100)]
    for dx,dy,r in b:c.drawCircle(x+dx*s,y+(dy+16)*s,r*s,P('a9cfe8',a=a))
    for dx,dy,r in b:c.drawCircle(x+dx*s,y+dy*s,r*s*.95,P('ffffff',a=a))
def grain(seed=1):
    r=np.random.default_rng(seed);g=r.normal(0,1,(H//2,W//2)).repeat(2,0).repeat(2,1);return(g*3.2).astype(np.float32)[...,None]
_tf=None;_mo=None
def police():
    global _tf
    if _tf is None:_tf=skia.Typeface.MakeFromFile(ICI+'/gras.ttf')
    return _tf
def texte(c,s,x,y,t,coul='ffffff',ech=1,rot=0):
    f=skia.Font(police(),t);w=f.measureText(s)
    if w>930:t=t*930/w;f=skia.Font(police(),t);w=f.measureText(s)
    c.save();c.translate(x,y);c.rotate(rot);c.scale(ech,ech)
    c.drawString(s,-w/2+5,8,f,P('000000',t*.24,120,6));c.drawString(s,-w/2,0,f,P('000000',t*.22));c.drawString(s,-w/2,0,f,P(coul));c.restore()
def mono(c,s,x,y,t,coul='e8ecf2',centre=True):
    global _mo
    if _mo is None:_mo=skia.Typeface.MakeFromFile(ICI+'/mono.ttf')
    f=skia.Font(_mo,t*.92);w=f.measureText(s)
    if centre and w>1000:f=skia.Font(_mo,t*.92*1000/w);w=1000
    X=x-(w/2 if centre else 0);c.drawString(s,X,y,f,P('000000',14));c.drawString(s,X,y,f,P(coul))
def cl(x,a=0.,b=1.):return max(a,min(b,x))
def li(t,a,b):k=cl((t-a)/(b-a));return k*k*(3-2*k)
def bosse_plate(a,cx,cy,r,f):
    """gonfle (f>0) ou creuse localement"""
    H,W=a.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);dx,dy=X-cx,Y-cy;d=np.sqrt(dx*dx+dy*dy)/r;k=np.where(d<1,1-f*(1-d*d)**2,1).astype(np.float32)
    return cv2.remap(a,cx+dx*k,cy+dy*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
SOL=2700;EDGE=330
def prairie(c,cx,cy,z,t):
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
def eclat(c,x,y,s,coul='fff3a0'):
    if not 0<=s<.22:return
    k=s/.22
    for i in range(12):
        a=i*30+8;c.drawLine(*pol((x,y),70+190*k,a),*pol((x,y),110+260*k,a),P(TRAIT,22*(1-k)+2));c.drawLine(*pol((x,y),70+190*k,a),*pol((x,y),110+260*k,a),P(coul,13*(1-k)+1))
def penche(a,base,amp,p=2.):
    """courbe tout ce qui est au-dessus de 'base', de plus en plus vers le haut"""
    h,w=a.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(np.float32);u=np.clip((base-Y)/base,0,1)**p
    return cv2.remap(a,X-amp*u,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def lum(a,teinte,g,gam=1.25,sat=.45):
    r=np.clip(a[...,:3],0,255)/255;l=(r@np.float32([.3,.59,.11]))[...,None];r=(l*(1-sat)+r*sat)**gam*np.float32(teinte)*g*255
    return np.dstack([r,a[...,3]])
def colle(f,a,x,y,s,flou=.8):
    """bas-centre du calque en (x,y)"""
    h,w=a.shape[:2];p=a.copy();p[...,:3]*=p[...,3:]/255
    if s<.7:p=cv2.GaussianBlur(p,(0,0),.42/s)
    q=cv2.warpAffine(p,np.float32([[s,0,x-w*s/2],[0,s,y-h*s]]),(W,H),flags=cv2.INTER_LINEAR);q=cv2.GaussianBlur(q,(0,0),flou);return f*(1-q[...,3:]/255)+q[...,:3]
def fente(c,l,h,coul):
    p=skia.Path();p.moveTo(0,-h);p.quadTo(l*2,0,0,h);p.quadTo(-l*2,0,0,-h);p.close();c.drawPath(p,P(coul))
def dans_rond(c,r):
    q=skia.Path();q.addCircle(0,0,r);c.clipPath(q,skia.ClipOp.kIntersect,True)
def sceau(c,x,y,R,coul='e4e9f2',fond=None,rouge=None,v='A'):
    c.save();c.translate(x,y);c.scale(R/300,R/300)
    if v=='A':      # la cage : un anneau, deux barreaux, une pupille
        c.drawCircle(0,0,272,P(coul,52));c.save();dans_rond(c,262)
        for b in(-128,128):c.drawRect(skia.Rect(b-23,-300,b+23,300),P(coul))
        c.restore();fente(c,54,178,coul)
    elif v=='B':    # l'oeil : disque plein, pupille découpée, anneau
        c.saveLayer(None,None);c.drawCircle(0,0,272,P(coul,50));c.drawCircle(0,0,196,P(coul));k=P('000000');k.setBlendMode(skia.BlendMode.kClear)
        p=skia.Path();p.moveTo(0,-176);p.quadTo(104,0,0,176);p.quadTo(-104,0,0,-176);p.close();c.drawPath(p,k);c.restore()
    else:           # la patte : trois doigts et une paume fendue
        c.drawCircle(0,0,272,P(coul,52));c.saveLayer(None,None);k=P('000000');k.setBlendMode(skia.BlendMode.kClear)
        for a in(-38,0,38):c.save();c.translate(0,70);c.rotate(a);c.drawOval(skia.Rect(-36,-236,36,-118),P(coul));c.restore()
        c.drawCircle(0,70,94,P(coul));p=skia.Path();p.moveTo(0,-14);p.quadTo(46,70,0,154);p.quadTo(-46,70,0,-14);p.close();c.drawPath(p,k);c.restore()
    c.restore()
def vhs0(a,i,fort=1.):
    r=np.random.default_rng(i);b=cv2.resize(a,(540,960),interpolation=cv2.INTER_AREA);y=cv2.cvtColor(b,cv2.COLOR_RGB2YCrCb).astype(np.float32)
    y[...,0]=cv2.GaussianBlur(y[...,0],(5,1),1.1);cc=cv2.GaussianBlur(y[...,1:],(31,1),8);y[...,1:]=np.roll(cc,6,1)
    y[...,0]+=.35*(y[...,0]-np.roll(y[...,0],3,1))
    n=r.normal(0,1,(960,270)).repeat(2,1);y[...,0]+=n*13*fort;y[...,1:]+=cv2.resize(r.normal(0,1,(240,68,2)).astype(np.float32),(540,960))*9*fort
    d=(cv2.GaussianBlur(r.normal(0,1,(960,1)).astype(np.float32),(1,9),2)[:,0]*2.2*fort)
    band=(i*13)%1300-150
    rows=np.arange(960);d+=np.exp(-((rows-band)/22.)**2)*r.uniform(8,26);d[930:]+=r.uniform(20,60)*np.linspace(0,1,30)
    mx=(np.arange(540)[None,:]+d[:,None]).astype(np.float32);my=np.repeat(rows[:,None],540,1).astype(np.float32)
    y=cv2.remap(y,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=np.exp(-((rows-band)/16.)**2)[:,None]*(r.random((960,540))>.82);y[...,0]+=m*150
    o=cv2.cvtColor(np.clip(y,0,255).astype(np.uint8),cv2.COLOR_YCrCb2RGB);o=cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32)
    o[::4]*=.72;o[1::4]*=.86
    g=np.linspace(-1,1,H)[:,None]**2*.45+np.linspace(-1,1,W)[None]**2*.35
    return np.clip(o*(1-g)[...,None]*1.32*r.uniform(.94,1.04)+5,0,255).astype(np.uint8)
w,h=540,960
Y,X=np.mgrid[0:h,0:w].astype(np.float32)
def alea(t,s,f):                      # mouvement lisse pseudo-aléatoire
    return sum(math.sin(t*f*k+s*(3.1+k))/k**.8 for k in(1,1.7,2.9,4.3))/2.2
def telephone(f,t,i,u,s=1.,panique=0.,torch=True,expo=1.,ray=330):
    """f 540x960 ; u avancement du plan ; s graine ; panique 0..1 = tremblement"""
    r=np.random.default_rng(i*7+3);am=7+20*panique
    dx,dy=am*alea(t,s,2.1)+r.normal(0,.5+2*panique),am*1.2*alea(t,s+5,1.8)+r.normal(0,.6+2*panique);rot=1.3*alea(t,s+9,1.3)*(1+panique)+1.2
    z=1.11+.03*panique
    if u>.45:z+=.10*min(1,(u-.45)/.12)                      # petit zoom numérique saccadé
    M=cv2.getRotationMatrix2D((w/2,h/2),rot,z);M[0,2]+=dx;M[1,2]+=dy
    f=cv2.warpAffine(np.clip(f,0,255).astype(np.float32),M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if torch:                                              # le faisceau suit la main avec un retard
        lx,ly=w/2+34*alea(t-.18,s,2.1),h*.46+44*alea(t-.18,s+5,1.8);d=np.sqrt((X-lx)**2+((Y-ly)*.8)**2)/ray;f=f*(expo*(1.08/(1+d**4)+.03))[...,None];f=255*(1-np.exp(-f/190))*.98   # blancs jamais brûlés
    flou=max(0,1-abs(t*1.0%2.7-.35)/.28)*2.6+1.2*panique*abs(alea(t,s+2,5))   # autofocus qui cherche
    if flou>.15:f=cv2.GaussianBlur(f,(0,0),flou)
    v=(alea(t,s,2.1)-alea(t-.034,s,2.1))*am*z
    if abs(v)>1.2:n=int(min(11,abs(v)*2))|1;f=cv2.blur(f,(n,1))
    f=f*(1+.05*alea(t,s+4,6))+5
    l=f.mean(2,keepdims=True);b=r.normal(0,1,(h,w,1))*(5.5+5*np.exp(-l/45));c=cv2.resize(r.normal(0,1,(h//5,w//5,3)).astype(np.float32),(w,h))*6.5*np.exp(-l/60)
    f=np.clip(f+b+c,0,255).astype(np.uint8)
    ok,j=cv2.imencode('.jpg',f[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,34+(i%9==0)*14]);f=cv2.imdecode(j,1)[...,::-1]   # compression de messagerie
    f=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_CUBIC);return f
def fabrique(images,debut,amount,sortie,seed=0):
    enc=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-c:v','mpeg4','-q:v','4','-g','999','-bf','0','-sc_threshold','1000000000','-bsf:v',f"noise=amount='if(lt(n,{debut}),1000000000,{amount})'",'-f','avi',sortie]
    enc.remove('-nostdin')
    subprocess.run(enc,input=b''.join(cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA).tobytes() for x in images),check=True,timeout=40)
    d=subprocess.run(['ffmpeg','-nostdin','-v','quiet','-err_detect','ignore_err','-flags','+output_corrupt','-ec','0','-i',sortie,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,timeout=40).stdout
    n=len(d)//(w*h*3);return np.frombuffer(d[:n*w*h*3],np.uint8).reshape(n,h,w,3)
BANDE=[(120,8,10),(190,18,20),(226,176,160),(150,12,14),(215,30,26),(238,200,186),(86,4,6)]
def ver(t,h,w,n=7.,v=1.5):
    """motif du parasite : bandes vertes, crème et brunes qui pulsent (comme le vrai Leucochloridium)"""
    Y=np.mgrid[0:h,0:w][0]/h;X=np.mgrid[0:h,0:w][1]/w;p=(Y*n+.35*np.sin(X*math.pi)-t*v+.5*np.sin(t*7+Y*5))%7;i=np.floor(p).astype(int);f=np.clip((p-i-.75)/.25,0,1)[...,None];c=np.float32(BANDE);return c[i]*(1-f)+c[(i+1)%7]*f
def oeil(a,x,y,r,t,force,pup=.34,fx=1.):
    """les bandes passent derrière l'iris"""
    if force<=0:return a
    x0,y0,R=int(x-r*1.3),int(y-r*1.3),int(r*2.6);z=a[y0:y0+R,x0:x0+R]
    if z.shape[0]<R or z.shape[1]<R:return a
    Yy,Xx=np.mgrid[0:R,0:R].astype(np.float32);d=np.hypot((Xx-R/2)/fx,Yy-R/2)/r;m=np.clip((1-d)*7,0,1)*(1-np.clip((pup-d)*12,0,1))*force
    l=z[...,:3].mean(2,keepdims=True)/110;b=ver(t,R,R,6)*(.55+.45*np.clip(l,0,1.5));z[...,:3]=z[...,:3]*(1-m[...,None])+b*m[...,None];return a
def pose(f,a,x,y,s,teinte,g,gam=1.2,sat=.45,flou=1.,ombre=.8,larg=90):
    """(x,y) = bas-centre du calque"""
    b=lum(a,teinte,g,gam,sat)
    if ombre and y<H:
        y0,y1=max(0,int(y-60)),min(H,int(y+60));Y,X=np.mgrid[y0:y1,0:W].astype(np.float32);f[y0:y1]*=(1-ombre*np.exp(-(((X-x)/larg)**2+((Y-y+3)/16)**2)))[...,None]
    return colle(f,b,x,y,s,flou)
def bosse(a,x,y,r,f):
    """gonfle sous la peau, alpha compris"""
    h,w=a.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(np.float32);d=((X-x)**2+(Y-y)**2)/r**2;k=1-f*np.clip(1-d,0,1)**2;return cv2.remap(a,x+(X-x)*k,y+(Y-y)*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def tire(a,y0,y1,k):
    '''allonge le calque entre y0 et y1 (cou et torse) ; la tête monte sans se déformer'''
    if k<=0:return a
    d=int((y1-y0)*k);h,w=a.shape[:2];y=np.arange(h+d,dtype=np.float32);src=np.where(y<y0,y,np.where(y<y1+d,y0+(y-y0)*(y1-y0)/(y1-y0+d),y-d));m=np.clip((y-y0)/(y1-y0+d),0,1);f=1+.26*min(1,k)*np.sin(np.pi*m)**1.0
    X=np.arange(w,dtype=np.float32)[None];cx=w*.5-5;return cv2.remap(a,(cx+(X-cx)*f[:,None]).astype(np.float32),np.repeat(src[:,None],w,1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def calque(g):s=skia.Surface(W,H);g(s.getCanvas());return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)
def vhs(f,i,k):
    o=vhs0(f,i,k);y=o.astype(np.float32).mean(2)
    if k>2:return np.clip(np.stack([y*1.02,y,y*.97],2),0,255).astype(np.uint8)
    q=cv2.cvtColor(o,cv2.COLOR_RGB2YCrCb);q[...,1:]=cv2.blur(q[...,1:],(17,17));return cv2.cvtColor(q,cv2.COLOR_YCrCb2RGB)
def bandes(c,p,y0,y1,t,k=1.,n=5.5,x0=-900,x1=900):
    """remplit un tracé avec les bandes du ver, qui défilent"""
    c.save();c.clipPath(p,skia.ClipOp.kIntersect,True);h=(y1-y0)/n;o=(t*2.4)%7
    for i in range(-8,int(n)+9):
        c.drawRect(skia.Rect(x0,y0+(i+o)*h,x1,y0+(i+o+1)*h+1),P(('c81e26','6e0c14','ffdcd0','9c121c','e2433a','ffeee6','430810')[i%7],a=int(255*k)))
    c.restore()
def forme(c,p,cs,y0,y1,ep=9):q=courbe(p);c.drawPath(q,P('ffffff',shader=grad((0,y0),(0,y1),cs)));c.drawPath(q,P(TRAIT,ep));return q
def oeil_rond(c,x,y,r,e,peau='e9ba82'):
    """oeil mignon tout fait : e = mou (paupière tombante), regard (vers le spectateur), ver (bandes rouges)"""
    k=r/29;c.drawCircle(x,y,r,P('ffffff'));c.drawCircle(x,y,r,P(TRAIT,7*k));g=e['regard'];u=e['mou']
    c.drawCircle(x+6*k*(1-g),y+(2+9*u)*k,13*k,P('000000'));c.drawCircle(x+(10-6*g)*k,y+(-4+9*u)*k,4*k,P('ffffff'))
    if u>.2:
        c.save();c.clipRect(skia.Rect(x-r*1.5,y-r*1.5,x+r*1.5,y+(-32+34*u)*k));c.drawCircle(x,y,r,P(peau));c.drawCircle(x,y,r,P(TRAIT,7*k));c.restore();c.drawLine(x-27*k,y+(-32+34*u)*k,x+27*k,y+(-32+34*u)*k,P(TRAIT,6*k))
def tire_cou(a,cou,d):
    """personne habillée : la tête monte de d pixels et seul le cou s'allonge ; les vêtements ne bougent pas. cou = [bas du menton, base du cou, bord gauche, bord droit]"""
    d=int(d)
    if d<=0:return a
    y0,y1,x0,x1=[int(v) for v in cou];h,w=a.shape[:2];o=np.zeros((h+d,w,a.shape[2]),a.dtype);o[d+y0:]=a[y0:]
    hd=36;n=y1-y0+d+hd;my=np.repeat(np.linspace(y0+3,y1,n,dtype=np.float32)[:,None],w,1);v=np.linspace(0,1,n,dtype=np.float32)[:,None]
    X=np.arange(w,dtype=np.float32)[None];c=(x0+x1)/2;l=(x1-x0)/2*(1-.13*np.sin(np.pi*v));mx=(c+(X-c)/(l/((x1-x0)/2))).astype(np.float32)
    g=cv2.remap(a,np.clip(mx,x0+4,x1-4),my,cv2.INTER_LINEAR).astype(np.float32);bord=np.clip((l-np.abs(X-c))/5,0,1);rel=np.clip(np.abs(X-c)/l,0,1);g[...,:3]*=((1-.42*rel**4)*(1-.35*np.exp(-v*9)))[...,None]
    m=(bord*np.clip((1-v)*n/26,0,1))[...,None];g[...,3]=255 if a.dtype==np.uint8 or a.max()>2 else 1
    z=o[y0-hd:y0-hd+n].astype(np.float32);al=z[...,3:]/g[...,3:].max();na=m+al*(1-m);z[...,:3]=np.where(na>0,(g[...,:3]*m+z[...,:3]*al*(1-m))/np.maximum(na,1e-4),0);z[...,3:]=na*g[...,3:].max();o[y0-hd:y0-hd+n]=z.astype(a.dtype)
    t=a[:y0+8].astype(np.float32);k=np.clip((y0+5-32*np.clip(np.abs(X-c)/((x1-x0)/2),0,1.6)**2.6-np.arange(y0+8,dtype=np.float32)[:,None])/7,0,1);b=o[:y0+8].astype(np.float32);M=g[...,3].max();ta=t[...,3:]/M*k[...,None];ba=b[...,3:]/M;na=ta+ba*(1-ta);b[...,:3]=np.where(na>0,(t[...,:3]*ta+b[...,:3]*ba*(1-ta))/np.maximum(na,1e-4),0);b[...,3:]=na*M;o[:y0+8]=b.astype(a.dtype)
    return o
