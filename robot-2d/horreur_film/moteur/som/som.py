# som.py HIST : trilha + efeitos + voz -> HIST/som/mix.wav   (a cena de cada historia mora em HIST/som/cena.py)
import sys,os,json; D_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D_,os.path.dirname(D_)]
from sons import *
import soundfile as sf, importlib.util
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d
import re
def _dur(H):
    m=re.search(r'\bNQ\s*=\s*(\d+)',open(H+'/plano.py',encoding='utf-8').read()); return int(m[1])/30 if m else 40.
DUR=_dur(os.path.abspath(sys.argv[1])) if len(sys.argv)>1 else 40.
class Efeitos:
    def __init__(e): e.P=Pista(DUR); e.A=Pista(DUR)
    def __call__(e,x,q,g=0.,pan=0.,rev=-16.,larg=0.): e.P.poe(x,s(q),g,pan,rev,larg)
    def amb(e,x,q0,q1,g,fa=.3):
        x=x[:n(s(q1-q0))]; t=np.arange(len(x))/SR; d=len(x)/SR; v=np.clip(t/fa,0,1)*np.clip((d-t)/fa,0,1); e.A.poe((x.T*v).T if x.ndim==2 else x*v,s(q0),g,0,-30,0 if x.ndim==2 else 9)
    def camera(e,V,g=-9):
        V=np.convolve(np.pad(V,2,mode='edge'),[.1,.2,.4,.2,.1],'valid'); K=np.clip((V-14)/90,0,1)**1.05; tt=np.arange(len(K))/FPS; c=molda(DUR,lambda t,f: np.interp(t,tt,K)*banda(t,f,260*(2100/260)**np.interp(t,tt,np.sqrt(K)),.80),3); c=c/(np.abs(c).max()+1e-9); e.P.poe(np.stack([c,np.roll(c,n(.011))],1),0,g,0,-20)
class Musica:
    """grade: B quadros por batida, comecando no quadro q0"""
    def __init__(m,B,q0=0): m.B=B; m.q0=q0; m.G=np.random.default_rng(12); m.P={k:Pista(DUR) for k in ('cordas','dedo','sopro','baixo','perc','cel')}; m.mudo=[]
    def b(m,q): return (q-m.q0)/m.B                       # quadro -> batida
    def bi(m,q,k=1): return round((q-m.q0)/m.B/k)*k        # batida inteira mais perto
    def toca(m,p,f,b,nt=None,d=None,v=1.,g=0.,pan=0.,rev=-14.,hum=1.,**k):
        t0=(m.q0+b*m.B)/FPS+hum*m.G.normal(0,.0035)
        if t0>=DUR-.02: return
        a=() if nt is None else (mid(nt),); x=f(*a,**({'d':round(d*m.B/FPS,3)} if d else {}),**k); m.P[p].poe(x,max(t0,0),g+20*np.log10(max(v,.01))+hum*m.G.normal(0,.6),pan,rev)
    def mel(m,p,f,b0,L,oit=0,fd=.95,g=0.,sw=0.,**k):
        """'E5:1 -:.5 G5:.5' ; ! no fim = mais forte ; sw=balanco da colcheia"""
        b=b0
        for x in L.split():
            nt,d=x.split(':'); f_=1.18 if d.endswith('!') else .92; d=float(d.rstrip('!')); bb=b+(sw if abs((b*2)%2-1)<.01 else 0)
            if nt!='-':
                for h in nt.split('+'): m.toca(p,f,bb,mid(h)+12*oit,max(d*fd,.14),f_,g=g,**k)
            b+=d
        return b
    def ac(m,p,f,b,ch,d,v=1.,g=0.,arp=0.,pan=0.,**k):
        L=ch.split() if isinstance(ch,str) else ch
        for i,x in enumerate(L): m.toca(p,f,b+i*arp,x,d,v,g=g,pan=pan+(i-len(L)/2)*.14,**k)
    def prato(m,q,d,pico,g): m.P['perc'].poe(prato(d,pico,int(q)),s(q),g,0,-14)
    def rufo(m,q0,q1,g=-16,f=caixa_,pas=2.,cresce=True):
        q=q0; i=0
        while q<q1: m.P['perc'].poe(f(sem=i%5) if f is caixa_ else f(),s(q),g+(10*((q-q0)/(q1-q0))-8 if cresce else 0),.12,-18); q+=pas; i+=1
def segue(x,at,so):
    k=SR//1000; m=np.sqrt(np.convolve(x**2,np.ones(k*8)/(k*8),'same')[::k]+1e-12); e=np.zeros_like(m); v=0.; a,b=np.exp(-1/at),np.exp(-1/so)
    for i,u in enumerate(m): c=a if u>v else b; v=c*v+(1-c)*u; e[i]=v
    return np.interp(np.arange(len(x)),np.arange(len(m))*k,e)
