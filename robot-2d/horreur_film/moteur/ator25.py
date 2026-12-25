# ator25.py : personagem 2D (o desenho de bonecos.py) movido por um esqueleto com profundidade (pose3).
# O traco continua plano; o esqueleto so diz onde cada junta cai na tela, o que fica na frente e se vemos frente, lado ou costas.
import math,numpy as np,bonecos
from ator import *; import elenco, pose3 as P3
class MatTela(Mat):
    """cartao sempre de frente para a lente, sem achatar: a cabeca segue redonda mesmo com a camera no alto"""
    def __init__(s,q,P,U,tombo=13.):
        s.P=np.array(P,float); s.U=U; s.q=q; s.p0,_,f=proj(q,s.P); _,s.z,_=proj(q,s.P+[0,0,U*1.4]); s.D=f*U/max(s.z,.05); s.M=np.eye(2)*s.D; s.I=np.eye(2)/s.D; C,R,_=cam(q); s.dir=np.array([R[0,0],R[1,0],0]); s.dir/=np.linalg.norm(s.dir)+1e-9; s.ok=s.z>.35; b,_,_=proj(q,s.P+[0,0,U]); sl=np.array(CTX.get('sol',(-.5,.4,-.75)),float); e_=P3.uni(np.array([-sl[1],sl[0],0.])); s.dirs=e_*(1 if e_@s.dir>=0 else -1); s.kv=float(np.clip(np.hypot(*(b-s.p0))/max(s.D,1e-3),.30,1.2))
        t=graus(b-s.p0); g=math.radians(tombo*math.tanh(t/tombo)-t); s.M=s.D*np.array([[math.cos(g),-math.sin(g)],[math.sin(g),math.cos(g)]]); s.I=np.linalg.inv(s.M)   # visto de cima, inclina ate um limite: nunca deita
    def loc(s,W): p,_,_=proj(s.q,W); return (p-s.p0)/s.D
