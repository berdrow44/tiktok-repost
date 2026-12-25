# turbo.py : composition rapide. Decor = quelques vues par plan, deplacees en 3D par la carte graphique ; flous et finitions sur carte graphique ; personnages dessines par le processeur.
# python turbo.py cles HISTOIRE [CLIPS]                                 -> liste des vues de decor a calculer (pour cena3_turbo.py)
# python turbo.py rend HISTOIRE CLIPS|todos QUADROS|tudo ESC DECORS SORTIE [N]
import sys,os,time,math,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); H=os.path.abspath(sys.argv[2]) if len(sys.argv)>2 else D; sys.path[:0]=[D,H]
OVER=float(os.environ.get('OVER','1.20'))          # marge autour du cadre des vues de decor
def cles(plano,CM,cl,saut=60,px=100.):
    """images ou calculer le decor : assez rapprochees pour que le cadre ne bouge jamais de plus de px entre deux vues"""
    P=plano.CLIPES[cl]; a,b=P['q']
    if P.get('vivo'): return list(range(a,b+1))     # objets 3D qui bougent : une vue par image, comme avant
    P={**P,'treme':()}; G=[CM.posec(P,q) for q in range(a,b+1)]      # les secousses sont refaites par le deplacement de la vue
    def ecart(i,j):
        C0,R0,f0,F0=G[i]; C1,R1,f1,F1=G[j]; m=0
        for d in (max(1.2,F0*.7),F0,60.):
            for u,v in ((-.45,-.8),(.45,-.8),(0,0),(-.45,.8),(.45,.8)):
                X=C1+R1@np.array([u*1080/f1,v*1080/f1,1.])*d; Y=R0.T@(X-C0)
                if Y[2]<.1: return 1e9
                m=max(m,math.hypot(Y[0]/Y[2]*f0-u*1080,Y[1]/Y[2]*f0-v*1080))
        return m
    K=[0]; n=b-a
    while K[-1]<n:
        i=K[-1]; j=i+1
        while j<n and j-i<saut and ecart(i,j+1)<px: j+=1
        K.append(j)
    return [a+k for k in K]
# ------------------------------------------------------------------ dessin des personnages (processeur)
def _vues(noms,H_,W):
    from multiprocessing import shared_memory as SM
    s=SM.SharedMemory(name=noms); n=H_*W; b=np.ndarray((n*9,),np.float32,buffer=s.buf); return s,b[:n*3].reshape(H_,W,3),b[n*3:n*4].reshape(H_,W),b[n*4:n*5].reshape(H_,W),b[n*5:].reshape(H_,W,4)
def ouvrier(ent,sor,noms,H_,W,esc,hist):
    import cv2; cv2.setNumThreads(1)
    import rapide; cv2.GaussianBlur=rapide.flou
    from fx import Quadro; import camera as CM, ator, plano, cena2d, traceback
    V=[_vues(n,H_,W) for n in noms]; sor.put(('pret',0,0,None))
    while True:
        t=ent.get()
        if t is None: return
        cl,q,i=t
        try:
            _,A,z,zf,top=V[i]; P=plano.CLIPES[cl]; ca={}; cam=lambda x:(ca.setdefault(x,CM.posec(P,x)[:3]) if x not in ca else ca[x]); ator.CTX.clear(); T=dict(plano.TONS,**P.get('tons',{})); ator.CTX.update(cam=cam,z=z,sol=P.get('sol',plano.SOL),tons=T,boca=plano.BOCA,q=q); C,R,f=cam(q); s=-np.array(ator.CTX['sol'],float); l2=(float(s@R[:,0]),float(s@R[:,1])); ator.CTX['luz2d']=l2 if math.hypot(*l2)>.25 else (-.5,-.8)
            Q=Quadro(A,esc); Q.z=z; zf[:]=z; Q.zf=zf; top[:]=0; Q.top=top; getattr(cena2d,cl)(Q,q)
            if Q.a is not A: A[:]=Q.a
            if Q.zf is not zf: zf[:]=Q.zf
            if Q.top is not top: top[:]=Q.top
            sor.put(('ok',(cl,q),i,bool(top[::3,::3,3].any())))
        except Exception: sor.put(('err',(cl,q),i,traceback.format_exc()[-900:]))
