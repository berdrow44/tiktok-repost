# Mancha pequena que volta igual depois de refeita e sombra de verdade: fica (memoria em _visto_<cena>.json)
# ruins.py PASTA_DE_PLACAS CLIPE [--apaga] : quadros em que um material perdeu a textura e saiu preto puro (falta de memoria na placa de video). --apaga tira esses quadros para o Blender refazer. Imprime quantos
import sys,glob,os,json,cv2,numpy as np; from multiprocessing import Pool
def um(f):
    a=cv2.imread(f)
    if a is None: return f,100.
    m=(a.max(2)<=2).astype(np.uint8); m=cv2.erode(m,np.ones((5,5),np.uint8)); return f,float(m.mean()*100)
if __name__=='__main__':
    with Pool(5) as p: R=[(f,v) for f,v in p.map(um,sorted(glob.glob(f'{sys.argv[1]}/{sys.argv[2]}/q*.png')),chunksize=4) if v>.004]
    J=f'{sys.argv[1]}/_visto_{sys.argv[2]}.json'; V=json.load(open(J)) if os.path.exists(J) else {}; b=os.path.basename
    R=[(f,v) for f,v in R if not (v<.12 and b(f) in V and abs(V[b(f)]-v)<.004+.15*v)]
    if '--apaga' in sys.argv: V.update({b(f):v for f,v in R}); json.dump(V,open(J,'w')); [os.remove(f) for f,_ in R]
    print(len(R),' '.join(f'{int(os.path.basename(f)[1:5])}({v:.2f})' for f,v in R))