def graus(v): return math.degrees(math.atan2(v[0],-v[1]))
class Ator2(P3.Ator3):
    """mesmas chaves do Ator antigo, mais: r (rumo), fr (inclina para frente), to (torce o peito) e olhar (ponto do mundo)"""
    def __init__(s,nome,P,K,caras,q0,q1,tras=None,frente=None,meio=None,extra=None,sombra=.5,chao=None,luz=None,box=None,apaga=0.,tombo=13.,**k):
        s.base=k.pop('base',None); s.apaga=apaga; s.tombo=tombo; s.tras,s.frente,s.meio,s.extra,s.sombra,s.chao,s.luz=tras,frente,meio,extra or {},sombra,chao,luz; s.box=box or (-2.2,2.2,-4.6,1.7); super().__init__(nome,nome,EL[nome],P,K,caras,q0,q1,h=(extra or {}).get('h',1.),boca=CTX.get('boca'),**k)
    def quadro(s,q):
        d=super().quadro(q)
        if s.base is None or 'pernas' not in d: return d
        o=np.array(s.base(q),float)/s.U; f=lambda g:{k:(v+o if k in ('P','H','M','N','Hc','a','j','b') else v) for k,v in g.items()}; r=f(d); r['pernas']=[f(g) for g in d['pernas']]; r['bracos']=[f(g) for g in d['bracos']]; return r   # anda dentro de uma coisa que se move
    def desenho(s,q):
        d=s.quadro(q); U=s.U; m=MatTela(q,d['P']*U,U,s.tombo); C,R,_=cam(q); L0=lambda p:m.loc(np.array(p)*U); Hc=L0(d['Hc']); L=lambda p:tuple(L0(p)-Hc); fundo=lambda p:float((np.array(p)*U-C)@R[:,2])/U
        def gira(M_,ponto):   # angulo entre a frente da peca e a lente: 0 = de frente, 180 = de costas
            v=C/U-ponto; F=M_[:,1]; S=M_[:,0]; return math.atan2(float(v@S),float(v@F)),math.asin(float(np.clip(P3.uni(v)@M_[:,2],-1,1)))
        gy,gp=gira(d['Rh'],d['Hc']); by,_=gira(d['Rc'],d['N']); p=D(q=q); p.bigo=bool(s.ch.bigode)
        p.vira=float(np.clip(-.21*math.sin(gy),-.2,.2)); p.sobe=float(np.clip(.17*math.sin(gp),-.10,.15)); p.hp=-p.sobe*60
        if abs(gy)>1.95: p.costas=1 if gy<0 else -1; p.nuca=1
        p.giro=float(np.clip(-.21*math.sin(by),-.2,.2)); p.costasc=1 if abs(by)>1.75 else None
        # cabeca e tronco: inclinacao medida na tela
        t=L0(d['Hc']+d['Rh'][:,2]*.4)-Hc; p.ang=graus(t) if np.hypot(*t)>.12 else 0.
        N,H=L0(d['N']),L0(d['H']); v=N-H; h=float(np.clip(np.hypot(*v)/.95,.42,1.6)); p.h=h; p.corpo=(*(N-Hc),graus(v) if np.hypot(*v)>.2 else 0.)
        zt=fundo((d['N']+d['H'])/2); p.pernas=[]
        for g in sorted(d['pernas'],key=lambda g:-fundo(g['j'])):
            f=g['R'][:,1]; lado=float(f@R[:,0]); p.pernas.append(dict(s=g['s'],a=L(g['a']),j=L(g['j']),b=L(g['b']-P3.UP*.07),pe=float(np.sign(lado or 1)*np.clip(abs(lado)*1.15,.45,1.)),pr=float(np.degrees(math.asin(np.clip(-f[2],-1,1))))))
        p.bracos=[]; s.J={}
        for g in d['bracos']:
            zf=fundo(g['b'])*.6+fundo(g['j'])*.4; b=L(g['b']); na_cara=np.hypot(b[0],b[1])<.62; z=-1 if zf>zt+.10 else 2 if na_cara else 1; k='E' if g['s']<0 else 'D'; p.bracos.append(dict(s=g['s'],a=L(g['a']),j=L(g['j']),b=b,ab=g['ab'],z=s.extra.get('z'+k,z))); s.J[k]=b; s.J['c'+k]=L(g['j'])
        f,rb=s.cara(q); p.cara=f; p.reb=(rb[0],rb[1],0,1-.075*(1-reb(q-max([a for a,_ in s.caras if a<=q] or [-999]),1.,.62,.32))); s.m,s.Hc,s.N,s.L=m,Hc,N,L
        if s.semchapeu and s.semchapeu(q): p.semchapeu=True
        [p.__setitem__(k,x) for k,x in s.extra.items() if k not in ('h','zE','zD')]
        for k in ('tras','meio','frente'):
            fn=getattr(s,k); fn and p.__setitem__(k,lambda c,g_,fn=fn:fn(c,s,q))
        return m,p,Hc
    def _pinta(s,c,p,Hc):
        a=s.apaga
        if a: g=(.30,.59,.11); k=1-a; M_=[]; [M_.extend([g[j]*a+(k if i==j else 0) for j in range(3)]+[0,(.02,.03,.07)[i]*a]) for i in range(3)]; c.saveLayer(None,skia.Paint(ColorFilter=skia.ColorFilters.Matrix(M_+[0,0,0,1,0])))
        boneco(c,s.nome,p,float(Hc[0]),float(Hc[1]),1.0); a and c.restore()
    def desenha(s,Q,q,**k):
        m,p,Hc=s.desenho(q)
        if not m.ok: return
        i=int(np.clip(q-s.q0,0,s.n-1)); P=s.W[i]+(np.array(s.base(q),float) if s.base else 0)
        if s.sombra>0 and s.pes=='passo':   # contato: uma mancha macia sob cada sola, no lugar certo do chao
            C,R,f=cam(q); T=CTX.get('tons',{})
            for g in s.quadro(q)['pernas']:
                b=np.array(g['b'])*s.U; al=max(0.,b[2]-P[2]-.09*s.U); k_=max(0,1-al/.22)*.80*min(1,s.sombra*2)
                pp,zz,_=proj(q,(b[0],b[1],P[2]))
                if k_<=0 or zz<.3: continue
                rx=.19*m.D; ry=rx*float(np.clip(abs(R[2,2])*1.1+.22,.25,1)); r=Q._r(pp[0],pp[1],rx*2,ry*2)
                if r: a0,a1,b0,b1=r; Y,X=np.mgrid[b0:b1,a0:a1].astype(np.float32); e=Q.e; G=np.exp(-(((X/e-pp[0])/rx)**2+((Y/e-pp[1])/ry)**2)*2.)*k_; G=G*(np.clip((CTX['z'][b0:b1,a0:a1]-(zz-.5))/.3,0,1) if CTX.get('z') is not None else 1); Q.a[b0:b1,a0:a1]*=1-G[...,None]*(1-rgb(T.get('csombra','#5A2E5E')))
        return sprite(Q,q,P,s.U,lambda c:s._pinta(c,p,Hc),s.box,s.sombra,s.chao,mat=m,luz=s.luz,**k)

