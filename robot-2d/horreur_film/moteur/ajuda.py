# ajuda.py : objetos e efeitos 2D comuns (texto, balao de susto, confete, relogio, moedas, saco, fumaca)
from bicho import *; from functools import lru_cache
def uma(f): return lru_cache(None)(f)
@lru_cache(None)
def fonte(): import fontes; return fontes.skia_letreiro()
def letra(c,s,x,y,t,cor='#FFF',borda='#1A1420',esp=.16,ancora=.5,alfa=1.,larg=None):
    ft=skia.Font(fonte(),t); w=ft.measureText(s)
    if larg and w>larg: t*=larg/w; ft=skia.Font(fonte(),t); w=larg
    b=skia.TextBlob.MakeFromString(s,ft); h=t*.36
    if esp: c.drawTextBlob(b,x-w*ancora,y+h,S(t*esp,borda,alfa))
    c.drawTextBlob(b,x-w*ancora,y+h,F(cor,alfa)); return w
def salta(t,a=.9,z=.45,w=.75): return 1-a*math.exp(-t*z)*math.cos(t*w) if t>=0 else 0.
def cabe(x,txt,t,larg=None,folga=34.):
    """segura o letreiro inteiro dentro da tela enquanto o alvo dele estiver por perto"""
    m=skia.Font(fonte(),t).measureText(txt); m=min(m,larg)/2 if larg else m/2; m+=t*.08+folga
    return float(np.clip(x,m,1080-m)) if m<540 and -m<x<1080+m else float(x)
def exclama(Q,q,P,q0,cor='#E8322E',txt='!',esc=1.,dur=26):
    t=q-q0
    if not 0<=t<dur: return
    p,z,f=proj(q,P); k=salta(t)*esc*f/z*.42*min(1,(dur-t)/5); X=cabe(p[0],txt,k) if len(txt)>1 and k>1 else float(p[0]); Q.pinta(lambda c:(c.save(),c.translate(X,float(p[1])),c.scale(k,k),c.rotate(6*math.sin(t*.5)*math.exp(-t*.12)),letra(c,txt,0,0,1.0,cor),c.restore()))
def titulo(Q,q,q0,q1,txt,P=None,xy=None,t=190,cor='#FFD23E'):
    """texto grande que salta. P no mundo ou xy na tela"""
    if not q0<=q<q1: return
    k=salta(q-q0,.7,.35,.55); a=min(1,(q1-q)/6); p=proj(q,P)[0] if P is not None else xy; X=cabe(p[0],txt,t*k,900*k); Q.pinta(lambda c:(c.save(),c.translate(X,float(p[1])),c.scale(k,k),letra(c,txt,0,0,t,cor,larg=900),c.restore()),alfa=a)
def confete(Q,q,q0,P,n=70,esp=(3.,2.),sobe=2.6,seed=1,dur=110,cai=True):
    """papel picado: estoura de P e desce balancando"""
    t=q-q0
    if t<0 or t>dur: return
    r=random.Random(seed); L_=[]; P=P(q0) if callable(P) else P
    for j in range(n):
        a=r.uniform(-2.7,-.45); v=r.uniform(.35,1.); s=1-math.exp(-t*.07); w=(P[0]+math.cos(a)*v*s*esp[0]+.10*math.sin(t*.17+j),P[1]+r.uniform(-1,1)*esp[1]*s,P[2]-math.sin(a)*v*s*sobe-.00055*t*t); p,z,f=proj(q,w)
        if z>.4: L_.append((p,f/z*.040,t*.3+j,r.choice(('#FFD23E','#E8322E','#3E8AE0','#FFFFFF','#4CB86A','#FF8AB0')),max(0,min(1,(dur-t)/20))))
    Q.pinta(lambda c:[(c.save(),c.translate(float(p[0]),float(p[1])),c.rotate(a*50),c.scale(1,abs(math.cos(a))+.15),c.drawRect(skia.Rect.MakeLTRB(-w,-w*.6,w,w*.6),F(cr,al)),c.restore()) for p,w,a,cr,al in L_])
