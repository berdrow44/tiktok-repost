# ator.py : personagem 2D dentro do mundo 3D. Pose por alvos com mola (antecipa, passa do ponto, assenta), passo com pe preso no chao,
# cotovelo e joelho por IK, expressao com rebote, sombra do sol projetada no chao, volume e oclusao pelo cenario.
import math,random,numpy as np,cv2,skia,bonecos
from bonecos import *
import elenco
import camera as CM
from fx import rgb
try:
    import os as _os; NY=None if _os.environ.get('LENT')=='1' else __import__('noyau')
except Exception: NY=None
CTX={}   # preenchido pela composicao: cam(q), z (mapa de distancia), sol, tons, boca
def cam(q): return CTX['cam'](q)
def proj(q,P): C,R,f=cam(q); c=R.T@(np.array(P,float)-C); z=max(c[2],1e-3); return np.array([f*c[0]/z+540,f*c[1]/z+960]),c[2],f
# ---------------------------------------------------------------- mola (segunda ordem)
def mola(X,f=2.8,z=.52,r=-.6,sub=4):
    """X (n,k) alvo por quadro -> trajetoria com inercia. f Hz, z amortecimento, r<0 antecipa"""
    X=np.asarray(X,float); w=2*math.pi*f; k1=z/(math.pi*f); k2=1/w**2; k3=r*z/w; T=1/CM.FPS/sub; y=X[0].copy(); v=np.zeros_like(y); Y=[y.copy()]
    for i in range(1,len(X)):
        a,b=X[i-1],X[i]; d=(b-a)*CM.FPS
        for s in range(sub): x=a+(b-a)*(s+1)/sub; y=y+T*v; v=v+T*(x+k3*d-y-k1*v)/k2
        Y.append(y.copy())
    return np.array(Y)
def suav(t): t=min(max(t,0),1); return t*t*(3-2*t)
def alvo(K,nome,q0,n,pad,ramp=5):
    """degraus com rampa curta: em cada chave comeca a ir para o valor novo"""
    ks=[(k,np.atleast_1d(np.array(K[k][nome],float))) for k in sorted(K) if nome in K[k]]; v=np.atleast_1d(np.array(pad,float)); V=np.repeat(v[None],n,0) if not ks else np.repeat(ks[0][1][None],n,0)
    solto=bool(ks) and nome in ('pula','ag','inc','cab','s') and ks[0][0]>min(K)   # gesto que so aparece depois: antes dele vale o repouso
    if solto: V=np.repeat(v[None],n,0)
    for a,(k,x) in enumerate(ks):
        if a==0 and not solto: continue
        r=K[k].get('ramp',ramp); t=np.clip((np.arange(n)+q0-k)/r,0,1); t=t*t*(3-2*t); V=V*(1-t[:,None])+x*t[:,None]
    return V
# ---------------------------------------------------------------- expressoes: olho, boca, sobrancelha (altura e inclinacao por lado), olhar
CARA=dict(
 neutro=dict(o='ponto',b='reta',s=(0,0)),calmo=dict(o='lido',b='canto',s=(0,2)),feliz=dict(o='feliz',b='dentes',s=(-.035,-6)),sorri=dict(o='ponto',b='sorriso',s=(-.02,-4)),orgulho=dict(o='dorme',b='sorriso',s=(-.03,-4),bk=1.2),
 esperto=dict(o='lido',b='dentese',s=(.0,10,-.055,-4)),bravo=dict(o='lido',b='triste',s=(.030,22),inc=14),furia=dict(o='anel',b='grade',s=(.045,26),pu=.026),grita=dict(o='anel',b='grito',s=(.035,22),pu=.024,bk=1.25),
 susto=dict(o='anel',b='o',s=(-.055,-8),pu=.022,bk=1.15),medo=dict(o='anel',b='onda',s=(-.030,-20),pu=.020),triste=dict(o='meio',b='triste',s=(-.01,-22)),cansado=dict(o='meio',b='onda',s=(.0,-14)),
 duvida=dict(o='lido',b='reta',s=(.022,10,-.060,-4)),foco=dict(o='lido',b='linha',s=(.026,14)),uau=dict(o='anel',b='dentes',s=(-.060,-6),pu=.040),bico=dict(o='anel',b='bico',s=(-.045,-10),pu=.026),confuso=dict(o='anel',b='linha',s=(.02,8,-.05,-10),pu=.026),fala=dict(o='ponto',b='falo',s=(-.02,-2)),ordem=dict(o='lido',b='falo',s=(.024,18),inc=8))
