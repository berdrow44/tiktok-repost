"""film.py lot <i> <n> : calcule un paquet d'images ; film.py apercu : la planche ; film.py montage : bugs, son, vidéo finale et contrôle. NE PAS MODIFIER."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import time,subprocess,json,re
from outils import *
import ep as Z;from ep import T,TK,A0,G2,CF,NB,FIN,F,fin,W_,CUT,NOM
I=W_+'/img';os.makedirs(I,exist_ok=True);ib=int(np.ceil(T['bug']*30));ig=int(np.ceil(T['gesicht']*30));g2,tk,NF=F(G2),F(TK),F(FIN)
TOUT=[*range(CF),*range(F(A0),ib),*range(ig,g2),*range(tk,NF)]
def une(i):
    p=f'{I}/{i:05d}.jpg'
    if not os.path.exists(p):import scenes;cv2.imwrite(p,scenes.une(i)[...,::-1],[1,96])
    return i
V=lambda i:cv2.imread(f'{I}/{i:05d}.jpg')[...,::-1];gr=lambda x:cv2.resize(x,(1080,1920),interpolation=cv2.INTER_NEAREST);K=lambda x:cv2.resize(x,(1080,1920),interpolation=cv2.INTER_LINEAR)
def rond(x,k,ass=.62):o=(x.astype(np.float32)*ass).astype(np.uint8);cv2.ellipse(o,(540,960),(76,76),0,0,360,(92,92,92),11,cv2.LINE_AA);cv2.ellipse(o,(540,960),(76,76),k*13,0,95,(245,245,245),11,cv2.LINE_AA);return o
def bas(x,n=90,q=12):return K(cv2.imdecode(cv2.imencode('.jpg',cv2.resize(x,(n,n*16//9),interpolation=cv2.INTER_AREA),[1,q])[1],1))
def sang(g,ref):r_=cv2.resize(ref,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32);f=g.astype(np.float32);m=np.clip((np.abs(f-r_).max(2)-26)/30,0,1)[...,None];y=f.mean(2);R=np.stack([y*1.15+38,y*.16,y*.15],2);return gr(np.clip(f*(1-m)+R*m,0,255).astype(np.uint8))
def bug(av,ap,nom):
    g=fabrique(av+ap,16,2800,f'{W_}/{nom}.avi');src=av+ap;G=lambda j:sang(g[min(j,len(g)-1)],src[min(j,len(src)-1)]);z=av[-1]
    c=[z]*5+[rond(z,k,1-.38*min(1,k/4)) for k in range(12)]+[bas(x) for x in av[-12:-7]]+[bas(av[-7],60)]*3+[G(j) for j in(17,18,19,19,19,20,21,22,22,23)];return c,G
def bugs():
    N0=np.zeros((1920,1080,3),np.uint8);y0,y2=V(F(fin('gesicht')-.3)),V(F(fin('auge')-.3))
    c,G=bug([V(i) for i in range(CF-24,CF)],[y0]*7+[y2]*7,'g1');a=c+[G(j) for j in(26,27,27,28)]+[bas(y0,70)]*4+[G(j) for j in(33,34,34,35,36)]+[bas(y2,60)]*3;a+=[rond(N0,k) for k in range(NB-len(a)-3)]+[N0]*3
    nb=ig-ib;vis=[V(i) for i in range(ig+2,ig+16)];c,G=bug([V(i) for i in range(ib-24,ib)],vis,'g2');b=c+[G(j) for j in(26,28,29,29,30,31)]+[rond(N0,k) for k in range(9)];r_=max(0,nb-len(b));b+=[bas(vis[0],44+7*k,14+4*k) for k in range(r_)];b=b[:nb]
    c,G=bug([V(i) for i in range(g2-24,g2)],[V(i) for i in range(tk,tk+14)],'g3');e=c[:3]+c[5:14]+c[17:20]+[G(j) for j in(18,19,19,21,22,23,26,27,29,31,33,35)];e=e[:tk-g2];assert len(a)==NB and len(e)==tk-g2;return a,b,e
def planche(ims,n,sortie,larg=216):
    P_=[]
    for i,x in ims:q=cv2.resize(x,(larg,larg*16//9),interpolation=cv2.INTER_AREA).copy();cv2.putText(q,'%.1fs'%(i/30),(5,18),0,.5,(255,255,0),1,cv2.LINE_AA);P_.append(q)
    P_+=[P_[0]*0]*(-len(P_)%n);cv2.imwrite(sortie,np.vstack([np.hstack(P_[k:k+n]) for k in range(0,len(P_),n)])[...,::-1],[1,86])
def pool():from concurrent.futures import ProcessPoolExecutor;return ProcessPoolExecutor(int(os.environ.get('OUVRIERS','4')))
if __name__=='__main__':
    t0=time.time();q=sys.argv[1]
    if q=='lot':
        i,n=int(sys.argv[2]),int(sys.argv[3])
        with pool() as ex:list(ex.map(une,TOUT[i::n],chunksize=3))
        print('paquet',i,'fini',round(time.time()-t0),'s')
    elif q=='apercu':
        a=[.1,Z.mh(Z.E['debut']['pieces'][0])+.05,Z.mh(Z.E['debut']['pieces'][-1])+.1,Z.C0-.08];b=[t+.6*(z-t) for t,z in((T['karte'],fin('karte')),(T['schema'],fin('schema')))]+[fin('schema')-.2]
        for n in Z.PL:
            L_=[p['_a'] for p in Z.PL[n]]+[fin(n)-T[n]]
            for x,y in zip(L_,L_[1:]):b+=[T[n]+x+.25*(y-x),T[n]+y-.12]
        b+=[T['gesicht']+.3,fin('gesicht')-.3,T['wand']+.6,fin('wand')-.3,fin('auge')-.4,TK+Z.mh(Z.E['fin']['moment'],'t')+.4,FIN-.3];J=[F(x) for x in a+b]
        with pool() as ex:list(ex.map(une,J))
        planche([(i,V(i)) for i in J],8,W_+'/planche.jpg',300);print('aperçu',len(J),'images',round(time.time()-t0),'s')
    else:
        man=[i for i in TOUT if not os.path.exists(f'{I}/{i:05d}.jpg')];assert not man,f'{len(man)} images manquantes'
        a,b,e=bugs();p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',W_+'/sons.wav','-af','loudnorm=I=-14.8:TP=-2:LRA=11,aresample=48000','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart','-shortest',W_+'/short.mp4'],stdin=subprocess.PIPE);pl=[];n=0
        for x in [*range(CF),*a,*range(F(A0),ib),*b,*range(ig,g2),*e,*range(tk,NF)]:
            x=V(x) if isinstance(x,int) else x;p.stdin.write(x.tobytes())
            if n%45==8:pl.append((n,x))
            n+=1
        p.stdin.close();assert p.wait()==0;planche(pl,10,W_+'/controle.jpg')
        s=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',W_+'/short.mp4','-af','ebur128=peak=true,silencedetect=n=-45dB:d=0.4','-f','null','-'],capture_output=True,text=True,encoding='utf-8',errors='replace').stderr
        R=dict(episode=Z.NOMEP,duree=round(n/30,1),volume_LUFS=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',s)[-1]),pic_dBFS=float(re.findall(r'Peak:\s+(-?[\d.]+)',s)[-1]),silences=[float(x) for x in re.findall(r'silence_duration: ([\d.]+)',s)],voix_a_revoir=json.load(open(Z.DV+'/mots.json',encoding='utf-8')).get('_revoir',[]));json.dump(R,open(W_+'/controle.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);print(R,round(time.time()-t0),'s')
