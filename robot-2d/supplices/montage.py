# montage.py <episode> <travail> : cri, coups, bruitages, musique, voix, sous-titres -> short.mp4, controle.jpg, controle.json
import sys, json, os, subprocess, glob, re
ICI = os.path.dirname(os.path.abspath(__file__)); EP, W = sys.argv[1], os.path.abspath(sys.argv[2]).replace(os.sep, '/') + '/'; MO = os.path.join(os.path.dirname(ICI), 'horreur_film', 'moteur'); os.environ.update(EP=W, COMMUN=ICI + '/commun'); sys.path[:0] = [f'{ICI}/episodes/{EP}', MO + '/som', MO]; sys.argv = ['x']
from sons import *
import soundfile as sf, scipy.signal as ss, skia
from concurrent.futures import ThreadPoolExecutor
import plano; from plano import DEB, FINP, NQ, mots; d_ = lambda n: DEB[n] / 24; f_ = lambda n: FINP[n] / 24; N = int(NQ / 24 * SR); VS = W + 'sons_prives/'
sys.path.append(ICI); import coffre; coffre.ouvrir(ICI + '/sons/coffre.bin', VS)
Y=np.zeros((N+SR*8,2))
def X(x,t,g):
    x=np.asarray(x,float); x=x if x.ndim==2 else np.stack([x,x],1); i=max(0,int(t*SR)); x=x[:len(Y)-i]; Y[i:i+len(x)]+=x*10**(g/20)
def lit(p): a,sr=sf.read(p,dtype='float64'); a=a if a.ndim==2 else np.stack([a,a],1); return a if sr==SR else ss.resample_poly(a,SR,sr,axis=0)
def grogne(d,f,s): t=np.arange(int(d*SR))/SR; w=ss.sawtooth(2*np.pi*(f*t+2.2*np.sin(2*np.pi*7*t)))*(.55+.45*np.sign(np.sin(2*np.pi*27*t))); w=w+.5*pf(branco(len(t)/SR,s),200,1800)[:len(t)]; return norm(pf(w,120,1500))*np.clip(t/.03,0,1)*np.clip((d-t)/.08,0,1)
def feule(d,s): x=norm(pf(branco(d,s),2500,9000)); t=np.arange(len(x))/SR; return x*np.clip(t/.05,0,1)*np.clip((d-t)/.18,0,1)
for i,h in enumerate((5,18,31)): q=h/24; X(baque(.35,70,h),q-.01,-3); X(madeira(230,.3,h),q-.01,-6); X(feule(.35,h) if i==1 else grogne(.40,82,h),q-.12,-9)
exec(compile(open(f'{ICI}/episodes/{EP}/bruitages.py', encoding='utf-8').read(), 'bruitages.py', 'exec'))
F=Y[:N]; v,sr=sf.read(W+'voz.wav'); assert sr==SR; v=np.pad(v,(0,max(0,N-len(v))))[:N]; h=int(.12*SR); e=np.convolve(np.clip(np.sqrt(np.convolve(v**2,np.ones(882)/882,'same'))/.05,0,1),np.ones(h)/h,'same'); rms=lambda x:np.sqrt((x**2).mean()); vv=rms(v[np.abs(v)>.02]); tt=np.arange(N)/SR
M_=lit(VS+'musique.ogg'); assert len(M_)>=N; M_=M_[:N]; M_=M_/rms(M_)*vv/1.4*(np.where(tt<1.75,1.15,1-.3*e)*np.clip((N/SR-tt)/.25,0,1))[:,None]
c=lit(VS+'cri.wav'); CR=np.zeros((N,2)); m=min(len(c),N); CR[:m]=c[:m]/np.abs(c).max()*.75
sf.write(W+'brut.wav',(F*(1-.5*e)[:,None]+M_+CR+v[:,None])*.42,SR,subtype='FLOAT')
os.makedirs(W+'fini',exist_ok=True); import fontes; from bonecos import F as FF,S as SS
TX=[(t,x) for t,x in json.load(open(W+'textes.json',encoding='utf-8')) if t<NQ/24-.05]; IM={int(os.path.basename(p)[1:5]):p for p in glob.glob(W+'images/*/q*.jpg')}; print(len(IM),'images'); assert len(IM)==NQ
def um(q):
    im=skia.Image.open(IM[q]); s=skia.Surface(1080,1920); c=s.getCanvas(); c.drawImage(im,0,0); t=q/24; i=max(j for j,(a,_) in enumerate(TX) if a<=t+.001); a,x=TX[i]; k=min(1,.72+.28*min(1,(t-a)*24/3)) if q else 1; tit=i==0; ft=skia.Font(fontes.skia_letreiro(),150 if tit else 88); P=[(p.replace('*',''),p.startswith('*')) for p in re.split(r'(\*[^*]+\*)',x) if p]; P=[(p.upper(),b) for p,b in P] if tit else P; LG=[ft.measureText(p) for p,_ in P]; L=sum(LG); k*=min(1,960/L); c.translate(540,330 if tit else getattr(plano,'Y_TEXTE',lambda q:1430)(q)); c.scale(k,k)
    for passe in (0,1):
        u=-L/2
        for (p,b),w in zip(P,LG): bl=skia.TextBlob.MakeFromString(p,ft); c.drawTextBlob(bl,u,30,SS(26,'#0C0610') if passe==0 else FF('#FFD23E' if b else '#FFFFFF')); u+=w
    s.makeImageSnapshot().save(W+'fini/%04d.jpg'%q,skia.kJPEG,96)
with ThreadPoolExecutor(6) as p: list(p.map(um,range(NQ)))
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-i',W+'fini/%04d.jpg','-i',W+'brut.wav','-af','loudnorm=I=-14:TP=-1.5,aresample=48000','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',W+'short.mp4'],check=True)
subprocess.run(['ffmpeg','-y','-v','error','-i',W+'short.mp4','-vf','select=not(mod(n\\,24)),scale=180:-1,tile=11x6','-frames:v','1','-update','1',W+'controle.jpg'],check=True)

import cv2
R = subprocess.run(['ffmpeg', '-hide_banner', '-i', W + 'short.mp4', '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr; lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', R)[-1]); noires = [q for q in IM if q % 6 == 0 and cv2.imread(IM[q], 0).mean() < 4]
json.dump(dict(episode=EP, images=len(IM), attendues=NQ, duree=round(NQ / 24, 2), lufs=lufs, images_noires=noires, voix_faibles={k: v for k, v in json.load(open(W + 'scores.json')).items() if v < .85}), open(W + 'controle.json', 'w'), indent=1); print(open(W + 'controle.json').read())
