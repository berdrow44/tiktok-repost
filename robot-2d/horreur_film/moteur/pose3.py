# pose3.py : esqueleto 3D do palitinho (so numpy: usado pelo Blender e pela pintura do rosto).
# Medidas em cabecas (U metros). Corpo de verdade: quadril, coluna, ombros, cotovelo e joelho com lado certo de dobrar, pe preso no chao, mao no objeto.
import math,random,numpy as np
import camera as CM
FPS=CM.FPS
V3=lambda *a:np.array(a,float); UP=V3(0,0,1)
def uni(v): return v/(np.linalg.norm(v)+1e-9)
def suav(t): t=min(max(t,0),1); return t*t*(3-2*t)
def mola(X,f=2.8,z=.52,r=-.6,sub=4):
    X=np.asarray(X,float); w=2*math.pi*f; k1=z/(math.pi*f); k2=1/w**2; k3=r*z/w; T=1/FPS/sub; y=X[0].copy(); v=np.zeros_like(y); Y=[y.copy()]
    for i in range(1,len(X)):
        a,b=X[i-1],X[i]; d=(b-a)*FPS
        for s in range(sub): x=a+(b-a)*(s+1)/sub; y=y+T*v; v=v+T*(x+k3*d-y-k1*v)/k2
        Y.append(y.copy())
    return np.array(Y)
def sino(X,s): g=np.exp(-.5*(np.arange(-int(3*s)-1,int(3*s)+2)/s)**2); g/=g.sum(); n=len(g)//2; X=np.asarray(X,float); Z=X if X.ndim>1 else X[:,None]; R=np.stack([np.convolve(np.pad(Z[:,j],n,mode='edge'),g,'valid') for j in range(Z.shape[1])],1); return R if X.ndim>1 else R[:,0]
def eixo(a,g):
    """rotacao de g radianos em volta do eixo a"""
    a=uni(np.array(a,float)); c,s=math.cos(g),math.sin(g); x,y,z=a; return np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
def base(psi):
    """colunas: lado D (S), frente (F), cima (Z). psi 0 = olhando para -Y"""
    c,s=math.cos(psi),math.sin(psi); return np.array([[c,s,0],[s,-c,0],[0,0,1.]])
def ik3(A,B,l1,l2,pol):
    """junta do meio, com o lado da dobra dado por pol. Nunca estica: devolve B puxado se estiver longe"""
    d=B-A; L=np.linalg.norm(d); m=(l1+l2)*.995
    if L>m: B=A+d*m/L; d=B-A; L=m
    L=max(L,.12); u=uni(d); c=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-c*c,0)); p=pol-u*np.dot(pol,u); return A+u*c+uni(p)*h,B
CARA=dict(
 neutro=dict(o='ponto',b='reta',s=(0,0)),calmo=dict(o='lido',b='canto',s=(0,2)),feliz=dict(o='feliz',b='dentes',s=(-.035,-6)),sorri=dict(o='ponto',b='sorriso',s=(-.02,-4)),orgulho=dict(o='dorme',b='sorriso',s=(-.03,-4),bk=1.2),
 esperto=dict(o='lido',b='dentese',s=(.0,10,-.055,-4)),bravo=dict(o='lido',b='triste',s=(.030,22),inc=14),furia=dict(o='anel',b='grade',s=(.045,26),pu=.026),grita=dict(o='anel',b='grito',s=(.035,22),pu=.024,bk=1.25),
 susto=dict(o='anel',b='o',s=(-.055,-8),pu=.022,bk=1.15),medo=dict(o='anel',b='onda',s=(-.030,-20),pu=.020),triste=dict(o='meio',b='triste',s=(-.01,-22)),cansado=dict(o='meio',b='onda',s=(.0,-14)),
 duvida=dict(o='lido',b='reta',s=(.022,10,-.060,-4)),foco=dict(o='lido',b='linha',s=(.026,14)),uau=dict(o='anel',b='dentes',s=(-.060,-6),pu=.040),bico=dict(o='anel',b='bico',s=(-.045,-10),pu=.026),confuso=dict(o='anel',b='linha',s=(.02,8,-.05,-10),pu=.026),fala=dict(o='ponto',b='falo',s=(-.02,-2)),ordem=dict(o='lido',b='falo',s=(.024,18),inc=8))
