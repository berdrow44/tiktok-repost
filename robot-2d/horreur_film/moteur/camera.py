# camera.py : camera por chaves, so numpy (usada pelo Blender e pela composicao)
# chave: (q, posicao, alvo, lente_px, curva que CHEGA nesta chave[, giro em graus])
import numpy as np, math
try:
    import plano as _pl; FPS=float(getattr(_pl,'FPS',30))   # images par seconde du projet
except ImportError: FPS=30.
CUR=dict(pico=(.825,0,.15,1),suave=(.695,0,.29,1),freio=(.35,0,0,1),arr=(1,0,.75,1),geo=(.37,0,.33,.98),ease=(.333,0,.667,1),lin=(0,0,1,1),chicote=(.81,.10,.45,.98))
def bez(x,c):
    """cubic-bezier: x=tempo 0..1 -> valor"""
    if x<=0: return 0.
    if x>=1: return 1.
    x1,y1,x2,y2=CUR[c] if isinstance(c,str) else c; a,b=0.,1.
    for _ in range(26):
        u=(a+b)/2; X=3*x1*u*(1-u)**2+3*x2*u*u*(1-u)+u**3
        if X<x: a=u
        else: b=u
    return 3*y1*u*(1-u)**2+3*y2*u*u*(1-u)+u**3
def entre(K,q,j=1,deriva=.16):
    """valor por chaves [(q,v,curva)], sem nunca zerar de vez: 10% do caminho anda por igual"""
    if q<=K[0][0]: return np.array(K[0][j],float)
    for a,b in zip(K[:-1],K[1:]):
        if q<=b[0]: t=(q-a[0])/(b[0]-a[0]); c=b[4] if len(b)>4 else b[2]; e=(1-deriva)*bez(t,c)+deriva*t; return np.array(a[j],float)*(1-e)+np.array(b[j],float)*e
    return np.array(K[-1][j],float)
def mao(q,s=0.): t=q/FPS; return np.array([math.sin(t*1.13+s)+.5*math.sin(t*2.41+s*2),math.sin(t*.97+s*1.7)+.4*math.sin(t*2.9+s),.7*math.sin(t*1.31+s*.6)+.4*math.sin(t*2.2+s*3)])
def pose(K,q,treme=(),viva=1.0,segue=None):
    """-> C, R (colunas direita, baixo, frente), f"""
    C=entre(K,q,1); A=entre(K,q,2); L=entre([(k[0],[math.log(k[3])],0,0,k[4]) for k in K],q,1); f=float(math.exp(L[0])); g=float(entre([(k[0],[k[5] if len(k)>5 else 0.],0,0,k[4]) for k in K],q,1)[0]); D=np.linalg.norm(A-C); C=C+mao(q)*.0045*D*viva*min(1,f/1500+.4); A=A+mao(q,2.)*.0050*D*viva*min(1,1500/f)
    for q0,am,du in treme:   # tranco: pancada que balanca a camera e some
        t=q-q0
        if 0<=t<du*4: e=am*math.exp(-t/du*1.6); A=A+D*e*np.array([math.sin(t*2.1),0,math.cos(t*2.6)]); g+=e*60*math.sin(t*1.9)
    if segue: s_=np.array(segue(q),float); C=C+s_; A=A+s_
    z=A-C; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1.]); x/=np.linalg.norm(x)+1e-9; y=np.cross(z,x); r=math.radians(g); return C,np.stack([x*math.cos(r)+y*math.sin(r),y*math.cos(r)-x*math.sin(r),z],1),f

# ---------------------------------------------------------------- v02: camera continua
_cache={}
def _trilha(K,q0,q1,mac=None):
    """caminho unico: liga as chaves em linha e passa um filtro em sino no tempo. A velocidade muda macia e nunca zera"""
    k=(id(K),q0,q1)
    if k not in _cache:
        P=60; Q=np.arange(q0-P,q1+P+1); ks=np.array([x[0] for x in K],float); X=np.array([np.r_[x[1],x[2],math.log(x[3]),x[5] if len(x)>5 else 0.] for x in K],float); V=np.stack([np.interp(Q,ks,X[:,j]) for j in range(8)],1)
        for a,b,m in ((K[0],K[1],Q<ks[0]),(K[-2],K[-1],Q>ks[-1])):   # segue andando antes da primeira e depois da ultima chave
            va=(X[1]-X[0])/(ks[1]-ks[0]) if m[0] else (X[-1]-X[-2])/(ks[-1]-ks[-2]); V[m]=(X[0] if m[0] else X[-1])+va*(Q[m]-(ks[0] if m[0] else ks[-1]))[:,None]
        s=mac or np.clip(np.median(np.diff(ks))*.24,7,13); g=np.exp(-.5*(np.arange(-40,41)/s)**2); g/=g.sum(); _cache[k]=(Q[0]+40,np.stack([np.convolve(V[:,j],g,'valid') for j in range(8)],1))
    return _cache[k]
def posec(P,q):
    """-> C, R, f, distancia de foco. P = clipe do plano (cam, q, treme, segue, sai/entra = (direcao, forca))"""
    q0,q1=P['q']; i0,V=_trilha(P['cam'],q0-30,q1+30,P.get('mac')); x=np.clip(q-i0,0,len(V)-1.001); i=int(x); v=V[i]+(V[i+1]-V[i])*(x-i); C,A,f,g=v[:3].copy(),v[3:6].copy(),float(math.exp(v[6])),float(v[7]); D=np.linalg.norm(A-C); viva=P.get('viva',1.); C=C+mao(q)*.0035*D*viva*min(1,f/1500+.4); A=A+mao(q,2.)*.0038*D*viva*min(1,1500/f)
    for q_,am,du in P.get('treme',()):
        t=q-q_
        if 0<=t<du*4: e=am*math.exp(-t/du*1.6); A=A+D*e*np.array([math.sin(t*2.1),0,math.cos(t*2.6)]); g+=e*60*math.sin(t*1.9)
    if P.get('segue'): s_=np.array(P['segue'](q),float); C=C+s_; A=A+s_
    z=A-C; z/=np.linalg.norm(z); X=np.cross(z,[0,0,1.]); X/=np.linalg.norm(X)+1e-9; Y=np.cross(z,X); tau=5.
    for nome,sg in (('sai',1),('entra',-1)):   # corrida lateral junto da emenda: acelera antes, freia depois, mesma velocidade dos dois lados
        if P.get(nome):
            qe,dr,am=P[nome]; w=sg*(q-qe)/tau; d=sg*am*tau*(math.log1p(math.exp(min(w,40))))*D; eixo=X*dr[0]+np.array([0,0,1.])*dr[1]; C=C+eixo*d; A=A+eixo*d
    if P.get('chao',.12) is not None: C[2]=max(C[2],P.get('chao',.12))
    r=math.radians(g); F=D
    if P.get('fo'): kf=[a for a,_ in P['fo']]; F=math.exp(np.mean([np.interp(q+dq,kf,[math.log(b) for _,b in P['fo']]) for dq in range(-6,7)]))
    return C,np.stack([X*math.cos(r)+Y*math.sin(r),Y*math.cos(r)-X*math.sin(r),z],1),f,F
def liga_emendas(CL,EM):
    """EM=[(de,para,quadro,(dx,dz),objeto[,forca])]: poe a corrida lateral nos dois clipes"""
    for de,para,q,dr,ob,*r in EM:
        if ob=='portal': continue
        am=r[0] if r else .030; CL[de]['sai']=(q,dr,am); CL[para]['entra']=(q,dr,am)