def relogio(c,x,y,r,min_=0.,ang=0,cor='#E8B83E',seg=None):
    """relogio de bolso; min_ em minutos (0..60)"""
    c.save(); c.translate(x,y); c.rotate(ang); c.drawPath(ret(-r*.10,-r*1.30,r*.10,-r*.92),F(cor)); c.drawPath(ret(-r*.10,-r*1.30,r*.10,-r*.92),S(r*.06)); c.drawCircle(0,-r*1.45,r*.20,S(r*.17)); c.drawCircle(0,-r*1.45,r*.20,S(r*.08,cor)); q=el(0,0,r,r); c.drawPath(q,F(cor,1,gl((-r,-r),(r,r),['#FFE9A0','#E8B83E','#9A6A1E'],None))); c.drawPath(q,S(r*.07)); g=el(0,0,r*.80,r*.80); c.drawPath(g,F('#FFFBEF',1,gl((0,-r),(0,r),['#FFFFFF','#F0E4CC'],None))); c.drawPath(g,S(r*.035,'#7A5420'))
    if min_: a=360*min_/60; p_=skia.Path(); p_.moveTo(0,0); p_.arcTo(skia.Rect.MakeLTRB(-r*.70,-r*.70,r*.70,r*.70),-90,min(a,359.9),False); p_.close(); c.drawPath(p_,F('#E8322E',.55))
    for i in range(12): a=i*math.pi/6; k=.60 if i%3 else .54; c.drawLine(math.sin(a)*r*k,-math.cos(a)*r*k,math.sin(a)*r*.70,-math.cos(a)*r*.70,S(r*(.045 if i%3 else .08)))
    a=2*math.pi*min_/60; c.drawLine(0,0,math.sin(a)*r*.60,-math.cos(a)*r*.60,S(r*.075)); c.drawLine(0,0,math.sin(a/12)*r*.36,-math.cos(a/12)*r*.36,S(r*.10)); 
    if seg is not None: a=2*math.pi*seg/60; c.drawLine(-math.sin(a)*r*.15,math.cos(a)*r*.15,math.sin(a)*r*.66,-math.cos(a)*r*.66,S(r*.035,'#E8322E'))
    c.drawCircle(0,0,r*.07,F(TR)); c.drawPath(cur([(-r*.55,-r*.30),(-r*.38,-r*.52),(-r*.12,-r*.64)]),S(r*.07,'#FFFFFF',.8)); c.restore()
def saco(c,x,y,k=1.,ang=0,txt='$',cor=('#E8C084','#C8965A','#8E6236'),esm=0.):
    c.save(); c.translate(x,y); c.rotate(ang); c.scale(k*(1+esm*.5),k*(1-esm)); q=cur([(-.10,-.44),(-.20,-.26),(-.40,.02),(-.40,.30),(-.18,.42),(.18,.42),(.40,.30),(.40,.02),(.20,-.26),(.10,-.44)],True,.8); c.drawPath(q,F(cor[1],1,gl((-.4,-.4),(.4,.4),list(cor),None))); c.drawPath(q,S(.045)); b=cur([(-.11,-.36),(-.24,-.60),(-.08,-.54),(0,-.62),(.08,-.54),(.24,-.60),(.11,-.36)],True,.6); c.drawPath(b,F(cor[0])); c.drawPath(b,S(.040)); c.drawLine(-.14,-.36,.14,-.36,S(.095)); c.drawLine(-.14,-.36,.14,-.36,S(.050,'#A8382E')); letra(c,txt,0,.08,.42 if len(txt)==1 else .22,'#3A2B33',esp=0,larg=.6); c.drawPath(cur([(-.30,.06),(-.31,.18),(-.26,.28)]),S(.03,'#FFFFFF',.55)); c.restore()
def moeda(c,x,y,r,g=0.): c.save(); c.translate(x,y); c.scale(max(.12,abs(math.cos(g))),1); c.drawPath(el(0,0,r,r),F('#FFD23E',1,gl((-r,-r),(r,r),['#FFF0A0','#FFC828','#C8821A'],None))); c.drawPath(el(0,0,r,r),S(r*.22)); c.drawPath(el(0,0,r*.62,r*.62),S(r*.12,'#B8761A')); c.restore()
def moedas(Q,q,q0,A,B,n=8,dt=2,dur=20,arco=1.0,r=.065,seed=0):
    """moedas em arco de A ate B, uma atras da outra"""
    g=random.Random(seed); L=[]
    for j in range(n):
        t=(q-q0-j*dt)/dur; jx=g.uniform(-.12,.12)
        if not 0<=t<=1: continue
        a=np.array(A(q) if callable(A) else A,float); b=np.array(B(q) if callable(B) else B,float); w=a+(b-a)*t+[jx*math.sin(math.pi*t),0,arco*4*t*(1-t)]; p,z,f=proj(q,w)
        if z>.4: L.append((p,f/z*r,q*.45+j))
    Q.pinta(lambda c:[moeda(c,float(p[0]),float(p[1]),k,a) for p,k,a in L])
def lagrimas(c,s,q,q0,q1):
    if q0<=q<q1:
        for sg in (-1,1): t=((q-q0)*.06+(.5 if sg>0 else 0))%1; gota(c,s.J['E'][0]*0+sg*(.22+.12*t),.02+.42*t,1.1,1-t)
def suor(c,s,q,q0,q1,sg=1):
    if q0<=q<q1: t=((q-q0)/22.)%1; gota(c,sg*(.44+.10*t),-.22+.42*t*t,1.35,min(1,(1-t)*2.5))
def plano2(Q,q,P,U,fn,**k): return sprite(Q,q,P,U,fn,k.pop('box',(-2,2,-3,1)),**k)