def parede(Q,q,P,U,fn,box,dirx=(1,0,0),**k):
    """desenho colado num plano vertical do mundo (acompanha o angulo da camera)"""
    m=Mat(q,P,U)
    if not m.ok: return
    b,_,_=proj(q,m.P+np.array(dirx,float)*U); m.M[:,0]=b-m.p0; m.I=np.linalg.inv(m.M+np.eye(2)*1e-9); m.dir=np.array(dirx,float); return sprite(Q,q,P,U,fn,box,sombra=0,mat=m,**dict(dict(ks=.12,kr=.08,frente=.12),**k))
def tapa(P,q0,q1,alt=1.6,perto=3.4,meio=430):
    """esta pessoa entra na frente da lente em algum momento?"""
    P=(*P,0.)[:3]
    for q in range(int(q0),int(q1)+1,3):
        for h in (.2,alt):
            p,z,f=proj(q,(P[0],P[1],P[2]+h))
            if .05<z<perto and abs(p[0]-540)<meio+f*.35/z and -300<p[1]<2300: return True
            if z<=.05 and np.hypot(*(cam(q)[0][:2]-np.array(P[:2])))<.8: return True
    return False
def turma(nomes,pos,q0,q1,caras,sem=1,U=.60,festa=None,centro=(0,0),alvo=None,apaga=.55,depois=(),perto=3.4,**k):
    """plateia: cada um com ritmo proprio, virada para o palco e olhando para cima, com a cor recuada"""
    R=random.Random(sem); T=[]; pos=[P for P in [(*P,0.)[:3] for P in pos] if not tapa(P,q0,q1,perto=perto)]
    for j,P in enumerate(pos):
        r=math.degrees(math.atan2(centro[0]-P[0],-(centro[1]-P[1]))); K={q0-30:dict(E=(-.44+R.uniform(-.05,.05),.98),D=(.44,.98),r=r+R.uniform(-12,12),cab=R.uniform(-4,4))}
        ra=K[q0-30]['r']
        for qd,cd,al_ in depois:   # todos se viram para outro lugar, cada um no seu tempo
            rd=math.degrees(math.atan2(cd[0]-P[0],-(cd[1]-P[1]))); rd=ra+(rd-ra+180)%360-180; K.setdefault(qd+R.randint(0,9),{})['r']=rd; ra=rd
        if festa:
            q=festa[0]+R.randint(0,14)
            while q<festa[1]: p=R.randint(9,13); K[q]=dict(E=(.62+R.random()*.15,.12,.75+R.random()*.3),D=(.62+R.random()*.15,.12,.75+R.random()*.3),ag=.22,ramp=7); K[q+4]=dict(pula=.24+R.random()*.16,ag=-.08,ramp=4); K[q+8]=dict(pula=0,ag=.12,ramp=4); q+=p+4
        c=[(a+(R.randint(0,7) if a>q0 else 0),R.choice(f) if isinstance(f,(list,tuple)) else f) for a,f in caras]; al=alvo or (lambda q:(centro[0],centro[1],3.)); T.append(Ator2(nomes[j%len(nomes)],[(q0,P)],K,c,q0,q1,U=U*R.uniform(.94,1.05),sem=j*3+sem,olhar=[(q0,al)]+[(a+(j*5)%9,x) for a,_,x in depois],apaga=apaga,**k))
    return T
