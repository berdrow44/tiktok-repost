# vel.py HIST PREVIA : mede o quanto a camera anda, quadro a quadro -> som/velocidade.json
import cv2,sys,json,numpy as np
c=cv2.VideoCapture(sys.argv[2]); A=None; V=[]
while True:
    ok,f=c.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(f,(135,240)),cv2.COLOR_BGR2GRAY)
    if A is None: V.append(0.)
    else: u=cv2.calcOpticalFlowFarneback(A,g,None,.5,4,21,3,5,1.1,0); m=np.linalg.norm(u,axis=2); V.append(float(np.percentile(m,60))*8)
    A=g
json.dump(V,open(sys.argv[1]+'/som/velocidade.json','w')); V=np.array(V); print(sys.argv[1],len(V),'mediana %.1f p95 %.1f max %.1f px/q'%(np.median(V),np.percentile(V,95),V.max()),'picos',[int(i) for i in np.argsort(V)[::-1][:12]])