def limita(x,teto=db(-1.6)):
    u=np.abs(np.stack([resample_poly(x[:,k],4,1) for k in (0,1)],1)).max(1); p=u[:len(x)*4].reshape(-1,4).max(1); g=np.minimum(1,teto/np.maximum(p,1e-9)); L=n(.004); g=minimum_filter1d(g,2*L+1); a=np.exp(-1/(SR*.060)); k=1.; B=16; gb=g[:len(g)//B*B].reshape(-1,B).min(1); rb=np.empty_like(gb); aB=a**B
    for i,z in enumerate(gb): k=min(z,1-(1-k)*aB) if z>=k else z; rb[i]=k
    r=np.interp(np.arange(len(g)),np.arange(len(rb))*B+B/2,rb); r=np.minimum(suave(r,L*2),1); return x*r[:,None]
def main(H):
    sp=importlib.util.spec_from_file_location('cena_som',H+'/som/cena.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
    tem=os.path.exists(H+'/som/voz.wav'); v,sr=sf.read(H+'/som/voz.wav') if tem else (np.zeros(n(DUR)),SR); v=v if v.ndim==2 else np.stack([v,v],1)
    if not tem: print('sem som/voz.wav: sai so musica e efeitos. Grave a sua e rode: historia.py voz')
    if sr!=SR: v=np.stack([resample_poly(v[:,k],SR,sr) for k in (0,1)],1)
    N=n(DUR); V=np.zeros((N,2)); V[:min(N,len(v))]=v[:N]; X=Efeitos(); C.efeitos(X); X.camera(np.array(json.load(open(H+'/som/velocidade.json')) if os.path.exists(H+'/som/velocidade.json') else [0.]*int(DUR*30)),getattr(C,'CAM',-9)); M_=C.musica(Musica)
    IR=sala(1.6,.40,5); IRc=sala(2.6,.72,9,corte=4200,pre=.022); M=sum(p.sai(IRc if k in ('cordas','sopro','cel') else IR) for k,p in M_.P.items()); t=np.arange(N)/SR
    for a,b in M_.mudo: M=M*(1-np.clip((t-s(a))/.05,0,1)*np.clip((s(b)-t)/.02,0,1))[:,None]
    E=X.P.sai(IR); A=X.A.sai(IR); V=V*db(-16.0-lufs(V)) if tem else V; M=M*db(-22.5-lufs(M)); E=E*db(-20.5-lufs(E)); A=A*db(getattr(C,'AMB',1.5))
    fala=np.clip((20*np.log10(segue(V.mean(1),12,170)+1e-9)+38)/14,0,1); med=np.stack([pf(M[:,k],1200,4600) for k in (0,1)],1); M=(M-med*(.45*fala)[:,None])*db(-5.5*fala)[:,None]; E=E*db(-3.0*fala)[:,None]
    for q,p,d in getattr(C,'PANCADAS',()): M*=(1-(1-db(-p))*np.where(t<s(q)-.01,0,np.exp(-np.maximum(t-s(q),0)/d)))[:,None]
    F=M+E+A; Y=V+F; Y=np.stack([pa(Y[:,k],34,3) for k in (0,1)],1); J=json.load(open(H+'/som/tempo.json'))['falas'] if tem else []; f=pf(F.mean(1),250,5500); vv=pf(V.mean(1),250,5500); print(H.split('/')[-1],'| voz acima do fundo por frase (dB):',' '.join('%.0f'%(10*np.log10((vv[n(a):n(b)]**2).mean()/(f[n(a):n(b)]**2).mean())) for a,b,*_ in J))
    # frase que ficou com menos de 8 dB de folga: abaixa so o fundo, so nela
    G=np.zeros(N)
    for a,b,*_ in J:
        k=10*np.log10((vv[n(a):n(b)]**2).mean()/(f[n(a):n(b)]**2).mean()); G=np.minimum(G,-min(max(8.5-k,0),5.5)*np.clip((t-a+.12)/.12,0,1)*np.clip((b+.2-t)/.2,0,1))
    F=F*db(G)[:,None]; f=pf(F.mean(1),250,5500); Y=V+F; Y=np.stack([pa(Y[:,k],34,3) for k in (0,1)],1); print('   depois do ajuste:',' '.join('%.0f'%(10*np.log10((vv[n(a):n(b)]**2).mean()/(f[n(a):n(b)]**2).mean())) for a,b,*_ in J))
    e=20*np.log10(np.sqrt((segue(Y[:,0],8,110)**2+segue(Y[:,1],8,110)**2)/2)+1e-9); Y=Y*db(-np.clip(e+17,0,None)*.28)[:,None]
    for _ in range(4): Y=limita(Y*db(-14.0-lufs(Y)))
    Y*=(np.clip(t/.004,0,1)*np.clip((t[-1]-t)/.12,0,1))[:,None]; pr=max(np.abs(resample_poly(Y[:,k],4,1)).max() for k in (0,1)); sf.write(H+'/som/mix.wav',Y,SR,subtype='PCM_24'); print('   mix %.2f LUFS | pico real %.2f dB | %.3f s | musica nas pausas %.0f dB'%(lufs(Y),20*np.log10(pr),len(Y)/SR,20*np.log10(np.sqrt((M[fala<.05]**2).mean())+1e-9)))
if __name__=='__main__': main(os.path.abspath(sys.argv[1]))
