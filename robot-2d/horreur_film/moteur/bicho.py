# bicho.py : emu desenhado em vetor, com corrida, pescoco de mola e cara de bobo
from ator import *
PEN=('#54404E','#7C6270','#34262F'); PES=('#D8BC98','#A88A6C')
def penas(c,x,y,rx,ry,t,sem=0,n=26,cor=PEN,rab=1):
    """corpo peludo: contorno em mechas que balancam, mais mechas por dentro"""
    P=[]
    for i in range(n*2):
        a=2*math.pi*i/(n*2); k=1.0 if i%2 else 1.13+.05*math.sin(i*2.7+sem)+.035*math.sin(t*5+i*.9+sem); b=.10 if i%2==0 else 0; r=1+(.24*rab*max(0,-math.cos(a))**3); P.append((x+rx*k*r*math.cos(a)-b*rx*.6,y+ry*k*math.sin(a)+(.10*ry if i%2==0 and math.sin(a)>-.2 else 0)))
    q=cur(P,True,.55); c.drawPath(q,F(cor[0],1,gl((x,y-ry),(x,y+ry),[cor[1],cor[0],cor[2]],[0,.5,1]))); c.save(); c.clipPath(q,doAntiAlias=True)
    for j in range(5):
        for i in range(9): u=-.95+i*.235+(j%2)*.11; v=-.70+j*.34; X=x+u*rx; Y=y+v*ry; w=.03*math.sin(t*5+i+j*2+sem); traco(c,[(X+.10*rx,Y-.02),(X,Y+.05*ry+w*.3),(X-.17*rx,Y+.22*ry+w)],[.012,.026,.005],cor[2] if (i+j)%3 else cor[1],.75,8)
    c.restore(); c.drawPath(q,S(E*.95))