def reb(t,a=.34,w=.80,z=.38): return 1-a*math.exp(-z*w*t)*math.cos(w*math.sqrt(1-z*z)*t) if t>=0 else 1.
def mao3(x,lado):
    """alvo da mao: (fora, frente, cima) em cabecas a partir do pescoco. Aceita o par antigo (x da tela, y para baixo)"""
    if len(x)==3: return V3(*x)
    o=x[0]*lado; u=-x[1]; per=min(max(1-abs(o)/.60,0),1); return V3(o,.10+.40*per*suav((u+1.0)/.35)+.10*suav((u+.2)/.5),u)
def alvo(K,nome,q0,n,pad,ramp=5,conv=None):
    ks=[(k,np.atleast_1d(np.array(conv(K[k][nome]) if conv else K[k][nome],float))) for k in sorted(K) if nome in K[k]]; v=np.atleast_1d(np.array(conv(pad) if conv else pad,float)); V=np.repeat(v[None],n,0) if not ks else np.repeat(ks[0][1][None],n,0); solto=bool(ks) and nome not in ('r','v','pE','pD') and ks[0][0]>min(K)
    if solto: V=np.repeat(v[None],n,0)
    for a,(k,x) in enumerate(ks):
        if a==0 and not solto: continue
        r=K[k].get('ramp',ramp); t=np.clip((np.arange(n)+q0-k)/r,0,1); t=t*t*(3-2*t); V=V*(1-t[:,None])+x*t[:,None]
    return V