def reb(t,a=.34,w=.80,z=.38): return 1-a*math.exp(-z*w*t)*math.cos(w*math.sqrt(1-z*z)*t) if t>=0 else 1.
def ik(A,B,l1,l2,lado):
    A,B=np.array(A,float),np.array(B,float); d=B-A; L=float(np.hypot(*d)); m=(l1+l2)*1.04
    if L>m: B=A+d*m/L; d=B-A; L=m
    if L>=(l1+l2)*.999: return (A+B)/2,B
    c=(l1*l1-l2*l2+L*L)/(2*L+1e-9); h=math.sqrt(max(l1*l1-c*c,0)); u=d/(L+1e-9); return A+u*c+np.array([-u[1],u[0]])*h*lado,B
GA=np.exp(-.5*(np.arange(-6,7)/2.3)**2); GA/=GA.sum()   # janela que espalha por uns 6 quadros a troca de lado de cotovelo, joelho e pe
def lado_cot(d,lado): d=d/(float(np.hypot(*d))+1e-6); return float(np.clip(3.2*(-d[1]*lado*.62+d[0]),-1,1))   # cotovelo para fora ou para baixo, nunca pela frente do rosto
class Mat:
    """sistema local do personagem: origem no chao, x para a direita, y para baixo, unidade = cabeca"""
    def __init__(s,q,P,U):
        s.P=np.array(P,float); s.U=U; s.q=q; s.p0,s.z,f=proj(q,P); a,za,_=proj(q,s.P+[0,0,U]); C,R,_=cam(q); s.D=f*U/max(s.z,.05); up=(a-s.p0) if za>.1 else np.array([0,-s.D]); r=R[:,0]; b,_,_=proj(q,s.P+r*U); ri=b-s.p0; s.M=np.array([[ri[0],-up[0]],[ri[1],-up[1]]]); s.I=np.linalg.inv(s.M+np.eye(2)*1e-9); s.dir=np.array([r[0],r[1],0]); s.dir/=np.linalg.norm(s.dir)+1e-9; s.ok=s.z>.35
    def loc(s,W): p,z,_=proj(s.q,W); return s.I@(p-s.p0)
    def tela(s,p): return s.M@np.array(p,float)+s.p0