# ------------------------------------------------------------------ carte graphique
def rend():
    import torch,torch.nn.functional as Fn,cv2; import camera as CM,plano,lente
    from fx import rgb; from multiprocessing import Process,Queue,shared_memory as SM; from concurrent.futures import ThreadPoolExecutor
    cls=list(plano.CLIPES) if sys.argv[3]=='todos' else sys.argv[3].split('+'); esc=float(sys.argv[5]); DEC,SAI=sys.argv[6:8]; N=int(sys.argv[8]) if len(sys.argv)>8 else 8; W,H_=int(round(1080*esc)),int(round(1920*esc)); g_=torch.device('cuda' if torch.cuda.is_available() and os.environ.get('CPU')!='1' else 'cpu'); g_.type=='cpu' and torch.set_num_threads(max(2,(os.cpu_count() or 4)//(1 if os.environ.get('CPU')!='1' else 3))); torch.set_grad_enabled(False); torch.backends.cudnn.benchmark=True
    def qs(cl):
        a,b=plano.CLIPES[cl]['q']; s=sys.argv[4]
        if s=='tudo': return list(range(a,b+1))
        r=[]
        for p in s.split(','):
            if '-' in p: x,y=p.split('-'); r+=range(int(x),int(y)+1)
            else: r.append(int(p))
        return [q for q in r if a<=q<=b]
    _k={}
    def g1(x,s):
        if s not in _k: n=max(1,int(math.ceil(s*3))); t=torch.arange(-n,n+1,device=g_,dtype=torch.float32); k=torch.exp(-.5*(t/s)**2); _k[s]=(k/k.sum(),n)
        k,n=_k[s]; c=x.shape[1]; x=Fn.conv2d(Fn.pad(x,(n,n,0,0),mode='reflect'),k.view(1,1,1,-1).expand(c,1,1,-1),groups=c); return Fn.conv2d(Fn.pad(x,(0,0,n,n),mode='reflect'),k.view(1,1,-1,1).expand(c,1,-1,1),groups=c)
    up=lambda x,h,w: x if x.shape[2:]==(h,w) else Fn.interpolate(x,(h,w),mode='bilinear',align_corners=False)
    def flou(x,s):
        f=min(int(s/2.4),16) if s>=5 else 1
        if f<2: return g1(x,round(s,3))
        h,w=x.shape[2:]; b=Fn.interpolate(x,(round(h/f),round(w/f)),mode='area'); return up(g1(b,round(max(s*s-f*f/6.,1.)**.5/f,3)),h,w)
    def disc(x,r):
        ch=('d',round(r,3))
        if ch not in _k: _k[ch]=torch.from_numpy(lente._disco(r)).to(g_)
        k=_k[ch]; n=k.shape[0]//2; c=x.shape[1]; return Fn.conv2d(Fn.pad(x,(n,)*4,mode='replicate'),k[None,None].expand(c,1,-1,-1),groups=c)
    lum=torch.tensor([.3,.59,.11],device=g_).view(1,3,1,1)
    def textura(a,f):
        y=(a*lum).sum(1,True); d=.42*(y-flou(y,2.2*esc+.3))+.20*(y-flou(y,16*esc)); ce=((a[:,2:]-a[:,:1]+.02)*5).clamp(0,1)*((y-.35)*4).clamp(0,1); return (a+f*torch.tanh(d*4)/4*(1-.85*flou(ce,6*esc+.3))).clamp(0,1)
    def florada(a,gan,lim=.82):
        l=a.amax(1,True); m=((l-lim)/(1-lim)).clamp(0,1)*a; p=Fn.interpolate(m,(H_//4,W//4),mode='area'); b=sum(flou(p,max(x*esc/4,.5))*k for x,k in ((9,.55),(34,.45))); return 1-(1-a)*(1-(up(b,H_,W)*gan).clamp(0,1))
    def desfoca(a,z,F,ab,folga=.10):
        e=esc; c=ab*e*((z-F)/z.clamp(min=.03)).clamp(-1.5,1.); c=torch.sign(c)*(c.abs()-folga*ab*e).clamp(min=0); fr=(-c).clamp(0,34*e); fu=c.clamp(0,34*e); lin=a.clamp(min=0)**2.2; y=(lin*lum).sum(1,True); lin=lin*(1+2.2*((y-.62)/.38).clamp(0,1)**2); out=lin.clone(); R=[r*e for r in (1.6,3.2,6,10.5,17,27)]; P={1:(lin,fu,fr)}
        def niv(f):
            if f not in P: P[f]=tuple(Fn.interpolate(x,(H_//f,W//f),mode='area') for x in (lin,fu,fr))
            return P[f]
        m=float(fu.max())
        for i,r in enumerate(R):
            ant=R[i-1] if i else 0.
            if m<=ant*1.02: break
            f=1 if r<3 else 2 if r<14 else 4; l,u,_=niv(f); w=((u-ant*.45)/(r*.35+1e-3)).clamp(0,1)+1e-4; n=disc(torch.cat([l*w,w],1),r/f); out=out+(up(n[:,:3]/n[:,3:],H_,W)-out)*((fu-ant)/(r-ant)).clamp(0,1)
        if float(fr.max())>1.2*e:
            for lo,r in ((1.2,5.),(6.,12.),(13.,24.)):
                f=2 if r<14 else 4; l,_,v=niv(f); w=((v-lo*e)/(2.5*e)).clamp(0,1)*(((r*1.9*e-v)/(3*e)).clamp(0,1) if r<20 else 1)
                if float(w.max())<.02: continue
                n=disc(torch.cat([l*w,w],1),r*e/f); al=n[:,3:]; out=out+(up(n[:,:3]/al.clamp(min=1e-3),H_,W)-out)*up((al*1.15).clamp(0,1),H_,W)
        s=out.clamp(min=0)**(1/2.2); return torch.where(s>.92,.92+.08*(1-torch.exp(-(s-.92)/.08)),s)
    # ---- decor : la vue la plus proche avant et apres, deplacees selon la distance de chaque point
    vy,vx=torch.meshgrid((torch.arange(H_,device=g_)+.5)/esc-960,(torch.arange(W,device=g_)+.5)/esc-540,indexing='ij'); T_=lambda x:torch.tensor(np.asarray(x,np.float32),device=g_)
    vues={}
    def vue(cl,k):
        if (cl,k) not in vues:
            for c in [c for c in vues if c[0]!=cl or c[1]<k-200]: del vues[c]
            a=cv2.imread(f'{DEC}/{cl}/q{k:04d}.png'); z=cv2.imread(f'{DEC}/{cl}/z{k:04d}.png',-1); assert a is not None and z is not None,f'decor manquant {cl} {k}'; z=z if z.ndim==2 else z[...,0]; a=torch.from_numpy(a[:,:,::-1].copy()).to(g_).permute(2,0,1)[None].float()/255; z=.05*2**(torch.from_numpy(z.astype(np.float32)).to(g_)[None,None]/65535*18); zp=-Fn.max_pool2d(-z,5,1,2); P_=plano.CLIPES[cl]; C,R,f=CM.posec(P_ if P_.get('vivo') else {**P_,'treme':()},k)[:3]; vues[cl,k]=(a,z,zp,T_(C),T_(R),f/OVER)
        return vues[cl,k]
    def deplace(v,C,R,f):
        a,z,zp,C0,R0,f0=v; ray=vx[...,None]/f*R[:,0]+vy[...,None]/f*R[:,1]+R[:,2]; d=None
        lire=lambda im,x,y,mo: Fn.grid_sample(im,torch.stack([x/540,y/960],-1)[None],mode=mo,padding_mode='border',align_corners=False)
        def vers(d): Y=(C+ray*d[...,None]-C0)@R0; w=Y[...,2].clamp(min=.05); return Y[...,0]/w*f0,Y[...,1]/w*f0
        x,y=vers(torch.full_like(vx,1e4)); d=lire(zp,x,y,'nearest')[0,0]
        for i in range(7):
            x,y=vers(d); zs=lire(z,x,y,'nearest')[0,0]; X=C0+(x[...,None]/f0*R0[:,0]+y[...,None]/f0*R0[:,1]+R0[:,2])*zs[...,None]-C; n=X@R[:,2]; d=n.clamp(min=.05)
        x,y=vers(d); err=torch.hypot((X@R[:,0])/d*f-vx,(X@R[:,1])/d*f-vy); conf=torch.exp(-(err/2.5)**2)*((540-x.abs())/8).clamp(0,1)*((960-y.abs())/8).clamp(0,1); return lire(a,x,y,'bicubic').clamp(0,1),d,conf
    KS={cl:cles(plano,CM,cl) for cl in cls}
    def decor(cl,q):
        K=KS[cl]; j=min(int(np.searchsorted(K,q)),len(K)-1); C,R,f=CM.posec(plano.CLIPES[cl],q)[:3]; C,R=T_(C),T_(R)
        if K[j]<=q or j==0: a,z,_=deplace(vue(cl,K[j]),C,R,f); return a,z[None,None]
        k0,k1=K[j-1],K[j]; u=(q-k0)/(k1-k0); u=u*u*(3-2*u); a0,z0,c0=deplace(vue(cl,k0),C,R,f); a1,z1,c1=deplace(vue(cl,k1),C,R,f); w0=(1-u)*c0+1e-4*(1-u); w1=u*c1+1e-4*u; p=w1/(w0+w1); return a0+(a1-a0)*p,torch.where(p>.5,z1,z0)[None,None]
    def decor_mvt(cl,q):
        """flou de mouvement seulement quand la camera bouge vite"""
        P=plano.CLIPES[cl]; g=lambda x:CM.posec(P,x)
        def saute(a,b): (Ca,Ra,fa,Fa),(Cb,Rb,fb,Fb)=g(a),g(b); X=Ca+Ra[:,2]*Fa; Y=Rb.T@(X-Cb); return math.hypot(*(Y[:2]/Y[2]))*fb>4
        d0=0. if saute(q-.004,q) else -.18; d1=0. if saute(q,q+.004) else .18      # debut ou fin de secousse : ne pas melanger les deux cotes du saut
        C0,R0,f0=g(q+d0)[:3]; C1,R1,f1,F1=g(q+d1); X=C1+R1[:,2]*F1; Y=R0.T@(X-C0); X2=C1+R1[:,2]*200; Y2=R0.T@(X2-C0); v=max(math.hypot(*(Y[:2]/Y[2]))*f0,math.hypot(*(Y2[:2]/Y2[2]))*f0); a,z=decor(cl,q)
        if v<4.5: return a,z
        n=min(9,3+int(v/6)); return sum(decor(cl,q+d0+(d1-d0)*(i+.5)/n)[0] for i in range(n))/n,z
    vig=(((vx/760)**2+(vy/1250)**2)-.35).clamp(0,1)[None,None]
    def avant(cl,q):
        P=plano.CLIPES[cl]; T=dict(plano.TONS,**P.get('tons',{})); a,z=decor_mvt(cl,q); a=textura(a,P.get('realce',1.)); ar=P.get('ar',T.get('ar'))
        if ar: m=((z-ar[1])/(ar[2]-ar[1])).clamp(0,1)**.8*ar[3]*(z<9000); a=a*(1-m)+T_(rgb(ar[0])).view(1,3,1,1)*m
        return florada(a.clamp(0,1),T.get('florada',.26))[0].permute(1,2,0).contiguous(),z[0,0]
    def apres(cl,q,A,zf,top):
        P=plano.CLIPES[cl]; T=dict(plano.TONS,**P.get('tons',{})); F=CM.posec(P,q)[3]; ab=P.get('ab',10.); ab=ab(q) if callable(ab) else ab; a=torch.from_numpy(A).to(g_).permute(2,0,1)[None]; z=torch.from_numpy(zf).to(g_)[None,None]; a=desfoca(a.clamp(0,1),z,F,ab*float(np.clip((6./F)**.7,.45,1.5)))
        if top is not None: t=torch.from_numpy(top).to(g_).permute(2,0,1)[None]; a=a*(1-t[:,3:])+t[:,:3]
        a=a*(1-T.get('vinheta',.20)*vig)*T_(T.get('ganho',(1,1,1))).view(1,3,1,1); return (a.clamp(0,1)[0].flip(0).permute(1,2,0)*255+.5).to(torch.uint8).cpu().numpy()
    J=[(cl,q) for cl in cls for q in qs(cl)]; J=[(cl,q) for cl,q in J if os.environ.get('REFAIRE')=='1' or not os.path.exists(f'{SAI}/{cl}/q{q:04d}.jpg')]; [os.makedirs(f'{SAI}/{cl}',exist_ok=True) for cl in cls]
    if not J: print('rien a faire'); return 0
    N=min(N,len(J)); t0=time.time(); nb=N+3; shm=[SM.SharedMemory(create=True,size=H_*W*9*4) for _ in range(nb)]; V=[_vues(s.name,H_,W) for s in shm]; ent,sor=Queue(),Queue(); pr=[Process(target=ouvrier,args=(ent,sor,[s.name for s in shm],H_,W,esc,H),daemon=True) for _ in range(N)]; [p.start() for p in pr]; libre=list(range(nb)); it=iter(J); fait=0; ER=[]; ecr=ThreadPoolExecutor(3); fu=[]; TG=[0.,0.,0.]; t1=None; vifs=N
    enr=lambda cl,q,a: cv2.imwrite(f'{SAI}/{cl}/q{q:04d}.jpg',a,[1,int(os.environ.get('QJPG','97'))]); suite=True
    while fait+len(ER)<len(J):
        while libre and suite:
            x=next(it,None)
            if x is None: suite=False; break
            i=libre.pop(); t=time.time(); a,z=avant(*x); V[i][1][:]=a.cpu().numpy(); V[i][2][:]=z.cpu().numpy(); ent.put((*x,i)); TG[0]+=time.time()-t
        t=time.time()
        while True:
            try: r=sor.get(timeout=5); break
            except Exception:
                if not any(p.is_alive() for p in pr): raise SystemExit('les dessinateurs se sont arretes')
        TG[1]+=time.time()-t
        if r[0]=='pret': t1=t1 or time.time(); continue
        t=time.time(); _,(cl,q),i,s=r
        if r[0]=='ok': fu.append(ecr.submit(enr,cl,q,apres(cl,q,V[i][1],V[i][3],V[i][4] if s else None))); fait+=1
        else: ER.append(f'{cl} {q}: {s}')
        libre.append(i); TG[2]+=time.time()-t
    [f.result() for f in fu]; [ent.put(None) for _ in pr]; [p.join(5) for p in pr]; V.clear(); [(s.close(),s.unlink()) for s in shm if not _ferme(s)]
    dt=time.time()-t0; print('%d images en %.1f s (%.3f s/image ; demarrage %.1f s) avant %.1f attente %.1f apres %.1f  memoire carte %.1f Go  %d erreurs'%(fait,dt,(time.time()-t1)/max(1,fait),t1-t0,*TG,(torch.cuda.max_memory_allocated()/2**30 if g_.type=='cuda' else 0),len(ER))); print('\n'.join(ER[:3])); return 1 if ER else 0
def _ferme(s):
    try: s.close(); s.unlink(); return True
    except BufferError: return True
if __name__=='__main__':
    import multiprocessing; multiprocessing.set_start_method('spawn',force=True)
    if sys.argv[1]=='cles':
        import plano,camera as CM; print(','.join(str(q) for c in (sys.argv[3].split('+') if len(sys.argv)>3 else plano.CLIPES) for q in cles(plano,CM,c)))
    else: sys.exit(rend())