class Ator3:
    """nome=elenco. P=[(q,(x,y[,z])[,curva])] ou funcao(q). K={q:dict(E,D maos; r rumo em graus (0 = -Y, 90 = +X); inc tomba de lado; fr inclina para frente; to torce o peito; cab,v,s cabeca; ag agacha; pula; wE,wD peso da mao presa)}
    olhar=[(q,ponto|funcao|None)] cabeca e olhos seguem o ponto. liE/liD=funcao(q)->ponto do mundo onde a mao prende"""
    def __init__(s,id,nome,ch,P,K,caras,q0,q1,U=.60,pes='passo',sem=0,f=2.7,Lp=1.06,liE=None,liD=None,fala=None,boca=None,pisca=True,treme=0.,olhar=None,anda=True,h=1.,semchapeu=None,mE=None,mD=None,chaoz=None):
        s.__dict__.update(id=id,nome=nome,ch=ch,U=U,pes=pes,sem=sem,Lp=Lp,liE=liE,liD=liD,fala=fala,boca=boca,treme=treme,caras=caras,esc=h,semchapeu=semchapeu,mE=mE,mD=mD,qa=q0,qb=q1); s.q0=q0-24; s.n=q1-s.q0+4; n=s.n; Qs=np.arange(n)+s.q0
        if callable(P): s.W=np.array([P(max(q,q0-2)) for q in Qs],float)
        else: KP=[(p[0],np.r_[np.array(p[1],float),0][:3],p[2] if len(p)>2 else 'ease') for p in P]; s.W=np.array([CM.entre(KP,q,1,.0) if len(KP)>1 else KP[0][1] for q in Qs])
        V=np.gradient(s.W,axis=0)*FPS; V[:,2]=0; vel=np.linalg.norm(V,axis=1)
        # rumo: vira para onde anda; parado, volta ao rumo pedido
        r=np.radians(alvo(K,'r',s.q0,n,0,10)[:,0]); 
        if anda and pes=='passo':
            k=sino(np.clip((vel-.22)/.35,0,1),3); D=np.stack([np.sin(r),-np.cos(r)],1)*(1-k)[:,None]+(V[:,:2]/(vel+1e-6)[:,None])*k[:,None]; D=sino(D,3.5); r=np.unwrap(np.arctan2(D[:,0],-D[:,1]))
        s.psi=mola(r[:,None],f=1.9,z=.72,r=0)[:,0]; giro=np.abs(np.gradient(s.psi))*FPS*U*.42; s.vel=np.maximum(vel,np.where(giro>.10,giro,0)); V2=vel
        L=np.interp(V2,[0,1.2,2.4,4.],[.80,1.05,1.75,2.5])*U/.60; s.fase=np.cumsum(s.vel/FPS/L); s.un=np.r_[0,np.flatnonzero(np.diff(np.maximum.accumulate(s.fase))>1e-7)+1]
        s.amp=np.clip(sino(np.clip(s.vel/.16,0,1),2.2),0,1) if pes=='passo' else np.zeros(n); s.cor=np.clip((sino(V2,3)-2.0)/1.2,0,1)
        A=lambda k,pad=0,conv=None,**m:mola(alvo(K,k,s.q0,n,pad,conv=conv),**m)
        s.E=A('E',(-.42,.98),lambda x:mao3(x,-1),f=f*1.05,z=.50,r=-.8); s.D=A('D',(.42,.98),lambda x:mao3(x,1),f=f*.98,z=.50,r=-.8)
        for k,pad,fk,z,r_ in (('inc',0,.85,.52,-.9),('fr',0,.85,.52,-.8),('to',0,.8,.55,-.8),('cab',0,.95,.45,-.5),('v',0,1.05,.62,-.3),('s',0,1.05,.62,-.3),('ag',0,.95,.48,-.7)): setattr(s,k,A(k,pad,f=f*fk,z=z,r=r_)[:,0])
        s.pu=alvo(K,'pula',s.q0,n,0)[:,0]; s.wE=alvo(K,'wE',s.q0,n,0,6)[:,0]; s.wD=alvo(K,'wD',s.q0,n,0,6)[:,0]; s.pE=A('pE',(-.17,0),f=f,z=.5,r=-.5); s.pD=A('pD',(.17,0),f=f,z=.5,r=-.5)
        a=np.gradient(sino(V,1.5),axis=0)*FPS; s.ac=mola(np.clip(a,-30,30),f=2.2,z=.4,r=0)*U**-1*.02; zz=np.gradient(np.gradient(sino(s.W[:,2],1.2)))*FPS**2; s.az=mola(np.clip(zz,-40,40)[:,None],f=2.6,z=.35,r=0)[:,0]
        # olhar: angulo da cabeca ate o ponto, com mola
        T=np.zeros((n,3))
        if olhar:
            for i,q in enumerate(Qs):
                o=[x for a,x in olhar if a<=max(q,olhar[0][0])]; o=o[-1] if o else None
                if o is None: continue
                p=np.array(o(q) if callable(o) else o,float); c=s.W[i]+UP*(Lp+.95*ch.h*h+.45)*U; d=p-c; y=math.atan2(d[0],-d[1])-s.psi[i]; y=(y+math.pi)%(2*math.pi)-math.pi; T[i]=(np.clip(y,-1.35,1.35),np.clip(math.atan2(d[2],math.hypot(d[0],d[1])),-.75,.75),1)
        s.T=mola(T,f=2.4,z=.62,r=-.2); s.bx=None; s.po=None; s._c={}
        S4=[];G=[]
        for q in Qs: c=s._cara(q); b=c.get('s') or (0,0); S4.append(b if len(b)==4 else (*b,*b)); G.append(c.get('g',(0,0)))
        s.S4=mola(S4,f=3.6,z=.42,r=.6); s.G=mola(G,f=4.2,z=.7,r=0); r=random.Random(sem*7+len(nome)); s.pis=[]; q=s.q0+r.randint(26,60)
        while pisca and q<q1: s.pis.append(q); q+=r.choice((r.randint(38,90),r.randint(60,100),7))
        x=np.array([s.quadro(q)['baixa'] for q in Qs]); x=np.max([np.roll(np.pad(x,3,mode='edge'),k)[3:-3] for k in range(-3,4)],0); s.bx=sino(x,1.6)
        # cotovelo: a direcao da dobra anda macia no tempo, para nao virar de lado de um quadro para o outro
        W_=np.array([[g['w'] for g in s._quadro(q)['bracos']] for q in Qs]); s.po=np.stack([sino(W_[:,k],2.6) for k in (0,1)],1)
    def _cara(s,q):
        r={}
        for a,f in s.caras:
            if q>=a: r=f
        return dict(CARA[r]) if isinstance(r,str) else dict(CARA.get(r.get('c'),{}),**r) if r else dict(CARA['neutro'])
    def cara(s,q):
        """estado do rosto para pintar: (dict da expressao, rebote)"""
        i=int(np.clip(round(q-s.q0),0,s.n-1)); f=s._cara(q); f['s']=tuple(round(float(x),3) if j%2==0 else round(float(x)) for j,x in enumerate(s.S4[i])); g=s.G[i]; f['g']=(round(float(g[0]+.10*math.sin(q*.03+s.sem)),1),round(float(g[1]),1)); t=-999;ant=None
        for a,x in s.caras:
            if a<=q: t=a if ant is not None else -999; ant=x
        tr=q-t; rb=(round(reb(tr),2),round(reb(tr,.42,.74),2)) if tr<40 else (1.,1.)
        for a_ in s.pis:
            if a_<=q<a_+4 and f.get('o') not in ('feliz','dorme','fecho'): f['o']='sono' if q in (a_,a_+3) and f.get('o')=='lido' else 'fecho'
        if tr==0 and f.get('o') not in ('feliz','dorme'): f['o']='fecho'
        if f.get('b') in ('falo','grito') and s.fala and s.fala[0]<=q<=s.fala[1]: f['fala']=round(float(s.boca[min(q,len(s.boca)-1)]),1)
        return f,rb
    def _pe(s,i,lado):
        """pe no mundo: preso no chao no apoio; calcanhar, planta, ponta, e so entao sai. -> pos, altura, rumo, inclinacao, apoio?"""
        ap=.60-.24*s.cor[i]; dl=.5 if lado>0 else 0; ph=s.fase[i]+dl; k=math.floor(ph); u=ph-k; X=s.fase[s.un]
        def onde(f): f=f-dl; p=np.array([np.interp(f,X,s.W[s.un,j]) for j in (0,1)]); y=float(np.interp(f,X,s.psi[s.un])); return p+np.array([math.cos(y),math.sin(y)])*lado*.115*s.U,y
        a,ya=onde(k+ap/2); b,yb=onde(k+1+ap/2)
        if u<ap: v=u/ap; return a,0.,ya,-20*max(0,1-v/.16)+34*suav((v-.62)/.38),True
        t=(u-ap)/(1-ap); e=t*t*(3-2*t); return a*(1-e)+b*e,math.sin(math.pi*t**.86)*(.15+.42*s.cor[i]),ya*(1-e)+yb*e,34+16*math.sin(math.pi*min(1,t*1.6))-54*suav((t-.25)/.75),False
    def quadro(s,q):
        """esqueleto do quadro, guardado para nao refazer conta"""
        if s.bx is None: return s._quadro(q)
        if q not in s._c: s._c[q]=s._quadro(q); len(s._c)>12 and s._c.pop(next(iter(s._c)))
        return s._c[q]
    def _quadro(s,q):
        """-> juntas e eixos em metros"""
        x=float(np.clip(q-s.q0,0,s.n-1)); i=int(round(x)); U=s.U; P=s.W[i]; t=q/FPS; r=s.sem*1.7; tr=s.treme*(math.sin(q*2.6+r)*.5+math.sin(q*4.1+r)*.5); amp=float(s.amp[i]); cor=float(s.cor[i]); fs=s.fase[i]; Lp=s.Lp; psi=float(s.psi[i]); res=math.sin(t*2.5+r); pul=float(s.pu[i]); ag=float(np.clip(s.ag[i],-.12,1.))
        B=base(psi); S,F=B[:,0],B[:,1]; h=s.ch.h*s.esc; onda=math.sin(2*math.pi*fs)
        T=s.T[i]; ko=float(np.clip(T[2],0,1)); yaw=(float(s.v[i])*4.2)*(1-ko)+T[0]; pit=-float(s.s[i])*5.*(1-ko)+T[1]
        # quadril: sobe e desce no passo, vai para cima da perna de apoio, gira junto da perna que avanca
        bal=onda*amp; ppsi=psi+math.radians(9+7*cor)*bal; hz=Lp*(1-.44*max(ag,0)+.05*max(-ag,0)*0)-.035*amp-(.02+.075*cor)*amp*math.cos(4*math.pi*(fs-.08))+.006*res; H=P/U+UP*(hz+pul)+S*(-.045*bal*(1-cor)+.010*math.sin(t*1.7+r))-F*(.20*max(ag,0))
        fr=math.radians(float(s.fr[i])+amp*(4+13*cor)+26*max(ag,0)+1.2*math.sin(t*1.9+r)+tr*3)-float(np.dot(s.ac[i],F))*.5; inc=math.radians(float(s.inc[i])+2.5*bal)-float(np.dot(s.ac[i],S))*.4
        # pes
        pes=[]; baixa=0.
        for lado,off in ((-1,s.pE[i]),(1,s.pD[i])):
            par=P/U+S*float(off[0])+UP*max(-float(off[1]),0)+F*(.05*lado*.6); yp=psi+lado*.22; pr=0.; apo=True
            if s.pes=='sentado': par=P/U+S*lado*.16+F*Lp*.50+UP*0; 
            am=float(s.amp[i] if lado<0 else s.amp[max(i-5,0)])   # um pe acerta o passo antes do outro, e sai do chao para isso
            if am>.01: w,al,yf,pf,ap_=s._pe(i,lado); sb=4*am*(1-am); w=V3(w[0]/U,w[1]/U,P[2]/U+al); par=par*(1-am)+w*am+UP*.10*sb; yp=yp*(1-am)+(yf+lado*.10)*am; pr=pf*am+14*sb; apo=ap_ and am>.98
            if off[1]<-.05: apo=False
            if s.pes=='livre' or pul>.03: k=1. if s.pes=='livre' else suav(pul/.10); par=par+UP*pul*.9*(1 if s.pes!='livre' else 0) if s.pes!='livre' else H+S*lado*(.16+.05*math.sin(t*3+lado))+F*(.10*math.sin(t*4.1+lado*1.5))-UP*Lp*.90; pr=pr*(1-k)+(34+8*math.sin(t*2.7+lado))*k; apo=False
            an=par+UP*(.085+.16*max(0,math.sin(math.radians(max(pr,0)))))-(math.sin(yp)*V3(1,0,0)-math.cos(yp)*V3(0,1,0))*.02; pes.append([lado,par,an,yp,pr,apo])
        Bh=base(ppsi)
        for lado,_,an,_,_,apo in pes:   # perna nunca estica: o quadril desce ate alcancar o pe de apoio
            if apo and s.pes=='passo':
                A=H+Bh[:,0]*lado*s.ch.perna; d=A-an; hor=d[0]**2+d[1]**2; mx=math.sqrt(max((Lp*1.00)**2-hor,.05)); baixa=max(baixa,d[2]-mx)
        if s.bx is None: return dict(baixa=baixa)
        H=H-UP*float(s.bx[i])
        # coluna em dois lances e peito que gira ao contrario do quadril
        cpsi=psi-math.radians(8+6*cor)*bal+math.radians(float(s.to[i]))+.30*yaw; Rp=eixo(S,fr*.45)@eixo(F,-inc*.45)@Bh; Rc=eixo(S,fr*.9)@eixo(F,-inc)@base(cpsi); est=(1+.010*res+float(np.clip(s.az[i]*.0022,-.07,.09)))*(1-.08*max(ag,0)); cl=.95*h*est
        M=H+Rp[:,2]*cl*.45; N=M+Rc[:,2]*cl*.55
        # mao presa em objeto longe: o corpo vai junto
        dv=V3(0,0,0); nd=0
        for lado,li,w_ in ((-1,s.liE,s.wE[i]),(1,s.liD,s.wD[i])):
            if li is not None and w_>.01: g=np.array(li(q),float)/U-(N+Rc[:,0]*lado*s.ch.w[0]*.9-Rc[:,2]*.08); L=np.linalg.norm(g); dv=dv+g/(L+1e-6)*max(L-.96,0)*w_; nd+=w_
        if nd: dv=dv/max(nd,1); dv=dv*min(1,.55/(np.linalg.norm(dv)+1e-6)); H=H+dv*V3(.45,.45,.25); M=M+dv*.7; N=N+dv
        # cabeca: compensa a inclinacao do corpo e olha para o alvo
        hy=psi+yaw*.92; Hb=base(hy); hp=pit*.85-fr*.18+math.radians(2.2*math.sin(t*1.3+r)*.5-amp*1.5*math.cos(4*math.pi*fs)); hr=math.radians(float(s.cab[i])+tr*4+1.0*math.sin(t*2.1+r*1.3))+inc*.35; Rh=eixo(Hb[:,0],-hp)@eixo(Hb[:,1],-hr)@Hb; pc=N+Rc[:,2]*.03+uni(Rc[:,2]*.6+Rh[:,2])*.045; Hc=pc+Rh[:,2]*.455
        d=dict(P=P/U,H=H,M=M,N=N,Rp=Rp,Rc=Rc,Hc=Hc,Rh=Rh,pc=pc,U=U,pernas=[],bracos=[],amp=amp)
        for lado,par,an,yp,pr,_ in pes:
            A=H+Bh[:,0]*lado*s.ch.perna-UP*.0; fp=V3(math.sin(yp),-math.cos(yp),0); pol=uni(fp*.75+F*.55+S*lado*.10); J,b=ik3(A,an,Lp*.505,Lp*.505,pol); Rf=eixo(V3(math.cos(yp),math.sin(yp),0),math.radians(pr))@base(yp); d['pernas'].append(dict(s=lado,a=A,j=J,b=b,R=Rf,n=uni(np.cross(b-A,pol))))
        # bracos
        Bb=base(cpsi); Rb=eixo(S,fr*.5)@eixo(F,-inc*.5)@Bb; w0=s.ch.w[0]
        for lado,X,w_,li,mm in ((-1,s.E[i],s.wE[i],s.liE,s.mE),(1,s.D[i],s.wD[i],s.liD,s.mD)):
            subir=suav((X[2]+.15)/.9); sh=N+Rc[:,0]*lado*(w0*.92-.02*subir)-Rc[:,2]*(.105-.06*subir)+Rc[:,1]*.0; sw=amp*(.26+.30*cor)*(-onda*lado)*(1-min(1,abs(X[2]+.98)*1.5)); y=X+V3(.012*math.sin(t*2.6+lado+r),sw,.012*math.sin(t*3.1+lado*2+r)+abs(sw)*.22+.34*cor*amp*(1-min(1,abs(X[2]+.98)*1.5)))
            # nada de mao dentro do corpo ou da cabeca
            if y[2]>-1.05 and y[2]<-.02: raio=float(np.interp(-y[2],[0,1.],[s.ch.w[0],s.ch.w[1]]))+.10; k=math.hypot(y[0]/raio,y[1]/(raio*.86)); (y.__setitem__(slice(0,2),y[:2]/max(k,.2)) if k<1 and y[1]>=-.02 else None)
            elif y[2]>=-.02:
                e=y-V3(0,.02,.49); k=np.linalg.norm(e); (y.__setitem__(slice(None),V3(0,.02,.49)+e/max(k,.1)*.66) if k<.66 else None)
            b=N+Rb[:,0]*lado*y[0]+Rb[:,1]*y[1]+Rb[:,2]*y[2]
            if li is not None and w_>.001: b=b*(1-w_)+np.array(li(q),float)/U*w_
            b=b+V3(tr*.05,0,tr*.03); alto=suav(((b-sh)[2]+.12)/.45); perto=float(np.clip(1-np.dot(b-sh,Rb[:,0])*lado/.45,0,1)); pol=uni(-UP*(.95-.45*alto)-F*(.55-.25*alto)+Rb[:,0]*lado*(.30+.75*alto+.35*perto)); pol=pol if s.po is None else s.po[i][0 if lado<0 else 1]; J,b=ik3(sh,b,.53,.53,pol); w_d=uni(b-sh); w_d=uni((J-sh)-w_d*np.dot(J-sh,w_d)) if s.po is None else pol; fb=uni(b-J); pa=uni(Rb[:,0]*-lado*(1-alto*.9)+F*(alto*1.0+.25)); pa=uni(pa-fb*np.dot(pa,fb)); ve=float(np.linalg.norm((s.E if lado<0 else s.D)[i]-(s.E if lado<0 else s.D)[max(i-1,0)])); ab=mm(q) if callable(mm) else mm if mm is not None else float(np.clip(.45+ve*4+.4*alto,0,1))*(1-.95*min(1,w_*1.3)); d['bracos'].append(dict(w=w_d,s=lado,a=sh,j=J,b=b,R=np.stack([np.cross(fb,pa),pa,fb],1),n=uni(np.cross(b-sh,pol)),ab=ab))
        return d
