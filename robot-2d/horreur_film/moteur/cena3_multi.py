# blender -b -P cena3.py -- HISTORIA CLIPE SAIDA ESC AMOSTRAS QUADROS : cenario com objetos vivos (personagem e 2D, entra na composicao). Placa de cor (q) e de distancia (z, 16 bits)
import sys,os,time; D=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index('--')+1:]; H=os.path.abspath(a[0]); sys.path[:0]=[D,H]
from kit import *; import camera as CM, plano, mundo as MU, malha3 as B3, pecas3 as PC
CLS,BASE,ESC,AM=a[1].split('+'),a[2],int(a[3]),int(a[4]); P={}; SAI=[BASE]
PULA=lambda q,pf:os.path.exists(f'{SAI[0]}/{pf}{q:04d}.png') and os.path.getsize(f'{SAI[0]}/{pf}{q:04d}.png')>2000
def vai(cl):
    SAI[0]=f'{BASE}/{cl}'; os.makedirs(SAI[0],exist_ok=True); P.clear(); P.update(plano.CLIPES[cl]); a_,b_=P['q']; L=[q for q in range(a_,b_+1) if QS is None or q in QS]; return L
QS=None if len(a)<6 or a[5]=='tudo' else {int(x) for x in a[5].split(',')}
sc=cena(AM,True,ESC); sc.render.motion_blur_shutter=.36; sc.eevee.shadow_ray_count=2
import refina, verde
td=[q for c in CLS for q in range(plano.CLIPES[c]['q'][0],plano.CLIPES[c]['q'][1]+1)]; vai(CLS[0]); getattr(MU,CLS[0])()
B3.CAM[0]=lambda q:(CM.posec(P,q)[0],CM.posec(P,q)[2]); B3.quadro(td[0]); refina.refina(); verde.anima(min(td)-1,max(td)+1); refina.ciclos(AM,ESC); sc.render.motion_blur_position='CENTER'
def cam3d(q0,q1):
    cd=bpy.data.cameras.new('cam'); cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.clip_start=.03; cd.clip_end=12000; o=bpy.data.objects.new('cam',cd); liga(o); sc.camera=o; o.rotation_mode='QUATERNION'; ant=None
    for q in range(q0-2,q1+3):
        C,R,f,_=CM.posec(P,q); M=Matrix([[R[i,0],-R[i,1],-R[i,2]] for i in range(3)]); qt=M.to_quaternion()
        if ant and ant.dot(qt)<0: qt=-qt
        ant=qt.copy(); o.location=C; o.rotation_quaternion=qt; o.keyframe_insert('location',frame=q); o.keyframe_insert('rotation_quaternion',frame=q); cd.lens=f*36/1080; cd.keyframe_insert('lens',frame=q)
    reta(o); reta(cd)
def prepara(cl):
    L=vai(cl)
    if L: cam3d(min(L),max(L))
    return L
def roda(L,pf):
    t0=time.time()
    for q in L: sc.frame_set(q); B3.quadro(q); PC.acerta(q); [f(q) for f in PC.EXTRA]; sc.render.filepath=f'{SAI[0]}/{pf}{q:04d}.png'; bpy.ops.render.render(write_still=True)
    print('RENDER %d quadros %.1fs (%.2f s/q)'%(len(L),time.time()-t0,(time.time()-t0)/max(1,len(L))),flush=True)
for cl in CLS: L=prepara(cl); roda([q for q in L if not PULA(q,'q')],'q')
if True:
    m=bpy.data.materials.new('dist'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); c=n.new('ShaderNodeCameraData'); d=n.new('ShaderNodeMath'); d.operation='DIVIDE'; d.inputs[1].default_value=.05; g=n.new('ShaderNodeMath'); g.operation='LOGARITHM'; g.inputs[1].default_value=2; k=n.new('ShaderNodeMath'); k.operation='DIVIDE'; k.inputs[1].default_value=18
    l.new(c.outputs['View Z Depth'],d.inputs[0]); l.new(d.outputs[0],g.inputs[0]); l.new(g.outputs[0],k.inputs[0]); l.new(k.outputs[0],e.inputs[0]); l.new(e.outputs[0],o.inputs[0]); bpy.context.view_layer.material_override=m
    w=bpy.data.worlds.new('longe'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1; sc.world=w; sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='Raw'; sc.render.image_settings.color_mode='BW'; sc.render.image_settings.color_depth='16'; sc.render.use_motion_blur=False; sc.eevee.taa_render_samples=1; sc.eevee.use_shadows=False; sc.render.resolution_percentage=max(20,ESC//2)
    for o in bpy.data.objects:
        if o.get('semz'): o.hide_render=True
    for cl in CLS: L=prepara(cl); roda([q for q in L if not PULA(q,'z')],'z')
