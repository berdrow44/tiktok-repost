"""Fabrique toutes les voix : 3 prises par phrase (Fish Audio), la mieux comprise est gardée, blancs coupés. NE PAS MODIFIER."""
import os,sys,json,re,time,subprocess,urllib.request,difflib,unicodedata
from concurrent.futures import ThreadPoolExecutor
import numpy as np;from scipy.io import wavfile;from scipy.signal import resample_poly
RAC=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));NOM=os.environ['EPISODE'];W_=os.environ['TRAVAIL'];DV=f'{RAC}/episodes/{NOM}/voix';PV=W_+'/prises';os.makedirs(DV,exist_ok=True);os.makedirs(PV,exist_ok=True)
mots=json.load(open(DV+'/mots.json',encoding='utf-8')) if os.path.exists(DV+'/mots.json') else {};TX=mots.get('_textes',{})
E=json.load(open(f'{RAC}/episodes/{NOM}.json',encoding='utf-8'));cle=os.environ['FISH_API_KEY']
VOIX=dict(conteur='77d793491fe74652927f5e278cb1decd',alerte='77d793491fe74652927f5e278cb1decd',temoin='57687241858c4281951aefdc1e0f3645',creature='57687241858c4281951aefdc1e0f3645');DEF=dict(conteur='[enthousiaste] ',alerte='[whispering] ',temoin='[inquiet] ',creature='[calme, voix basse] ')
src=open(os.path.dirname(os.path.abspath(__file__))+'/ep.py',encoding='utf-8').read();G=dict(os=os,json=json,re=re,E=E,unicodedata=unicodedata)
for f in('nu=','def norme','def lignes'):exec(re.search(r'^'+re.escape(f)+r'.*?(?=^\S)',src,re.S|re.M).group(0),G)
LI=G['lignes']();nu,norme=G['nu'],G['norme'];net=lambda s:[norme(x) for x in re.split(r"[\s'’-]+",nu(s)) if norme(x)]
def prise(a):
    n,q,x,k=a;p=f'{PV}/{n}_{k}';x=x if x.strip().startswith('[') else DEF[q]+x
    b=json.dumps({"text":x,"reference_id":VOIX[q],"format":"mp3","mp3_bitrate":192,"latency":"normal","temperature":.7 if q in("conteur","alerte") else .8,"top_p":.7 if q in("conteur","alerte") else .8,"prosody":{"speed":1.0}}).encode()
    for e in range(6):
        try:u=urllib.request.urlopen(urllib.request.Request('https://api.fish.audio/v1/tts',data=b,headers={'Authorization':'Bearer '+cle,'Content-Type':'application/json','model':'s2.1-pro-free'}),timeout=60).read();break
        except Exception as ex:print(n,k,getattr(ex,'code',type(ex).__name__),flush=True);time.sleep(3+4*e)
    else:return
    open(p+'.mp3','wb').write(u);S='silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse';subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',p+'.mp3','-af',S,'-ar','44100','-ac','1',p+'.wav'],check=True,timeout=40);return n,p+'.wav'
def serre(p,o):
    """coupe les creux de voix ; 0,10 s gardé avant chaque mot"""
    r,x=wavfile.read(p);x=x.astype(float);h=int(.01*r);n=len(x)//h;e=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1));e=np.convolve(e,np.ones(5)/5,'same');s=e>np.percentile(e,90)*.13;I=np.where(s)[0];seg=[];a=b=I[0]
    for i in I[1:]:
        if i-b>12:seg.append((a,b));a=i
        b=i
    seg.append((a,b));y=None;f=int(.02*r)
    for a,b in seg:
        z=x[max(0,a*h-int(.10*r)):min(len(x),(b+1)*h+int(.045*r))].copy();z[:f]*=np.linspace(0,1,f);z[-f:]*=np.linspace(1,0,f);y=z if y is None else np.concatenate([y[:-f],y[-f:]+z[:f],z[f:]])
    wavfile.write(o,r,y.astype(np.int16))
VD=RAC+'/bibliotheque/voix_debut/h';q=json.load(open(VD+'.json',encoding='utf-8')) if os.path.exists(VD+'.json') else {}
if q.get('texte')==LI['h'][1] and TX.get('h')!=LI['h'][1]:import shutil;shutil.copy(VD+'.wav',DV+'/h.wav');mots['h']=q['mots'];TX['h']=q['texte']      # le début signature garde la voix validée
t0=time.time();PR={};LT=LI;LI={n:x for n,x in LT.items() if TX.get(n)!=x[1] or not os.path.exists(f'{DV}/{n}.wav')};print('phrases à dire :',list(LI))
if not LI:sys.exit()
with ThreadPoolExecutor(5) as ex:
    for z in ex.map(prise,[(n,q,x,k) for n,(q,x) in LI.items() for k in 'abc']):
        if z:PR.setdefault(z[0],[]).append(z[1])
assert set(PR)==set(LI),f'voix manquantes : {set(LI)-set(PR)}';print('voix',round(time.time()-t0),'s',flush=True)
from faster_whisper import WhisperModel
M=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=int(os.environ.get('OUVRIERS','4')))
def ecoute(p):
    r,x=wavfile.read(p);x=resample_poly(x/32768,160,441);x=x/abs(x).max()*.8;s,_=M.transcribe(np.concatenate([np.zeros(6400),x,np.zeros(6400)]).astype(np.float32),language='fr',beam_size=1,word_timestamps=True,condition_on_previous_text=False);return [(q.word.strip(),round(max(0,q.start-.4),2)) for g in s for q in g.words]
RV=[x for x in mots.get('_revoir',[]) if x.split(' : ')[0] in LT and x.split(' : ')[0] not in LI]
for n,(q,x) in LI.items():
    best=None
    for p in PR[n]:
        o=p[:-4]+'_s.wav';serre(p,o);w=ecoute(o);s=difflib.SequenceMatcher(None,''.join(net(x)),''.join(net(' '.join(a for a,_ in w)))).ratio()
        if best is None or s>best[0]+.005:best=(s,o,w)
        if s>.985:break
    os.replace(best[1],f'{DV}/{n}.wav');mots[n]=best[2]
    if best[0]<.90:RV.append(f"{n} : écrit « {nu(x)} », entendu « {' '.join(a for a,_ in best[2])} »")
mots={n:mots[n] for n in LT};mots['_revoir']=RV;mots['_textes']={n:x[1] for n,x in LT.items()};json.dump(mots,open(DV+'/mots.json','w',encoding='utf-8'),ensure_ascii=False);
for x in RV:print('A REVOIR (mal compris)',x)
print('total',round(time.time()-t0),'s')