def emu(c,t,fs=0.,run=0.,cab=(0,0),inc=0.,bico=0.,olho_='anel',g=(0,0),pu=.030,sobr_=None,sem=0,chapeu_=None,agacha=0.,bob=0.):
    """origem no chao, olhando para +x"""
    b=run*.10*math.cos(4*math.pi*fs)+.015*math.sin(t*2.2+sem)+agacha*.25+bob; by=-1.30+b; R=[]
    for k in (1,0):   # pernas (a de tras primeiro)
        ph=(fs+.5*k)%1; an=2*math.pi*ph; hx_=-.02+(.10 if k==0 else -.08); hp=(hx_,by+.26); alc=.62*run
        if run>.02: ft=np.array([alc*math.cos(an)+.05,-(.42*run)*max(0,-math.sin(an))**.8]) 
        else: ft=np.array([.0,0.])
        ft=ft*min(run*3,1)+np.array([.12 if k==0 else -.12,0])*(1-min(run*3,1)); ti=(-.5 if math.sin(an)<-.15 and run>.1 else 0); J,B=ik(hp,ft-[0,.05],.56,.58,1); esc=PES[1] if k else PES[0]
        for w,cr in ((.135,TR),(.080,esc)): c.drawPath(cur([hp,tuple(J),tuple(B)],False,.35),S(w,cr))
        c.save(); c.translate(float(B[0]),float(B[1])); c.rotate(math.degrees(ti)*-1.6 if ti else 0)
        for w,cr in ((.105,TR),(.055,esc)):
            for d in ((.25,.045),(.19,-.030),(-.13,.03)): c.drawLine(0,0,d[0],d[1]+.01,S(w,cr))
        c.restore()
        if k: penas(c,-.05,by,.64,.43,t,sem)
    # pescoco e cabeca
    lag=.05*math.sin(t*3.1+sem)+run*.07*math.sin(4*math.pi*fs+1.2); n0=np.array([.40,by-.18]); hd=np.array([.78+cab[0]+lag,by-1.18+cab[1]+.02*math.sin(t*2.7+sem)]); m1=n0*.62+hd*.38+np.array([.16,.10]); m2=n0*.25+hd*.75+np.array([-.02,.14]); L=[tuple(n0-[.10,-.12]),tuple(m1),tuple(m2),tuple(hd)]
    for W_,cr in (([.44,.27,.20,.19],TR),([.355,.185,.115,.105],PEN[0])): traco(c,L,W_,cr,1,40)
    traco(c,[L[1],L[2],L[3]],[.03,.105,.095],'#3E9CE0',.95,24); [traco(c,[(L[1][0]-.02+i*.03,L[1][1]+.12-i*.02),(L[1][0]-.05+i*.03,L[1][1]+.24-i*.02)],[.02,.004],PEN[2],.8,6) for i in range(-2,3)]
    c.save(); c.translate(*map(float,hd)); c.rotate(inc+run*4*math.sin(4*math.pi*fs+.5)); 
    for i in range(7): a=math.radians(-150+i*17); l=.20+.05*math.sin(i*2.1+sem)+.02*math.sin(t*7+i); traco(c,[(.13*math.cos(a),-.03+.13*math.sin(a)),(l*1.35*math.cos(a)-.03,-.05+l*1.35*math.sin(a))],[.05,.008],TR,1,6)
    ab=bico*.5; hd_=el(0,0,.200,.170); c.drawPath(pol([(.10,.03),(.42,.075+ab*.32),(.36,.13+ab*.36),(.08,.13)]),F('#4E4048')); c.drawPath(pol([(.10,.03),(.42,.075+ab*.32),(.36,.13+ab*.36),(.08,.13)]),S(.026)); 
    if bico>.15: c.drawPath(pol([(.12,.03),(.34,.03),(.33,.08+ab*.22),(.12,.08)]),F('#B2485A'))
    c.drawPath(hd_,F('#5E6E80',1,gl((0,-.18),(0,.18),['#7CC4F4','#3E8CCC','#245480'],[0,.5,1]))); c.drawPath(hd_,S(E*.9)); q=cur([(.10,-.09),(.28,-.065),(.47,.035),(.44,.075),(.26,.055),(.10,.055)],True,.8); c.drawPath(q,F('#6B5A60',1,gl((0,-.08),(0,.08),['#93828A','#564850'],None))); c.drawPath(q,S(.028)); c.drawPath(el(.25,-.018,.014,.008),F(TR))
    k=1.18
    for x,z in ((.155,.86),(-.020,1.0)):   # os dois olhos do lado de ca
        c.save(); c.translate(x,-.095); c.scale(k*z,k*z); olho(c,olho_,0,0,1 if x>.1 else -1,g,0,1.0,pu); c.restore()
        if sobr_ is not None: sobr(c,x,-.27+sobr_[0],1 if x>.1 else -1,sobr_[1])
    if chapeu_: c.save(); c.translate(-.02,-.16); c.rotate(-7); c.scale(.52,.52); HAT[chapeu_](c,D(vira=0,hp=2)); c.restore()
    c.restore()
class Emu:
    """P=[(q,(x,y),curva)]; K={q:dict(cab=(dx,dy),inc,bico,ag)}; caras=[(q,dict(olho_,g,pu,sobr_))]"""
    def __init__(s,P,K=None,caras=None,q0=0,q1=0,U=.72,dir=1,sem=0,chapeu=None,chao=None,passo=2.3,f=3.0,z=0.):
        s.q0=q0-20; s.n=q1-s.q0+4; Q_=np.arange(s.n)+s.q0; KP=None if callable(P) else [(p[0],np.r_[np.array(p[1],float),0][:3],p[2] if len(p)>2 else 'ease') for p in P]; s.W=np.array([P(max(q,q0-2)) if KP is None else (CM.entre(KP,q,1,.0) if len(KP)>1 else KP[0][1]) for q in Q_],float); V=np.gradient(s.W,axis=0)*30; s.vel=np.hypot(V[:,0],V[:,1]); s.V=V; s.fase=np.cumsum(s.vel/30/passo)+sem*.37; s.run=np.clip(np.convolve(np.pad(s.vel,3,mode='edge'),np.ones(7)/7,'valid')/3.2,0,1); K=K or {q0:{}}
        A=lambda k,pad,**m: mola(alvo(K,k,s.q0,s.n,pad,4),**m); s.cab=A('cab',(0,0),f=f,z=.38,r=-.8); s.inc=A('inc',0,f=f*1.1,z=.40,r=-.5)[:,0]; s.bi=A('bico',0,f=5,z=.5,r=0)[:,0]; s.ag=A('ag',0,f=f,z=.42,r=-.6)[:,0]; s.pu=alvo(K,'pula',s.q0,s.n,0,4)[:,0]; s.caras=caras or [(q0,{})]; s.U=U; s.dir=dir; s.sem=sem; s.ch=chapeu; s.chao=chao; r=random.Random(sem); s.pis=[q0+r.randint(8,60)+k*r.randint(46,80) for k in range(12)]
    def desenha(s,Q,q,**k):
        i=int(np.clip(q-s.q0,0,s.n-1)); m=Mat(q,s.W[i],s.U); dx=float(np.dot(s.V[i],m.dir)); d=s.dir if s.vel[i]<.4 else (1 if dx>0 else -1); f={}
        for a,c_ in s.caras:
            if q>=a: f=dict(c_)
        if any(a<=q<a+3 for a in s.pis): f['olho_']='fecho'
        frente=1-min(1,abs(dx)/(s.vel[i]+1e-6)) if s.vel[i]>.4 else 0; est=1-.35*frente
        def fn(c): c.save(); c.scale(d*est,1); emu(c,q/30.,s.fase[i],s.run[i],tuple(s.cab[i]),float(s.inc[i]),float(max(0,s.bi[i])),sem=s.sem,chapeu_=s.ch,agacha=float(s.ag[i]),**f); c.restore()
        return sprite(Q,q,s.W[i]+[0,0,float(s.pu[i])],s.U,fn,(-1.6,1.9,-3.9,.4),chao=s.chao if s.chao is not None else s.W[i][2],mat=None,**k)
