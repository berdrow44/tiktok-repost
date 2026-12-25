# fx.py: base dos efeitos 2D (fumaca, brilho, faisca, estrela). Coordenadas sempre em px de 1080x1920; s.e = escala de saida
import numpy as np, cv2, math, skia
cv2.setNumThreads(1)
def rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)/255
def lp(q,T):
    """interpolacao por partes: T={q: numero ou tupla}"""
    ks=sorted(T); v=np.array([np.atleast_1d(np.array(T[k],float)) for k in ks]); r=np.array([np.interp(q,ks,v[:,i]) for i in range(v.shape[1])]); return float(r[0]) if len(r)==1 else r
def env(q,a,b,c,d): """sobe de a ate b, fica, desce de c ate d"""; return float(np.interp(q,[a,b,c,d],[0,1,1,0])) if a<=q<=d else 0.0
def suav(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rampa(t,C):
    C=np.array([rgb(c) if isinstance(c,str) else c for c in C],np.float32); x=np.clip(t,0,.9999)*(len(C)-1); i=x.astype(np.int32); f=(x-i)[...,None]; return C[i]*(1-f)+C[np.minimum(i+1,len(C)-1)]*f
N=1024; _ru={}
def ruido(k,beta=1.9,fmin=3,fmax=400):
    """ruido fractal que se repete sem emenda; media 0, desvio 1"""
    ch=(k,beta,fmin,fmax)
    if ch not in _ru:
        g=np.random.default_rng(1000+k); f=np.fft.rfft2(g.standard_normal((N,N))); y=np.fft.fftfreq(N)[:,None]*N; x=np.fft.rfftfreq(N)[None]*N; r=np.hypot(x,y); w=np.where((r>=fmin)&(r<=fmax),1/np.maximum(r,1)**(beta/2+.5),0); a=np.fft.irfft2(f*w,(N,N)); _ru[ch]=(a/a.std()).astype(np.float32)
    return _ru[ch]
def pega(R,X,Y): return cv2.remap(R,np.mod(X,N).astype(np.float32),np.mod(Y,N).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
_est={}
def _estrela(n,fino,T=257):
    ch=(n,fino)
    if ch not in _est:
        y,x=np.mgrid[-1:1:T*1j,-1:1:T*1j].astype(np.float32); r=np.hypot(x,y); a=np.exp(-(r/.085)**2)*1.5+.30*np.exp(-(r/.26)**2)
        for k in range(n):
            t=math.pi*k/(n/2)/2*2 if False else math.pi*2*k/n; u=x*math.cos(t)+y*math.sin(t); v=-x*math.sin(t)+y*math.cos(t); c=1.0 if k%2==0 or n<=4 else .55; a+=c*np.exp(-np.abs(v)/(fino*(1-np.clip(u,0,1))+1e-3))*np.clip(1-u/c,0,1)**2.2*(u>0)*.9
        _est[ch]=np.clip(a*np.clip((1-r)/.15,0,1),0,2)
    return _est[ch]
_spr={}
def _sprite(i,macio,amp,luz,somb,gran,T=112,n_=16):
    """um floco: alfa com borda irregular e macia, e variacao de tom com luz de um lado (premultiplicada)"""
    ch=(i%(n_*4),round(macio,2),round(amp,2),luz,round(somb,2),round(gran,2))
    if ch not in _spr:
        k=ch[0]%n_; fl=ch[0]//n_; y,x=np.mgrid[-1:1:T*1j,-1:1:T*1j].astype(np.float32); d=np.hypot(x,y); X,Y=(x if fl&1 else -x),(y if fl&2 else -y); n=pega(ruido(31,2.6,2,12),X*92+k*173.3,Y*92+k*91.7); n2=pega(ruido(32,2.1,9,60),X*92+k*37.1,Y*92+k*211.9)
        a=suav(1-d-amp*.36+n*amp*.30+n2*amp*.13,0,macio)*suav(1-d,0,.10); t=somb*(x*luz[0]+y*luz[1])+gran*(n*.7+n2*.45); _spr[ch]=np.dstack([a,a*t]).astype(np.float32)
    return _spr[ch]
class Quadro:
    mascara=None; top=None; zf=None
    def __init__(s,a,esc): s.a=a; s.e=esc; s.H,s.W=a.shape[:2]
    # ---- recorte
    def _r(s,x,y,rx,ry=None):
        ry=ry or rx; e=s.e; x0,x1=int(max(0,(x-rx)*e)),int(min(s.W,(x+rx)*e+1)); y0,y1=int(max(0,(y-ry)*e)),int(min(s.H,(y+ry)*e+1)); return (x0,x1,y0,y1) if x1>x0 and y1>y0 else None
    def tela(s,sl,g): b=s.a[sl]; s.a[sl]=1-(1-b)*(1-np.clip(g,0,1))
    def brilho(s,x,y,r,cor,f=1.0,ry=None):
        """luz redonda e macia somada por cima"""
        if f<=0: return
        R=s._r(x,y,r*2.4,(ry or r)*2.4)
        if not R: return
        x0,x1,y0,y1=R; Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32); d=((X/s.e-x)/r)**2+((Y/s.e-y)/(ry or r))**2; s.tela((slice(y0,y1),slice(x0,x1)),(np.exp(-d*1.4)*f)[...,None]*rgb(cor))
    def estrela(s,x,y,r,cor='#FFF3C8',f=1.0,ang=0,n=4,fino=.016):
        if f<=0 or r<=0: return
        T=_estrela(n,fino); k=2*r*s.e/T.shape[0]; R=s._r(x,y,r*1.42)
        if not R: return
        x0,x1,y0,y1=R; M=cv2.getRotationMatrix2D((T.shape[1]/2,T.shape[0]/2),ang,k); M[0,2]+=x*s.e-T.shape[1]/2-x0; M[1,2]+=y*s.e-T.shape[0]/2-y0; g=cv2.warpAffine(T,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR if k>.5 else cv2.INTER_AREA); s.tela((slice(y0,y1),slice(x0,x1)),g[...,None]*f*(rgb(cor)*.75+.25))
    # ---- vetor
    def pinta(s,fn,luz=None,gan=1.0,alfa=1.0,oper='normal',mascara=None):
        """fn(canvas) em px de 1080x1920; luz=raio do halo somado em volta"""
        S=skia.Surface(s.W,s.H); c=S.getCanvas(); c.clear(0); c.scale(s.e,s.e); fn(c); p=np.array(S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType)).astype(np.float32)/255
        if mascara is not None: p=p*mascara[...,None]
        al=p[...,3:]*alfa; co=p[...,:3]*alfa
        if oper=='mult': s.a*=1-al*(1-np.where(al>1e-4,co/np.maximum(al,1e-4),1))
        elif s.top is not None: s.top=s.top*(1-al)+p*alfa   # letra e desenho de tela ficam fora do desfoque
        else: s.a=s.a*(1-al)+co
        if luz:
            for r,g in ((luz,.9),(luz*3,.5)): s.a=1-(1-s.a)*(1-np.clip(cv2.GaussianBlur(p[...,:3],(0,0),max(r*s.e,.6))*g*gan,0,1))
    def atores(s,fn,luz=(-.62,-.62),D=None,sol='#FFE6B8',somb='#7A5C9C',kr=.34,ks=.42):
        """pinta os personagens com volume: lado da luz ganha um fio claro, lado oposto escurece para o lilas"""
        S=skia.Surface(s.W,s.H); c=S.getCanvas(); c.clear(0); c.scale(s.e,s.e); fn(c); p=np.array(S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType)).astype(np.float32)/255; al=p[...,3]
        ys,xs=np.where(al>.01)
        if not len(ys): return
        d=float(np.clip((D or 200)*s.e,6,520)); m=int(d*.5)+4; y0,y1,x0,x1=max(0,ys.min()-m),min(s.H,ys.max()+m+1),max(0,xs.min()-m),min(s.W,xs.max()+m+1); sl=(slice(y0,y1),slice(x0,x1)); p=p[sl]; al=al[sl]; h,w=al.shape; n=np.hypot(*luz)+1e-6; ux,uy=luz[0]/n,luz[1]/n
        def lado(k,sg):   # quanto da silhueta falta andando para um lado
            b=cv2.GaussianBlur(al,(0,0),max(.6,sg*d),borderType=cv2.BORDER_REPLICATE); return al*np.clip(1-cv2.warpAffine(b,np.float32([[1,0,-ux*k*d],[0,1,-uy*k*d]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),0,1)
        esc=lado(-.17,.105)**1.25*ks; largo=np.clip(cv2.GaussianBlur(al,(0,0),.10*d+.4)*2.2-.75,0,1); cl=lado(.050,.030)**1.6*kr*largo; co=p[...,:3]*(1-esc[...,None]*(1-rgb(somb))); co=co+(al[...,None]-co)*cl[...,None]*rgb(sol); s.a[sl]=s.a[sl]*(1-al[...,None])+co
    def cor(s,mask,cor,f=1.0): m=(mask*f)[...,None] if mask.ndim==2 else mask*f; s.a=s.a*(1-m)+rgb(cor)*m
    def grade(s):
        if not hasattr(s,'_g'): Y,X=np.mgrid[0:s.H,0:s.W].astype(np.float32); s._g=(X/s.e,Y/s.e)
        return s._g
    def feixe(s,x,y,ang,abre,comp,cor,f=.3,seed=0,q=0):
        """feixe de luz macio saindo de um ponto"""
        X,Y=s.grade(); dx,dy=X-x,Y-y; r=np.hypot(dx,dy); t=np.arctan2(dy,dx)-ang; t=(t+math.pi)%(2*math.pi)-math.pi; m=np.exp(-(t/abre)**2*1.6)*np.clip(1-r/comp,0,1)**1.3; s.tela((slice(None),slice(None)),(m*f)[...,None]*rgb(cor))
    # ---- fumaca: muitos sprites macios sobrepostos (como particulas de motor de jogo)
    def nuvem(s,P,cores,luz=(.5,-.8),esc=.5,amp=.5,macio=.6,somb=.16,gran=.10,alfa=1.0,dob=0.0,fase=0.0,fdob=1.0,seed=0,soma=0.0,tint=None):
        """P: [(x,y,rx,tom,alfa[,ry[,id]])] na ordem de pintura; cores: rampa do escuro ao claro; dob: px de dobra por ruido; gran: variacao de tom dentro do sprite"""
        L=[]
        for i,p in enumerate(P):
            if p[4]>.004 and p[2]>1: L.append((p[0],p[1],p[2],p[3],p[4],p[5] if len(p)>5 and p[5] else p[2],int(p[6]) if len(p)>6 else i))
        if not L: return
        w=s.e*esc; Q=np.array(L,np.float32); mg=np.maximum(Q[:,2],Q[:,5])+dob*2; X0=max(0,int((Q[:,0]-mg).min()*w)); X1=min(int(math.ceil(s.W*esc)),int((Q[:,0]+mg).max()*w)+2); Y0=max(0,int((Q[:,1]-mg).min()*w)); Y1=min(int(math.ceil(s.H*esc)),int((Q[:,1]+mg).max()*w)+2)
        if X1-X0<3 or Y1-Y0<3: return
        G=np.zeros((Y1-Y0,X1-X0,2),np.float32)
        for x,y,rx,tom,al,ry,k in L:
            sp=_sprite(k*5+seed,macio,amp,luz,somb,gran); T=sp.shape[0]; a0,a1=max(0,int((x-rx)*w)-X0),min(X1-X0,int((x+rx)*w)+2-X0); b0,b1=max(0,int((y-ry)*w)-Y0),min(Y1-Y0,int((y+ry)*w)+2-Y0)
            if a1-a0<1 or b1-b0<1: continue
            fx_,fy_=2*rx*w/T,2*ry*w/T; g=cv2.warpAffine(sp,np.float32([[fx_,0,(x-rx)*w-X0-a0],[0,fy_,(y-ry)*w-Y0-b0]]),(a1-a0,b1-b0),flags=cv2.INTER_LINEAR if min(fx_,fy_)>.45 else cv2.INTER_AREA); a=g[...,0]*al; b=G[b0:b1,a0:a1]; b*=(1-a)[...,None]; b[...,0]+=a; b[...,1]+=a*tom+g[...,1]*al
        if dob:
            Y,X=np.mgrid[Y0:Y1,X0:X1].astype(np.float32); u=X/w*fdob; v=Y/w*fdob+fase; d1=(pega(ruido(41,2.6,3,22),u,v)*.8+pega(ruido(43,2.2,9,60),u,v)*.34)*dob*w; d2=(pega(ruido(42,2.6,3,22),u,v)*.8+pega(ruido(44,2.2,9,60),u,v)*.34)*dob*w; G=cv2.remap(G,X-X0+d1,Y-Y0+d2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        A=G[...,0]; C=rampa(G[...,1]/np.maximum(A,1e-4),cores); C=C*A[...,None]; x0,y0=int(X0/esc),int(Y0/esc); H=cv2.resize(np.dstack([C,A]),(int(round((X1-X0)/esc)),int(round((Y1-Y0)/esc))),interpolation=cv2.INTER_LINEAR)[:s.H-y0,:s.W-x0]; H=np.clip(H,0,1)*alfa; sl=(slice(y0,y0+H.shape[0]),slice(x0,x0+H.shape[1]))
        if s.mascara is not None: H=H*s.mascara[sl][...,None]
        s.a[sl]=s.a[sl]*(1-H[...,3:])+H[...,:3]
        if soma: s.tela(sl,H[...,:3]*soma)
    # ---- faiscas
    def faiscas(s,q,E,halo=5,gan=.9):
        """E: [dict(q0,n,p=(x,y),ang=(a,b) graus (0=direita, -90=cima),v=(min,max) px/quadro,g,vida=(min,max),seed,cor=[quente..frio],esp,arr,atraso)]"""
        L=[]
        for e in E:
            t0=q-e['q0']
            if t0<0 or t0>e.get('atraso',0)+e['vida'][1]: continue
            r=np.random.default_rng(e.get('seed',0)+e['q0']*7); n=e['n']; an=np.radians(r.uniform(*e['ang'],n)); v=r.uniform(*e['v'],n)*r.uniform(.55,1,n); vi=r.uniform(*e['vida'],n); at=r.uniform(0,e.get('atraso',0)+1e-6,n); k=e.get('arr',.06); g=e.get('g',1.2); esp=r.uniform(.6,1.25,n)*e.get('esp',5); px=e['p'][0]+r.normal(0,e.get('esp0',4),n); py=e['p'][1]+r.normal(0,e.get('esp0',4),n)
            pos=lambda t,i:(px[i]+math.cos(an[i])*v[i]*(1-math.exp(-k*t))/k,py[i]+math.sin(an[i])*v[i]*(1-math.exp(-k*t))/k+.5*g*t*t)
            for i in range(n):
                t=t0-at[i]
                if t<0 or t>vi[i]: continue
                f=t/vi[i]; a=pos(t,i); b=pos(max(0,t-e.get('rastro',.7)),i); L.append((a,b,esp[i]*(1-.55*f),f,e.get('cor',('#FFFBE0','#FFD873','#F59A34')),min(1,(1-f)*2.2)*(1 if r.random()>.0 else 0)))
        if not L: return
        def fn(c):
            for a,b,w,f,cs,al in L:
                co=rampa(np.array([f]),cs)[0]; c.drawLine(*a,*b,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeCap=skia.Paint.kRound_Cap,StrokeWidth=w,Color4f=skia.Color4f(float(co[0]),float(co[1]),float(co[2]),float(al))))
        s.pinta(fn,luz=halo,gan=gan)
def florada(a,e,lim=.80,gan=.30,r=(9,34)):
    """bloom: o que passa do limiar ilumina em volta"""
    l=a.max(2); m=np.clip((l-lim)/(1-lim),0,1)[...,None]*a; h,w=a.shape[:2]; p=cv2.resize(m,(w//4,h//4),interpolation=cv2.INTER_AREA); b=sum(cv2.GaussianBlur(p,(0,0),max(x*e/4,.5))*g for x,g in zip(r,(.55,.45))); return 1-(1-a)*(1-np.clip(cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR)*gan,0,1))
