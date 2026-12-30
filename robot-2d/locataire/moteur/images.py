"""Fabrique les images demandées par l'épisode (décors et corps, Agnès), détoure les corps, et range une planche quadrillée pour lire les positions. NE PAS MODIFIER."""
import os,sys,json,time,base64,urllib.request
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
RAC=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));NOM=os.environ['EPISODE'];E=json.load(open(f'{RAC}/episodes/{NOM}.json',encoding='utf-8'));O=f'{RAC}/episodes/{NOM}/images';os.makedirs(O,exist_ok=True);TMP=os.environ['TRAVAIL'];os.makedirs(TMP,exist_ok=True)
ST=" Completely empty place, no animal, no person. Bad amateur smartphone photo taken in a hurry at night, phone tilted, off-centre framing, weak light, deep blacks but the place stays readable, noise, slightly out of focus. Photorealistic, not cinematic, no text."
G=" Plain flat medium grey background, soft even light, sharp, photorealistic, whole subject inside the frame, no text, no blood, no wound."
IM=E.get('images',{});BI=json.load(open(RAC+'/bibliotheque/images.json',encoding='utf-8'));ex_=lambda n:next((p for b in(O,RAC+'/bibliotheque') for e in('jpg','webp') if os.path.exists(p:=f'{b}/{n}.{e}')),None)
def gen(n):
    v=IM[n];b={"model":"agnes-image-2.5-flash","prompt":v['prompt'].strip()+(ST if v['type']=='decor' else G+(' Thick fur or feathers fully covering the belly.' if v.get('animal') else '')),"size":"2K","ratio":"9:16","extra_body":{"response_format":"url"}}
    if v.get('depuis'):
        a=cv2.imread(f"{TMP}/{v['depuis']}.png") if os.path.exists(f"{TMP}/{v['depuis']}.png") else cv2.imread(ex_(v['depuis']),-1)
        if a.shape[2]==4:al=a[...,3:]/255;a=(a[...,:3]*al+128*(1-al)).astype(np.uint8)
        b['extra_body']['image']=['data:image/jpeg;base64,'+base64.b64encode(cv2.imencode('.jpg',a,[1,93])[1]).decode()]
    er=''
    for k in range(4):
        try:
            u=json.load(urllib.request.urlopen(urllib.request.Request('https://apihub.agnes-ai.com/v1/images/generations',data=json.dumps(b).encode(),headers={'Authorization':'Bearer '+os.environ['AGNES_API_KEY'],'Content-Type':'application/json','User-Agent':'Mozilla/5.0'}),timeout=150))['data'][0]['url']
            x=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=90).read();a=cv2.imdecode(np.frombuffer(x,np.uint8),1);cv2.imwrite(f'{TMP}/{n}.png',a);return n,a
        except Exception as x:er=f"{type(x).__name__} {getattr(x,'code','')}";time.sleep(12)
    sys.exit(f'image {n} impossible : {er}')
A=[n for n in IM if not ex_(n) or IM[n].get('refaire')];tour=[[n for n in A if IM[n].get('depuis') not in A],[n for n in A if IM[n].get('depuis') in A]];S=None
for t in tour:
    with ThreadPoolExecutor(2) as ex:R=list(ex.map(gen,t))
    for n,a in R:
        if IM[n]['type']=='decor':cv2.imwrite(f'{O}/{n}.jpg',cv2.resize(a,(1080,1920),interpolation=cv2.INTER_AREA),[1,92])
        else:
            from rembg import remove,new_session
            S=S or new_session('isnet-general-use');a=cv2.resize(a,(900,1600),interpolation=cv2.INTER_AREA);o=remove(a,session=S).astype(np.float32);al=o[...,3]/255;o[...,3]=np.clip((cv2.GaussianBlur(cv2.erode(al,np.ones((3,3))),(0,0),1)-.1)/.8,0,1)*255;cv2.imwrite(f'{O}/{n}.webp',np.uint8(o),[cv2.IMWRITE_WEBP_QUALITY,92])
        print(n,'ok',flush=True)
def vue(n):
    a=cv2.imread(ex_(n),-1);h,w=a.shape[:2]
    if a.shape[2]==4:al=a[...,3:]/255;a=(a[...,:3]*al+np.array([120,60,120])*(1-al)).astype(np.uint8)
    a=a.copy();v={**BI.get(n,{}),**IM.get(n,{})}
    for x in range(0,w,100):cv2.line(a,(x,0),(x,h),(0,255,255),1);cv2.putText(a,str(x),(x+3,24),0,.7,(0,255,255),2)
    for y in range(0,h,100):cv2.line(a,(0,y),(w,y),(0,255,255),1);cv2.putText(a,str(y),(3,y+24),0,.7,(0,255,255),2)
    for x,y,r in v.get('yeux',[]):cv2.circle(a,(int(x),int(y)),int(r),(0,0,255),3)
    for y in v.get('etire',[]):cv2.line(a,(0,int(y)),(w,int(y)),(0,255,0),4)
    cv2.putText(a,n,(20,h-30),0,1.6,(255,255,255),5);return a
L=[vue(n) for n in IM]
for n,a in zip(IM,L):cv2.imwrite(f'{RAC}/resultats/{NOM}_img_{n}.jpg',cv2.resize(a,(900,1600),interpolation=cv2.INTER_AREA),[1,82])