def bando(n,area,vel,q0,q1,sem=1,U=.70,caras=None):
    """bando: area=(x0,x1,y0,y1) no quadro q0; vel=(vx,vy) m/s, com variacao"""
    r=random.Random(sem); L=[]
    for j in range(n):
        x,y=r.uniform(*area[:2]),r.uniform(*area[2:]); k=r.uniform(.86,1.14); vx,vy=vel[0]*k,vel[1]*k+r.uniform(-.4,.4); a=r.uniform(0,6); L.append(Emu(lambda q,x=x,y=y,vx=vx,vy=vy,a=a:(x+vx*(q-q0)/30,y+vy*(q-q0)/30+.5*math.sin((q-q0)/30*1.3+a),0),{q0:dict(cab=(r.uniform(-.1,.15),r.uniform(-.1,.2)))},[(q0,r.choice((dict(pu=.026),dict(pu=.036),dict(olho_='meio'),dict(pu=.022,g=(.4,.2)))))],q0,q1,U=U*r.uniform(.9,1.1),sem=j+sem*50))
    return L
def poeira(Q,q,P,U,q0,n=7,r=(.25,.9),vida=26,cor=('#C98A56','#E8B47C','#FFE0B0'),vx=0.,vz=.7,seed=0,alfa=.7,cont=None,prof=True):
    """bolas de poeira no mundo. P=(x,y,z) ou funcao(q); cont=(a,b): solta sem parar entre a e b"""
    L=[]; g=random.Random(seed); R=range(q0,min(q,cont[1] if cont else q0)+1,3 if cont else 1)
    for k in R:
        for j in range(n if not cont else 2):
            rr=random.Random(seed*991+k*37+j); t=(q-k)
            if t<0 or t>vida*rr.uniform(.7,1.2): continue
            u=t/vida; p0=np.array(P(k) if callable(P) else P,float); s=1-math.exp(-t*.13); w=p0+np.array([rr.uniform(-1,1)*1.1*s*U+vx*t/30,rr.uniform(-.5,.5)*s*U,rr.uniform(.1,1)*vz*s*U]); a,z,f=proj(q,w)
            if z<.4: continue
            ra=(r[0]+(r[1]-r[0])*s)*rr.uniform(.6,1.2)*U*f/z; al=alfa*min(1,t/2+.4)*max(0,1-u)**1.2
            if prof and getattr(Q,'z',None) is not None: xi,yi=int(np.clip(a[0]*Q.e,0,Q.W-1)),int(np.clip(a[1]*Q.e,0,Q.H-1)); al*=float(np.clip((Q.z[yi,xi]-z+.6)/.4,0,1))
            L.append((float(a[0]),float(a[1]),ra,rr.uniform(.35,.95),al))
    Q.nuvem(L,cor,esc=.5,amp=.45,macio=.5,seed=seed) if L else None
