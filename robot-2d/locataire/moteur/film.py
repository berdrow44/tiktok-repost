"""film.py lot <i> <n> : calcule un paquet d'images ; film.py apercu : la planche ; film.py montage : bugs, son, vidéo finale et contrôle. NE PAS MODIFIER."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import time,subprocess,json,re
from outils import *
import ep as Z;from ep import T,TK,A0,G2,CF,NB,FIN,F,fin,W_,CUT,NOM
I=W_+'/img';os.makedirs(I,exist_ok=True);ib=int(np.ceil(T['bug']*30));ig=int(np.ceil(T['gesicht']*30));g2,tk,NF=F(G2),F(TK),F(FIN)
TOUT=[*range(CF+27),*range(F(A0),ib),*range(ig,g2),*range(tk,NF)]
def une(i):
    p=f'{I}/{i:05d}.jpg'
    if not os.path.exists(p):import scenes;cv2.imwrite(p,scenes.une(i)[...,::-1],[1,96])
    return i
V=lambda i:cv2.imread(f'{I}/{i:05d}.jpg')[...,::-1];gr=lambda x:cv2.resize(x,(1080,1920),interpolation=cv2.INTER_NEAREST)
# Le bug validé par le créateur (vidéo du 29 déc., « simple, réaliste ») : un vrai fichier abîmé, dans les couleurs de l'image, puis noir. Pas de rond de chargement, pas de flou, pas de rouge.
K1=[14,15,16,17,17,17,17,18,19,20,21,22,22,22,22,22,23,25,27,42,42,43,29,30,31,31,31,31,46,47,47,47,47,33,48,48,48,48]
K2=[16,17,18,19,19,19,20,21,22,22,22,24,25,26,26,26,28,29,30,30,31,32,33,34,35,36,37]
def pousse(x,k):
    """la caméra continue d'avancer : c'est le mouvement qui casse bien l'image"""
    z=1+.007*k;return cv2.warpAffine(x,np.float32([[z,0,540*(1-z)-7*k],[0,z,960*(1-z)+4*k]]),(1080,1920),borderMode=cv2.BORDER_REFLECT)
def casse(src,ordre,n,nom,debut,force,noir,bouge=0):
    if bouge:src=[pousse(x,k-debut) if debut<k<debut+bouge else x for k,x in enumerate(src)]
    ref=[cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA).astype(np.int16) for x in src];best=None
    for f in(force,force-250,force+300,force-500,force+600,force-700,force+900,force-900):
        try:g=fabrique(src,debut,f,f'{W_}/{nom}.avi')
        except subprocess.TimeoutExpired:continue
        if len(g)<len(src)-4:continue
        z=[(g[k].astype(np.int16),ref[min(k,len(ref)-1)]) for k in range(debut+2,min(len(g),debut+(bouge or 8)),4)]
        vert=np.mean([((a[...,1]-np.maximum(a[...,0],a[...,2])>70)&(r[...,1]-np.maximum(r[...,0],r[...,2])<45)).mean() for a,r in z]);abime=np.mean([(np.abs(a-r).max(2)>40).mean() for a,r in z]);no=8*vert+abs(abime-.22)
        if best is None or no<best[0]:best=(no,g,f,vert,abime)
    assert best,'bug impossible à fabriquer';_,g,f,v,a=best;print(nom,'force',f,'vert %.3f abîmé %.2f'%(v,a),flush=True)
    l=[gr(g[min(j,len(g)-1)]) for j in ordre][:n-noir];return (l+[l[-1]]*99)[:n-noir]+[np.zeros((1920,1080,3),np.uint8)]*noir
va=lambda f,a,b:[*range(f-a,f),*range(f-2,f-2-b,-1)]      # l'image continue pendant la panne, sans saut en arrière
def bugs():
    y0,y2=V(F(fin('gesicht')-.3)),V(F(fin('auge')-.3));vi=V(ig+6)
    return casse([V(i) for i in range(CF-14,CF+27)]+[y0]*4+[y2]*4,K1,NB,'g1',14,3000,4,27),casse([V(i) for i in va(ib,14,27)]+[vi]*8,K1,ig-ib,'g2',14,3000,4,27),casse([V(i) for i in va(g2,16,8)]+[V(i) for i in range(tk,tk+14)],K2,tk-g2,'g3',16,2500,0)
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
