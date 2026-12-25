# voz.py HISTORIA GRAVACAO : trata a voz, acha o segundo de cada palavra e escreve legenda e movimento da boca
# Precisa do roteiro.tsv (uma frase por linha; a ultima ou a terceira coluna e o texto da legenda) e do faster-whisper (ou mlx_whisper no Mac)
import sys,os,json,subprocess,tempfile,numpy as np,soundfile as sf
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D]; from sint import *; import trata as TR, legendas as LG
H,G=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]); T=H+'/som'; os.makedirs(T,exist_ok=True)
L=[c[2] if len(c)>2 else c[-1] for c in (l.rstrip('\n').split('\t') for l in open(H+'/roteiro.tsv',encoding='utf-8') if l.strip())]
w=os.path.join(tempfile.mkdtemp(),'v.wav'); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',G,'-ar',str(SR),'-ac','1',w],check=True); x,_=sf.read(w)
def som16(f): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-f','f32le','-ar','16000','-ac','1','-'],check=True,capture_output=True).stdout,np.float32)
def ouve(f):
    try:
        from faster_whisper import WhisperModel
        s,_=WhisperModel(os.environ.get('WHISPER','small'),compute_type='int8').transcribe(som16(f),language=os.environ.get('VOICE_LANG','en'),word_timestamps=True,initial_prompt=' '.join(L)[:600]); return [[a.start,a.end,a.word.strip()] for z in s for a in (z.words or [])]
    except ImportError: pass
    d=os.path.dirname(f); subprocess.run(['mlx_whisper',f,'--model','mlx-community/whisper-large-v3-turbo','--language','pt','--word-timestamps','True','--output-format','json','--output-dir',d,'--output-name','o','--verbose','False'],check=True,capture_output=True)
    return [[a['start'],a['end'],a['word'].strip()] for z in json.load(open(d+'/o.json'))['segments'] for a in z['words']]
try: W=ouve(w)
except FileNotFoundError: sys.exit('The speech model is not available. It downloads once from Hugging Face, so check the internet connection, or run: short.py setup --install')
dur=len(x)/SR; P=LG.alinha(' '.join(L),W,0.,dur+.1); i=0; J=[]; PAL=[]; B=[]
for l in L:
    k=len(l.split()); p=P[i:i+k]; i+=k; f=P[i][1] if i<len(P) else dur; u=[b for a,b,_ in W if p[-1][1]-.05<=a<f]; J.append([round(p[0][1],3),round(min(max(u) if u else f,f),3),'n',l]); PAL.append(p); B+=LG.blocos(p)
NQ=int(round((dur+.8)*30)); q=[max(0,int(round(b[0]*30))-1) for b in B]; q[0]=0; R=[]
for k in range(len(B)):
    j=[q[k],q[k+1] if k+1<len(B) else NQ,B[k][1]]
    if R and j[1]-j[0]<5 and len(R[-1][2]+j[2])<=15 and R[-1][2][-1] not in '.,!?;:': R[-1][1]=j[1]; R[-1][2]+=' '+j[2]
    else: R.append(j)
open(T+'/legendas.tsv','w',encoding='utf-8').write('\n'.join(f'{a}\t{b}\t{t}' for a,b,t in R)+'\n')
v=TR.nivela(pa(x,78,3)); v=TR.essa(v,lim=-31); v=TR.comp(v,-25,2.6); v=np.tanh(v*1.4)/1.4; sf.write(T+'/voz.wav',(v/np.abs(v).max()*.9).astype(np.float32),SR,subtype='FLOAT')
e=np.sqrt(np.convolve(v**2,np.ones(1600)/1600,'same'))[::1600]; e=np.r_[e,np.zeros(max(0,NQ-len(e)))]; ref=np.quantile(e[e>.01],.9) if (e>.01).any() else 1.
json.dump(dict(falas=J,palavras=PAL,boca=[round(float(min(1,z/ref)),3) for z in e[:NQ]]),open(T+'/tempo.json','w',encoding='utf-8'),ensure_ascii=False)
print('duracao %.1f s -> no plano.py use NQ=%d'%(dur,NQ)); [print('  q%d-%d'%(a*30,b*30),t) for a,b,_,t in J]; print('  '+' '.join(f'{a}@{int(b*30)}' for p in PAL for a,b in p))