def sprite(Q,q,P,U,fn,box=(-1.7,1.7,-4.0,.35),sombra=.50,chao=None,prof=True,vol=True,alfa=1.,luz=None,mat=None,ks=.42,kr=.34,frente=0.,brilho=1.0,embaca=0.,pes=None):
    """desenha fn(canvas) (unidade local, origem no pe, y para baixo) com volume, sombra e oclusao"""
    m=mat or Mat(q,P,U)
    if not m.ok or alfa<=0: return m
    e=Q.e; cs=np.array([m.tela((x,y)) for x in box[:2] for y in box[2:]])*e; x0,y0=np.floor(cs.min(0)-4).astype(int); x1,y1=np.ceil(cs.max(0)+4).astype(int); X0,Y0,X1,Y1=max(x0,-Q.W//2),max(y0,-Q.H//2),min(x1,Q.W*3//2),min(y1,Q.H*3//2); w,h=X1-X0,Y1-Y0
    if w<2 or h<2 or X0>=Q.W or X1<=0 or (Y0>=Q.H) or Y1<=0: return m
    S_=skia.Surface(int(w),int(h)); c=S_.getCanvas(); c.clear(0); c.translate(-X0,-Y0); c.scale(e,e); A=skia.Matrix(); A.setAll(m.M[0,0],m.M[0,1],m.p0[0],m.M[1,0],m.M[1,1],m.p0[1],0,0,1); c.concat(A); l_=m.I@np.array(CTX.get('luz2d',(-.6,-.6)),float); bonecos.LUZ[0]=tuple(l_/(np.hypot(*l_)+1e-9)); fn(c)
    p8=S_.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType); sol=np.array(CTX.get('sol',(-.5,.4,-.75)),float); T=CTX.get('tons',{}); d=float(np.clip(m.D*e,4,600))
    # sombra projetada: cada ponto (u,altura) do desenho cai no chao seguindo o sol
    zc=chao if chao is not None else P[2]; dz=P[2]-zc
    if sombra>0 and T.get('sombra','sol')!='nao' and d>9:
        al=p8[...,3].astype(np.float32)/255; ld=sol/max(-sol[2],.15); q4=[]; ok=True; hx_=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]
        for a in hx_:
            u,v=m.I@(np.array(a,float)/e-m.p0); kv=getattr(m,'kv',None); hh=-v*U/kv+dz if kv else max(-v*U+dz,0) if v<0 else dz; W=m.P+getattr(m,'dirs',m.dir)*u*U+ld*hh; W=np.array([W[0],W[1],zc])
            pp,zz,_=proj(q,W); ok&=zz>.3; q4.append(pp*e)
        if ok and T.get('sombra','sol')=='sol':
            k=.5; O=np.array(q4)*k; bx0,by0=np.floor(O.min(0)-6).astype(int); bx1,by1=np.ceil(O.max(0)+6).astype(int); bx0,by0,bx1,by1=max(bx0,0),max(by0,0),min(bx1,int(Q.W*k)),min(by1,int(Q.H*k))
            if bx1-bx0>2 and by1-by0>2 and np.ptp(O[:,0])<6e3 and np.ptp(O[:,1])<6e3:
                Hm=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),np.float32(O-[bx0,by0])); s2=cv2.warpPerspective(al,Hm,(int(bx1-bx0),int(by1-by0)),flags=cv2.INTER_AREA); s2=cv2.GaussianBlur(s2,(0,0),max(.6,d*k*.022*(1+dz*2))); X_,Y_=bx0*2,by0*2; s2=cv2.resize(s2,((bx1-bx0)*2,(by1-by0)*2),interpolation=cv2.INTER_LINEAR)[:Q.H-Y_,:Q.W-X_]; R=Q.a[Y_:Y_+s2.shape[0],X_:X_+s2.shape[1]]
                if NY and Q.a.dtype==np.float32 and Q.a.flags.c_contiguous:
                    oc=CTX.get('z') is not None and prof; C,Rm,f=cam(q); tc=1-rgb(T.get('csombra','#5A2E5E')); NY.ombre(Q.a,CTX['z'] if oc else np.zeros((1,1),np.float32),np.ascontiguousarray(s2),int(X_),int(Y_),oc,float(Rm[2,0]),float(Rm[2,1]),float(Rm[2,2]),float(f),float(e),float(zc-C[2]),float(zc),float(min(sombra*1.4,.82)*alfa),float(tc[0]),float(tc[1]),float(tc[2])); s2=s2[:0,:0]; R=Q.a[:0,:0]
                elif CTX.get('z') is not None and prof:   # so escurece o que esta na altura do chao
                    Zs=CTX['z'][Y_:Y_+s2.shape[0],X_:X_+s2.shape[1]]; C,Rm,f=cam(q); yy,xx=np.mgrid[Y_:Y_+s2.shape[0],X_:X_+s2.shape[1]].astype(np.float32); dw=Rm[2,0]*((xx/e-540)/f)+Rm[2,1]*((yy/e-960)/f)+Rm[2,2]; zg=np.where(dw<-1e-4,(zc-C[2])/np.minimum(dw,-1e-4),1e6); s2=s2*np.clip(1-(np.abs(Zs-zg)/(.10*zg+.12)-1)*2,0,1)
                R*=1-(s2*min(sombra*1.4,.82)*alfa)[...,None]*(1-rgb(T.get('csombra','#5A2E5E')))
        # contato: mancha macia onde o pe encosta e um risco escuro sob cada sola
        for bx,al_ in (pes or ()):
            if al_<.10 and dz<.05:
                pp,zz,_=proj(q,m.P+m.dir*bx*U); rx=.175*m.D; ry=max(.075*m.D,1.2); r=Q._r(pp[0],pp[1]+.012*m.D,rx*1.9,ry*1.9)
                if r: a0,a1,b0,b1=r; Y,X=np.mgrid[b0:b1,a0:a1].astype(np.float32); g=np.exp(-(((X/e-pp[0])/rx)**2+((Y/e-pp[1]-.012*m.D)/ry)**2)*1.7)*.92*alfa*min(1,sombra*2)*(1-al_*9); Q.a[b0:b1,a0:a1]*=1-g[...,None]*(1-rgb(T.get('csombra','#5A2E5E'))*.55)
        k_=max(0,1-dz/1.2)*min(1,sombra*1.6)*alfa
        if k_>0:
            pp,zz,f=proj(q,(P[0],P[1],zc)); C,Rm,_=cam(q); rx=.40*m.D*(1+dz*.4); ry=max(rx*max(.24,abs(Rm[2,2])*1.0+.14),2); r=Q._r(pp[0],pp[1],rx*1.8,ry*1.8)
            if r: a0,a1,b0,b1=r; Y,X=np.mgrid[b0:b1,a0:a1].astype(np.float32); g=np.exp(-(((X/e-pp[0])/rx)**2+((Y/e-pp[1])/ry)**2)*2.2)*k_*.62; g=(g*np.clip((CTX['z'][b0:b1,a0:a1]-(zz-.8))/.4,0,1)) if CTX.get('z') is not None and prof else g; Q.a[b0:b1,a0:a1]*=1-g[...,None]*(1-rgb(T.get('csombra','#5A2E5E')))
    # recorte: so a parte desenhada e visivel (mais a margem dos borroes)
    mg=int((.60*d if vol else 0)+4*embaca*e)+8; bx,by,bw,bh=cv2.boundingRect(np.ascontiguousarray(p8[...,3]))
    if bw==0: return m
    cx0,cy0=max(0,bx-mg,-X0-mg),max(0,by-mg,-Y0-mg); cx1,cy1=min(int(w),bx+bw+mg,Q.W-X0+mg),min(int(h),by+bh+mg,Q.H-Y0+mg)
    if cx1-cx0<2 or cy1-cy0<2 or X0+cx0>=Q.W or Y0+cy0>=Q.H or X0+cx1<=0 or Y0+cy1<=0: return m
    if NY and embaca<=0 and Q.top is not None and Q.zf is not None and Q.a.dtype==np.float32 and Q.a.flags.c_contiguous and Q.top.dtype==np.float32 and Q.zf.dtype==np.float32:   # passe unique compilee
        q8=p8[cy0:cy1,cx0:cx1]; X0,Y0=X0+cx0,Y0+cy0; h,w=q8.shape[:2]; es=cl=np.zeros((1,1),np.float32); u3=np.ones(3,np.float32); ce,cz,am=u3,u3,u3
        if vol:
            lx,ly=luz or CTX.get('luz2d',(-.6,-.6)); n=math.hypot(lx,ly)+1e-6; ux,uy=lx/n,ly/n; rf=min(4,max(1,int(d/45))) if min(w,h)>60 else 1; a8=np.ascontiguousarray(q8[...,3]); ap=(cv2.resize(a8,(max(1,w//rf),max(1,h//rf)),interpolation=cv2.INTER_AREA) if rf>1 else a8).astype(np.float32)/255; fx_,fy_=ap.shape[1]/w,ap.shape[0]/h
            def lado(k,sg): b=cv2.GaussianBlur(ap,(0,0),max(.6,sg*d/rf),borderType=cv2.BORDER_REPLICATE); b=cv2.warpAffine(b,np.float32([[1,0,-ux*k*d*fx_],[0,1,-uy*k*d*fy_]]),(ap.shape[1],ap.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); return np.clip(1-b,0,1)
            largo=np.clip(cv2.GaussianBlur(ap,(0,0),(.10*d+.4)/rf)*2.2-.75,0,1); es=cv2.pow(lado(-.17,.105),1.25)*np.float32(ks); cl=cv2.pow(lado(.050,.030),1.6)*np.float32(kr)*largo
            if rf>1: es,cl=[cv2.resize(x,(w,h),interpolation=cv2.INTER_LINEAR) for x in (es,cl)]
            ce,cz,am=[np.asarray(v,np.float32) for v in (1-rgb(T.get('esc','#7A5C9C')),rgb(T.get('luz','#FFE6B8')),np.array(T.get('amb',(1,1,1)),float)*brilho)]
        sx,sy=max(0,-X0),max(0,-Y0); x0,y0=max(0,X0),max(0,Y0); ww,hh=min(Q.W-x0,w-sx),min(Q.H-y0,h-sy)
        if ww<1 or hh<1: return m
        oc=bool(prof and CTX.get('z') is not None); c_=np.ascontiguousarray; sl=(slice(sy,sy+hh),slice(sx,sx+ww)); NY.pose(Q.a,Q.top,Q.zf,CTX['z'] if oc else np.zeros((1,1),np.float32),c_(q8[sl]),c_(es[sl]) if vol else es,c_(cl[sl]) if vol else cl,bool(vol),oc,int(x0),int(y0),ce,cz,am,float(m.z-.10-frente),float(alfa),float(max(m.z-frente*.5,.1))); return m
    p=p8[cy0:cy1,cx0:cx1].astype(np.float32)/255; X0,Y0,X1,Y1=X0+cx0,Y0+cy0,X0+cx1,Y0+cy1; w,h=X1-X0,Y1-Y0
    if embaca>0: p=cv2.GaussianBlur(p,(0,0),embaca*e)
    al=p[...,3]; co=p[...,:3]
    if vol:
        lx,ly=luz or CTX.get('luz2d',(-.6,-.6)); n=math.hypot(lx,ly)+1e-6; ux,uy=lx/n,ly/n
        # volume calcule a taille reduite (tout y est flou), puis agrandi et coupe par l'alpha exact
        rf=2 if d>70 and min(w,h)>40 else 1; ap=cv2.resize(al,(int(w)//rf,int(h)//rf),interpolation=cv2.INTER_AREA) if rf>1 else al; fx_,fy_=ap.shape[1]/w,ap.shape[0]/h
        def lado(k,sg): b=cv2.GaussianBlur(ap,(0,0),max(.6,sg*d)/rf,borderType=cv2.BORDER_REPLICATE); b=cv2.warpAffine(b,np.float32([[1,0,-ux*k*d*fx_],[0,1,-uy*k*d*fy_]]),(ap.shape[1],ap.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); return np.clip(1-b,0,1)
        gde=lambda x: cv2.resize(x,(int(w),int(h)),interpolation=cv2.INTER_LINEAR) if rf>1 else x
        largo=np.clip(cv2.GaussianBlur(ap,(0,0),(.10*d+.4)/rf)*2.2-.75,0,1); es=gde(cv2.pow(lado(-.17,.105),1.25)*ks)*al; cl=gde(cv2.pow(lado(.050,.030),1.6)*kr*largo)*al; ce,cz,am=[np.asarray(v,np.float32) for v in (1-rgb(T.get('esc','#7A5C9C')),rgb(T.get('luz','#FFE6B8')),np.array(T.get('amb',(1,1,1)),float)*brilho)]; es,cl=es.astype(np.float32),cl.astype(np.float32); co=co*(1-es[...,None]*ce); co=co+(al[...,None]-co)*cl[...,None]*cz; co=co*am
    sx0,sy0=max(0,-X0),max(0,-Y0); dx0,dy0=max(0,X0),max(0,Y0); dx1,dy1=min(Q.W,X1),min(Q.H,Y1); al=al[sy0:sy0+dy1-dy0,sx0:sx0+dx1-dx0]; co=co[sy0:sy0+dy1-dy0,sx0:sx0+dx1-dx0]; f=alfa
    if prof and CTX.get('z') is not None: Z=CTX['z'][dy0:dy1,dx0:dx1]; o=np.clip((Z-(m.z-.10-frente))/.06,0,1); al=al*o; co=co*o[...,None]
    Q.a[dy0:dy1,dx0:dx1]=Q.a[dy0:dy1,dx0:dx1]*(1-al[...,None]*f)+co*f
    if Q.top is not None: Q.top[dy0:dy1,dx0:dx1]*=1-al[...,None]*f
    if Q.zf is not None: v=Q.zf[dy0:dy1,dx0:dx1]; v[al*f>.4]=max(m.z-frente*.5,.1)
    return m
class Ator:
    """nome=elenco; P: [(q,(x,y[,z])[,curva])] ou funcao(q); K={q:dict(E,D,inc,cab,v,s,ag,g,...)}; caras=[(q,'nome' ou dict)]
    maos em cabecas a partir do pescoco (x para a direita, y para baixo). pes: 'passo' | 'livre' | 'sentado' | 'fixo'"""
    PAD=dict(E=(-.47,.98),D=(.47,.98),inc=0,cab=0,v=0,s=0,ag=0,g=None,pula=0,alto=1,wE=0,wD=0,pE=(-.17,0),pD=(.17,0))
    def __init__(s,nome,P,K,caras,q0,q1,U=.60,pes='passo',passo=None,sem=0,f=2.7,perna=1.0,liE=None,liD=None,tras=None,frente=None,meio=None,fala=None,pisca=True,treme=0.,box=None,sombra=.5,chao=None,luz=None,extra=None,vento=0.):
        s.__dict__.update(nome=nome,U=U,pes=pes,liE=liE,liD=liD,tras=tras,frente=frente,meio=meio,fala=fala,sem=sem,treme=treme,box=box or (-1.8,1.8,-4.2,.4),sombra=sombra,chao=chao,luz=luz,extra=extra or {},caras=caras,Lp=perna,vento=vento); s.ch=EL[nome]; s.q0=q0-24; s.n=q1-s.q0+4; n=s.n; Qs=np.arange(n)+s.q0
        if callable(P): s.W=np.array([P(max(q,q0-2)) for q in Qs],float); 
        else:
            KP=[(p[0],np.r_[np.array(p[1],float),0][:3],p[2] if len(p)>2 else 'ease') for p in P]; s.W=np.array([CM.entre(KP,q,1,.0) if len(KP)>1 else KP[0][1] for q in Qs])
        V=np.gradient(s.W,axis=0)*CM.FPS; s.vel=np.hypot(V[:,0],V[:,1]); corre=s.vel>2.6; L=np.where(corre,1.9,1.05)*U/.60 if passo is None else np.full(n,passo); s.fase=np.cumsum(s.vel/CM.FPS/L); s.V=V; s.un=np.r_[0,np.flatnonzero(np.diff(np.maximum.accumulate(s.fase))>1e-7)+1]; s.amp=np.clip(np.convolve(np.pad(s.vel,2,mode='edge'),np.ones(5)/5,'valid')/.7,0,1) if pes=='passo' else np.zeros(n); s.cor=np.clip((s.vel-2.0)/1.2,0,1)
        A=lambda k,**m: mola(alvo(K,k,s.q0,n,s.PAD[k] if s.PAD[k] is not None else 0),**m)
        s.E=A('E',f=f*1.05,z=.46,r=-.9); s.D=A('D',f=f*.98,z=.46,r=-.9); s.inc=A('inc',f=f*.85,z=.50,r=-1.0)[:,0]; s.cab=A('cab',f=f*.95,z=.42,r=-.5)[:,0]; s.v=A('v',f=f*1.15,z=.62,r=-.3)[:,0]; s.s=A('s',f=f*1.1,z=.6,r=-.3)[:,0]; s.ag=A('ag',f=f*.95,z=.44,r=-.8)[:,0]; s.ag=s.ag-.62*np.clip(mola(np.clip(s.ag,0,None)[:,None],f=.75,z=1.,r=0.)[:,0],0,None); s.pu=alvo(K,'pula',s.q0,n,0)[:,0]; s.wE=alvo(K,'wE',s.q0,n,0,6)[:,0]; s.wD=alvo(K,'wD',s.q0,n,0,6)[:,0]; s.pE=A('pE',f=f,z=.5,r=-.5); s.pD=A('pD',f=f,z=.5,r=-.5)
        s.giro=A('g',f=f,z=.6,r=-.3)[:,0] if any('g' in k for k in K.values()) else None
        a=np.gradient(V,axis=0)*CM.FPS; s.ax=mola(np.clip(a,-30,30),f=2.2,z=.35,r=0); s.az=mola(np.clip(np.gradient(s.W[:,2])[:,None]*CM.FPS,-6,6),f=2.6,z=.35,r=0)[:,0]
        s.apr={-1:0.,1:0.}; s.vE=np.r_[0,np.hypot(*np.diff(s.E,axis=0).T)]; s.vD=np.r_[0,np.hypot(*np.diff(s.D,axis=0).T)]; s.cE=mola(s.E,f=1.9,z=.40,r=0.); s.cD=mola(s.D,f=1.9,z=.40,r=0.)   # cotovelo atrasa
        s.fc=[]; ant=None   # sobrancelha e olhar com mola
        S4=[];G=[]
        for q in Qs: c=s._cara(q); b=c.get('s') or (0,0); S4.append(b if len(b)==4 else (*b,*b)); G.append(c.get('g',(0,0)))
        s.S4=mola(S4,f=3.6,z=.42,r=.6); s.G=mola(G,f=4.2,z=.7,r=0); r=random.Random(sem*7+len(nome)); s.pis=[]; q=s.q0+r.randint(26,60)
        while pisca and q<q1: s.pis.append(q); q+=r.choice((r.randint(38,90),r.randint(60,100),7))
    def _cara(s,q):
        r={}
        for a,f in s.caras:
            if q>=a: r=f
        return dict(CARA[r]) if isinstance(r,str) else dict(CARA.get(r.get('c'),{}),**r) if r else dict(CARA['neutro'])
    def troca(s,q):
        t=-999; ant=None
        for a,f in s.caras:
            if a<=q: t=a if ant is not None else -999; ant=f
        return q-t
    def _pe(s,i,lado):
        """posicao do pe no mundo e altura; preso no chao na fase de apoio"""
        ap=.60-.22*s.cor[i]; ph=s.fase[i]+(.5 if lado>0 else 0); k=math.floor(ph); u=ph-k; onde=lambda f:np.array([np.interp(f-(.5 if lado>0 else 0),s.fase[s.un],s.W[s.un,j]) for j in (0,1)]+[s.W[i,2]]); a=onde(k+ap/2); b=onde(k+1+ap/2)
        # pe: pisa no calcanhar, assenta, levanta o calcanhar e so entao sai do chao
        if u<ap: v=u/ap; s.apr[lado]=-16*max(0,1-v/.16)+30*suav((v-.66)/.34); return a,0.
        t=(u-ap)/(1-ap); e=t*t*(3-2*t); s.apr[lado]=30+14*math.sin(math.pi*min(1,t*1.6))-46*suav((t-.25)/.75); return a*(1-e)+b*e,math.sin(math.pi*t**.86)*(.17+.40*s.cor[i])
    def quadro(s,q):
        i=int(np.clip(round(q-s.q0),0,s.n-1)); P=s.W[i].copy(); m=Mat(q,P,s.U); t=q/CM.FPS; r=s.sem*1.7; T=s.treme*(math.sin(q*2.6+r)*.5+math.sin(q*4.1+r)*.5); amp=s.amp[i]; cor_=s.cor[i]; h=s.ch.h*s.extra.get('h',1); w=s.ch.w; fs=s.fase[i]; viz=np.clip(np.arange(i-6,i+7),0,s.n-1); dxs=s.V[viz]@m.dir; sns=np.where(np.abs(dxs)>.15,np.sign(dxs),0); sn=float(GA@sns)
        res=math.sin(t*2.5+r); bob=amp*(.030+.085*cor_)*(math.cos(4*math.pi*(fs-.08))); ag=float(s.ag[i])+.012*res; pul=float(s.pu[i]); Lp=s.Lp; hip=np.array([.012*math.sin(t*1.7+r),-(Lp*(1-.46*ag))-bob-pul+(.05*cor_*amp)]); inc=float(s.inc[i])+amp*sn*(5+13*cor_)+1.1*math.sin(t*1.9+r)+T*3-float(np.dot(s.ax[i],m.dir))*.35; est=1+.010*res+float(np.clip(s.az[i]*.02,-.10,.12)); h_=h*est*(1-.10*max(ag,0)); a=math.radians(inc)
        N=hip+np.array([.95*h_*math.sin(a),-.95*h_*math.cos(a)]); ch=math.radians(inc*.55); Hc=N+np.array([.47*math.sin(ch),-.47*math.cos(ch)]); L=lambda p:tuple(np.array(p,float)-Hc)
        p=D(q=q); p.bigo=bool(s.ch.bigode); p.h=h_; p.ang=float(s.cab[i])+.35*inc+.9*math.sin(t*2.1+r*1.3)+T*4+amp*2*math.sin(2*math.pi*fs); vir=float(s.v[i])+sn*.10*amp; p.vira=float(np.clip(vir+.006*math.sin(t*1.3+r),-.2,.2)); p.sobe=float(s.s[i])+.004*math.sin(t*2.7+r); p.giro=float(s.giro[i]) if s.giro is not None else p.vira; p.corpo=(*L(N),inc)
        # pes
        p.pernas=[]; vd=float(GA@np.where(sns!=0,sns,np.where(s.v[viz]>=0,1,-1))); kp=suav((amp-.06)/.36)
        for lado,off in ((-1,s.pE[i]),(1,s.pD[i])):
            pr=0.
            A=N+np.array([lado*s.ch.perna*math.cos(a)-.95*h_*math.sin(a),lado*s.ch.perna*math.sin(a)+.95*h_*math.cos(a)])
            if s.pes=='livre': B=A+np.array([.05*lado+.10*math.sin(t*3.1+lado+r)+off[0]*.4-float(np.dot(s.ax[i],m.dir))*.02,Lp*.93+.04*math.sin(t*2.3+lado)]); J,B=ik(A,B,Lp*.52,Lp*.52,-vd)
            elif s.pes=='sentado': J=A+np.array([vd*Lp*.44,.02]); B=J+np.array([vd*.03+.03*math.sin(t*2+lado),Lp*.46])
            else:
                par=np.array([off[0]+lado*.0,off[1]]) 
                if amp>.01: W_,al=s._pe(i,lado); wl=m.loc(W_); par=par*(1-amp)+(np.array([wl[0]+lado*.05,wl[1]])+[0,-al])*amp
                if pul>0: par=par+[0,-pul*.86]
                B=par; J,_=ik(A,B,Lp*.502,Lp*.502,1); B=np.array(B); M_=(A+B)/2; hJ=float(np.hypot(*(J-M_)))/Lp; J=M_+(J-M_)*(.38+.62*suav(hJ/.26))*(-vd*float(np.clip((B[1]-A[1])/.2,-1,1))*kp-lado*.62*(1-kp)); pr=s.apr[lado]*amp if amp>.01 else 0.; pr=pr+min(1,pul/.12)*26 if pul>0 else pr
            p.pernas.append(dict(s=lado,a=L(A),b=L(B),j=L(J),pe=vd*(1. if amp>.3 else .82) if s.pes!='livre' else lado*.8,pr=pr if s.pes!='livre' else 24+10*math.sin(t*2.7+lado)))
        # bracos
        p.bracos=[]; J_={}
        for lado,X_,w_,li in ((-1,s.E[i],s.wE[i],s.liE),(1,s.D[i],s.wD[i],s.liD)):
            c_,s_=math.cos(a*.5),math.sin(a*.5); sh=N+np.array([lado*w[0]*.93*math.cos(a)-.085*math.sin(a),lado*w[0]*.93*math.sin(a)+.085*math.cos(a)]); b=X_+np.array([.014*math.sin(t*2.6+lado+r),.014*math.sin(t*3.1+lado*2+r)]); sw=amp*(.24+.34*cor_)*math.sin(2*math.pi*fs+(0 if lado>0 else math.pi))*(1-min(1,abs(X_[1]-.98)*1.6)); b[0]=b[0]*(1-suav((-b[1]-.48)/.14))+lado*max(abs(b[0]),.74)*suav((-b[1]-.48)/.14); perto=(-.54<b[1]<-.18) and abs(b[0])<.62; b=b+np.array([sw,-abs(sw)*.35-.30*cor_*amp*(1-min(1,abs(X_[1]-.98)*1.6))]); B=N+np.array([b[0]*c_-b[1]*s_,b[0]*s_+b[1]*c_])
            if li is not None and w_>.001: B=B*(1-w_)+m.loc(li(q))*w_
            B=B+np.array([T*.05,T*.03]); XX=s.E if lado<0 else s.D; o_=np.array([lado*w[0]*.93,.085]); dob=np.zeros(2)
            for g_,v_ in zip(GA,viz): xb=XX[v_].copy(); kx=suav((-xb[1]-.48)/.14); xb[0]=xb[0]*(1-kx)+lado*max(abs(xb[0]),.74)*kx; d_=xb-o_; dl=float(np.hypot(*d_))+1e-6; dob+=g_*np.array([-d_[1],d_[0]])/dl*math.sqrt(max(.281-min(dl,1.06)**2/4,0))*lado_cot(d_,lado)
            J,B=ik(sh,B,.52,.54,lado_cot(B-sh,lado)); M_=(sh+B)/2; J=M_+dob*(1-w_)+(J-M_)*w_ if li is not None and w_>.001 else M_+dob
            lag=((s.cE if lado<0 else s.cD)[i]-X_)*.42; J=J+np.clip(lag,-.16,.16); ve=float((s.vE if lado<0 else s.vD)[i]); aber=s.extra.get('m%s'%('E' if lado<0 else 'D'),float(np.clip(.34+ve*5+(.45 if B[1]<sh[1]-.12 else 0),0,1))*(1-.9*min(1,w_*1.2))); g=dict(ab=aber,s=lado,a=L(sh),b=L(B),j=L(J),z=s.extra.get('z%s'%('E' if lado<0 else 'D'),2 if perto else 1)); p.bracos.append(g); J_['E' if lado<0 else 'D']=L(B); J_['c'+('E' if lado<0 else 'D')]=L(J)
        # rosto
        f=s._cara(q); f['s']=tuple(s.S4[i]); g=s.G[i]; f['g']=(float(g[0]+.12*math.sin(t*.9+r)),float(g[1]+.08*math.sin(t*1.3+r))); tr=s.troca(q); p.reb=(reb(tr),reb(tr,.42,.74),0,1-.075*(1-reb(tr,1.,.62,.32))-float(np.clip(s.az[i]*.012,-.06,.06)))
        for a_ in s.pis:
            if a_<=q<a_+4 and f.get('o') not in ('feliz','dorme','fecho'): f['o']='sono' if q in (a_,a_+3) and f.get('o')=='lido' else 'fecho'
        if tr in (0,) and f.get('o') not in ('feliz','dorme'): f['o']='fecho'
        if f.get('b') in ('falo','grito') and s.fala and s.fala[0]<=q<=s.fala[1]: f['fala']=CTX['boca'][min(q,len(CTX['boca'])-1)]
        p.cara=f; p.hp=-p.sobe*60; s.J=J_; s.L=L; s.m=m; s.Hc=Hc; s.N=N; [p.__setitem__(k,v) for k,v in s.extra.items() if k not in ('h','zE','zD','mE','mD')]
        if s.tras: p.tras=lambda c,g_:s.tras(c,s,q)
        if s.meio: p.meio=lambda c,g_:s.meio(c,s,q)
        if s.frente: p.frente=lambda c,g_:s.frente(c,s,q)
        return m,p,Hc
    def desenha(s,Q,q,**k):
        m,p,Hc=s.quadro(q)
        if not m.ok: return
        def fn(c): c.save(); boneco(c,s.nome,p,float(Hc[0]),float(Hc[1]),1.0); c.restore()
        return sprite(Q,q,s.W[int(np.clip(q-s.q0,0,s.n-1))],s.U,fn,s.box,s.sombra,s.chao,mat=m,luz=s.luz,pes=None if s.pes in ('livre','sentado') else [(b['b'][0]+Hc[0],max(0,-(b['b'][1]+Hc[1]))) for b in p.pernas],**k)
def turma(nomes,pos,q0,q1,caras,sem=1,U=.60,festa=None,olha=None,**k):
    """plateia: cada um com ritmo proprio. festa=(q0,q1): pula com os bracos para cima"""
    R=random.Random(sem); T=[]
    for j,P in enumerate(pos):
        K={q0-30:dict(E=(-.44+R.uniform(-.05,.05),.98),D=(.44,.98),v=(olha(P) if olha else R.uniform(-.1,.1)),cab=R.uniform(-4,4))}
        if festa:
            q=festa[0]+R.randint(0,14)
            while q<festa[1]: p=R.randint(9,13); K[q]=dict(E=(-.62-R.random()*.15,-.55-R.random()*.35),D=(.62+R.random()*.15,-.55-R.random()*.35),pula=.0,ag=.22,ramp=4); K[q+4]=dict(E=(-.50,-.80),D=(.50,-.85),pula=.24+R.random()*.16,ag=-.08,ramp=4); K[q+8]=dict(pula=0,ag=.12,ramp=4); q+=p+4
        c=[(a+(R.randint(0,7) if a>q0 else 0),R.choice(f) if isinstance(f,(list,tuple)) else f) for a,f in caras]; T.append(Ator(nomes[j%len(nomes)] if sem>=0 else R.choice(nomes),[(q0,P)],K,c,q0,q1,U=U*R.uniform(.94,1.05),sem=j*3+sem,**k))
    return T
def pinta(Q,q,A,**k):
    """desenha do mais longe para o mais perto"""
    L=[]
    for a in A: i=int(np.clip(q-a.q0,0,a.n-1)); L.append((-proj(q,a.W[i])[1],id(a),a))
    for _,_,a in sorted(L,key=lambda x:x[:2]): a.desenha(Q,q,**k)
