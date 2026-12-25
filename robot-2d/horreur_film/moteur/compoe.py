# compoe.py HISTORIA CLIPES|todos QUADROS|tudo ESC PLACAS SAIDA [N] : placa 3D + textura + ar + personagens + efeitos
import sys,os,json,time,math,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__)); H=os.path.abspath(sys.argv[1]); sys.path[:0]=[D,H]
from fx import *; import camera as CM, ator, plano, cena2d, lente
if os.environ.get('LENT')!='1': import rapide; rapide.active(); cv2.setNumThreads(1)   # calcul rapide (ancien calcul : LENT=1)
def textura(a,esc,f=1.):
    y=a@np.array([.3,.59,.11],np.float32); d=.42*(y-cv2.GaussianBlur(y,(0,0),2.2*esc+.3))+.20*(y-cv2.GaussianBlur(y,(0,0),16*esc)); ce=np.clip((a[...,2]-a[...,0]+.02)*5,0,1)*np.clip((y-.35)*4,0,1); return np.clip(a+f*np.tanh(d*4)[...,None]/4*(1-.85*cv2.GaussianBlur(ce,(0,0),6*esc+.3))[...,None],0,1)
def foco(a,z,F,e):
    """desfoque de lente: F=(distancia em foco, forca px, frente?)"""
    d=np.clip(np.abs(1/np.maximum(z,.05)-1/F[0])*F[0]-.12,0,1.); m=np.clip(d*1.5,0,1)
    if F[1]*e<.6: return a
    b1=cv2.GaussianBlur(a,(0,0),F[1]*e*.5); b2=cv2.GaussianBlur(a,(0,0),F[1]*e); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),F[1]*e*.4)[...,None]; return a*(1-np.clip(m*2,0,1))+(b1*(1-np.clip(m*2-1,0,1))+b2*np.clip(m*2-1,0,1))*np.clip(m*2,0,1)
MAPA=[None]
def quadro(cl,q,pasta,esc,cru=False):
    P=plano.CLIPES[cl]; W,H_=int(round(1080*esc)),int(round(1920*esc)); a=cv2.imread(f'{pasta}/{cl}/q{q:04d}.png'); assert a is not None,f'FALTA PLACA {cl} q{q}'; a=a[:,:,::-1].astype(np.float32)/255; a=a if a.shape[1]==W else cv2.resize(a,(W,H_),interpolation=cv2.INTER_AREA if a.shape[1]>W else cv2.INTER_CUBIC); z=cv2.imread(f'{pasta}/{cl}/z{q:04d}.png',-1)
    assert z is not None or not P.get('prof',True),f'FALTA DISTANCIA {cl} q{q}'
    if z is not None: z=z if z.ndim==2 else z[...,0]; z=.05*2**(cv2.resize(z.astype(np.float32)/65535,(W,H_),interpolation=cv2.INTER_LINEAR)*18)
    ca={}; cam=lambda x:(ca.setdefault(x,CM.posec(P,x)[:3]) if x not in ca else ca[x]); ator.CTX.clear(); T=dict(plano.TONS,**P.get('tons',{})); ator.CTX.update(cam=cam,z=z,sol=P.get('sol',plano.SOL),tons=T,boca=plano.BOCA,q=q); C,R,f=cam(q); s=-np.array(ator.CTX['sol'],float); l2=(float(s@R[:,0]),float(s@R[:,1])); ator.CTX['luz2d']=l2 if math.hypot(*l2)>.25 else (-.5,-.8)
    if cru: return np.clip(a,0,1)
    a=textura(a,esc,P.get('realce',1.)); ar=P.get('ar',T.get('ar'))
    if ar and z is not None: m=np.clip((z-ar[1])/(ar[2]-ar[1]),0,1)**.8*ar[3]*(z<9000); a=a*(1-m[...,None])+rgb(ar[0])*m[...,None]
    Q=Quadro(np.ascontiguousarray(np.clip(a,0,1).astype(np.float32)),esc); Q.a=florada(Q.a,esc,.82,T.get('florada',.26)); Q.z=z; Q.top=np.zeros((*Q.a.shape[:2],4),np.float32); Q.zf=z.copy() if z is not None else None; getattr(cena2d,cl)(Q,q)
    if z is not None:   # lente: foco no alvo da camera, abertura por clipe
        F=CM.posec(P,q)[3]; ab=P.get('ab',10.); ab=ab(q) if callable(ab) else ab; Q.a=lente.desfoca(np.clip(Q.a,0,1),Q.zf,F,ab*float(np.clip((6./F)**.7,.45,1.5)),esc); MAPA[0]=lente.mapa(Q.zf)
    Q.a=Q.a*(1-Q.top[...,3:])+Q.top[...,:3]
    X,Y=Q.grade(); v=1-T.get('vinheta',.20)*np.clip((((X-540)/760)**2+((Y-960)/1250)**2)-.35,0,1); a=Q.a*v[...,None]; g=T.get('ganho',(1,1,1)); return np.clip(a*np.array(g,np.float32),0,1)
def _um(t):
    cl,q,pasta,esc,sai=t
    try: a=quadro(cl,q,pasta,esc); os.makedirs(f'{sai}/{cl}',exist_ok=True); cv2.imwrite(f'{sai}/{cl}/q{q:04d}.jpg',(a[:,:,::-1]*255+.5).astype(np.uint8),[1,97]); MAPA[0] is not None and cv2.imwrite(f'{sai}/{cl}/d{q:04d}.jpg',(cv2.resize(MAPA[0],(540,960),interpolation=cv2.INTER_AREA)*255).astype(np.uint8),[1,92]); return None
    except Exception:
        import traceback; return f'{cl} {q}: '+traceback.format_exc()[-900:]
def qs(s,cl):
    a,b=plano.CLIPES[cl]['q']
    if s=='tudo': return list(range(a,b+1))
    r=[]
    for p in s.split(','):
        if '-' in p: x,y=p.split('-'); y,*st=y.split(':'); r+=list(range(int(x),int(y)+1,int(st[0]) if st else 1))
        else: r.append(int(p))
    return [q for q in r if a<=q<=b]
if __name__=='__main__':
    from multiprocessing import Pool
    cls=list(plano.CLIPES) if sys.argv[2]=='todos' else sys.argv[2].split('+'); esc=float(sys.argv[4]); T=[(c,q,sys.argv[5],esc,sys.argv[6]) for c in cls for q in qs(sys.argv[3],c)]; t0=time.time()
    with Pool(int(sys.argv[7]) if len(sys.argv)>7 else 10) as p: R=[r for r in p.imap_unordered(_um,T,chunksize=3) if r]
    print(len(T),'quadros em %.1fs'%(time.time()-t0),len(R),'erros'); print('\n'.join(R[:3])); sys.exit(1 if R else 0)
