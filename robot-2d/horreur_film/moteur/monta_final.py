# monta.py HISTORIA PASTA_K SAIDA.mp4 [--esc 1] [--sem-som] [--crf 16] [--mapa: profundidade] [--limpo: sem legenda] : fusoes, legenda com rebote, grao fino, som
import argparse,os,sys,subprocess,math,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); p=argparse.ArgumentParser(); p.add_argument('hist'); p.add_argument('K'); p.add_argument('saida'); p.add_argument('--esc',type=float,default=1.); p.add_argument('--sem-som',action='store_true'); p.add_argument('--crf',type=int,default=16); p.add_argument('--mapa',action='store_true'); p.add_argument('--limpo',action='store_true'); p.add_argument('--grao',type=float,default=1.5); A=p.parse_args()
H=os.path.abspath(A.hist); sys.path[:0]=[D,H]; import legendas,plano
W_,H_=int(round(1080*A.esc)),int(round(1920*A.esc)); N=plano.NQ; LEG=[(int(a),int(b),t) for a,b,t in (l.rstrip('\n').split('\t') for l in open(H+'/som/legendas.tsv',encoding='utf-8') if l.strip())]; _L={}
def le(c,q): a=cv2.imread(f'{A.K}/{c}/{"d" if A.mapa else "q"}{q:04d}.jpg'); assert a is not None,(c,q); return (a if a.shape[1]==W_ else cv2.resize(a,(W_,H_))).astype(np.float32)
PAS=D+'/passa'; EM=getattr(plano,'EMENDAS',[])
def objeto(ob,dr,t):
    """quadro t (-8..8) do objeto que cruza a lente, ja desfocado: rgba premultiplicado"""
    a=cv2.imread(f'{PAS}/{ob}_{"h" if dr[0] else "v"}/p{t+8:02d}.webp',-1); assert a is not None,(ob,dr,t); a=a.astype(np.float32); a[...,:3]=236. if A.mapa else a[...,:3]; a[...,:3]*=a[...,3:]/255; r=5.5; n=13; y,x=np.mgrid[:n,:n]-n//2; k=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32); a=cv2.filter2D(a,-1,k/k.sum(),borderType=cv2.BORDER_REPLICATE)
    if dr[0]<0: a=a[:,::-1]
    if dr[1]<0: a=a[::-1]
    return cv2.resize(a,(W_,H_),interpolation=cv2.INTER_CUBIC).clip(0,255)
def passa(q,e):
    de,para,qe,dr,ob=e[:5]; t=q-qe; o=objeto(ob,dr,t); al=o[...,3]/255; u=(-118. if dr[0] else 208.)*t*(dr[0] or dr[1])*A.esc; eixo=1 if dr[0] else 0; n=al.shape[eixo]; c=n/2+u; M=al if eixo==1 else al.T; X=np.arange(n,dtype=np.float32); tem=M>.55; p0=np.where(tem.any(1),tem.argmax(1),c); p1=np.where(tem.any(1),n-1-tem[:,::-1].argmax(1),c); b=(p0+p1)/2; b=np.where(p0<=1,np.minimum(b,c),b); b=np.where(p1>=n-2,np.maximum(b,c),b); b=cv2.GaussianBlur(b.astype(np.float32).reshape(-1,1),(1,0) if False else (1,31),0).ravel()
    lado=(dr[0]>0) if eixo==1 else (dr[1]<0); m=(X[None]>b[:,None]) if lado else (X[None]<b[:,None]); m=m if eixo==1 else m.T; fa,fb=plano.CLIPES[de]['q'],plano.CLIPES[para]['q']
    if m.all(): f=le(para,q)
    elif not m.any(): f=le(de,q)
    else: f=np.where(m[...,None],le(para,min(max(q,fb[0]),fb[1])),le(de,min(max(q,fa[0]),fa[1])))
    return f*(1-al[...,None])+o[...,:3]
def portal(q,e):
    """a camera entra no quadro/janela/mapa: a cena seguinte ja vive la dentro"""
    import camera as CM
    de,para,qe,_,_,op=e; cant=np.array(op['P'],float); ini=op.get('ini',26); a=le(de,q); b=le(para,max(q,plano.CLIPES[para]['q'][0])); C,R,f,_=CM.posec(plano.CLIPES[de],q); c=(cant-C)@R; c[:,2]=np.maximum(c[:,2],.02); p=np.stack([f*c[:,0]/c[:,2]+540,f*c[:,1]/c[:,2]+960],1)*A.esc; t=np.clip((q-(qe-9))/9.,0,1); t=t*t*(3-2*t); tela=np.array([(0,0),(W_,0),(W_,H_),(0,H_)],float); u=op.get('rec',(0,0,1,1)); rec=np.array([(u[0]*W_,u[1]*H_),(u[2]*W_,u[1]*H_),(u[2]*W_,u[3]*H_),(u[0]*W_,u[3]*H_)],float); d=p*(1-t)+rec*t; po=p*(1-t)+(tela+np.sign(tela-[W_/2,H_/2])*W_*.6*t)*t if False else p*(1-t)+(np.array([W_/2,H_/2])+(tela-[W_/2,H_/2])*1.02)*t
    G=cv2.getPerspectiveTransform(np.float32(rec),np.float32(d)); esc_=max(np.linalg.norm(d[1]-d[0])/np.linalg.norm(rec[1]-rec[0]),.02); b2=cv2.GaussianBlur(b,(0,0),max(.01,.42/esc_)) if esc_<.8 else b; w=cv2.warpPerspective(b2,G,(W_,H_),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); m=np.zeros((H_,W_),np.float32); cv2.fillPoly(m,[np.round(np.clip(po,-20000,20000)*16).astype(np.int32)],1.,cv2.LINE_AA,4); m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]; return a*(1-m)+w*m
def quadro(q):
    a=None
    for e in EM:
        if e[4]=='portal' and e[2]-e[5].get('ini',26)<=q<e[2]: a=portal(q,e)
        elif e[4]!='portal' and abs(q-e[2])<=8: a=passa(q,e)
    if a is None:   # fora das emendas: o clipe que manda e o da ultima emenda vencida
        c=EM[0][0]
        for e in EM: c=e[1] if q>=e[2] else c
        a=le(c,q)
    if A.mapa: return np.clip(a+.5,0,255).astype(np.uint8).tobytes()
    g=np.random.default_rng(q); a+=(cv2.resize(g.normal(0,1,(H_//2+1,W_//2+1)).astype(np.float32),(W_,H_))*.7+g.normal(0,1,(H_,W_)).astype(np.float32)*.5)[...,None]*A.grao
    x=None if A.limpo else next((x for x in LEG if x[0]<=q<x[1]),None)
    if x:
        t=q-x[0]; k=round((1-.16*math.exp(-t*.55)*math.cos(t*1.05)),3) if t<9 else 1.; ch=(x[2],k)
        if ch not in _L: _L[ch]=legendas.desenha(x[2],A.esc*k)
        X,Y,rgb,al=_L[ch]; X=int(round(540*A.esc-al.shape[1]/2)); Y=int(round(1376*A.esc-88*A.esc*k+(1-k)*-20*A.esc)); h,w=al.shape[:2]; r=a[Y:Y+h,max(X,0):X+w]; z=max(-X,0); al=al[:,z:z+r.shape[1]]; r[:]=r*(1-al)+rgb[:,z:z+r.shape[1],::-1]*255*al
    return np.clip(a+.5,0,255).astype(np.uint8).tobytes()
if __name__=='__main__':
    som=[] if A.sem_som else ['-i',H+'/som/mix.wav']; c=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W_}x{H_}','-r','30','-i','-']+som+['-c:v','libx264','-preset','medium','-crf',str(A.crf),'-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart']+(['-c:a','aac','-b:a','256k','-shortest'] if som else [])+[A.saida]; f=subprocess.Popen(c,stdin=subprocess.PIPE)
    with ProcessPoolExecutor(6) as ex:
        for b in ex.map(quadro,range(N),chunksize=6): f.stdin.write(b)
    f.stdin.close(); sys.exit(f.wait())
