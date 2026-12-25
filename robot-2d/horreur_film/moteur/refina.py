# refina.py : passa por todos os materiais da cena e poe o que falta para parecer objeto de verdade:
# relevo fino, quina gasta, fresta suja, brilho irregular e cor que varia de peca para peca. Roda no Cycles, depois do cenario montado.
import os
from kit import *
CLASSES=(('madeira',('dormente','tabuado','tabuas','deck','pranchas')),('taco',('parquet',)),('tijolo',('tijolo','paralele','paver')),('pedra',('marmore','rocha','estratos','terra','areia','casca','mosaico','fachada','paris','arranha')),('pano',('lona','saco','seda','damasco')),('metal',('ferrugem','zinco','verde_ond')))
#        relevo(forca,dist)  escala fina  escala media  quina  fresta  rug +-  mancha
PAR=dict(madeira=(.55,.006,(5,70),2.2,.55,.55,.16,.22),taco=(.25,.002,(6,60),1.4,.25,.55,.20,.20),tijolo=(.75,.012,(38,38),1.6,.45,.45,.12,.26),pedra=(.60,.012,(26,26),1.3,.40,.50,.12,.24),pano=(.45,.004,(90,90),2.6,.18,.50,.08,.16),metal=(.22,.002,(12,90),2.4,.75,.55,.24,.26),tinta=(.16,.0018,(60,60),1.8,.50,.55,.16,.13),pedrinha=(.60,.006,(30,30),4.,.35,.45,.10,.22))
def classe(m,b):
    t=m.get('tex') or ''; n=m.name.lower()
    if any(k in n for k in ('trigo','folha','capim','grama','chao4')): return None
    for c,L in CLASSES:
        if any(t.startswith(x) for x in L): return c
    if b.inputs['Metallic'].default_value>.35: return 'metal'
    if n.startswith('pedra'): return 'pedrinha'
    return 'tinta'
def refina(perto=True,quina=True):
    us={}   # maior dimensao de quem usa cada material
    for o in bpy.data.objects:
        if o.type in ('MESH','CURVE'):
            d=max(o.dimensions) if o.type=='MESH' else 1.
            for s in o.material_slots:
                if s.material: us.setdefault(s.material.name,[]).append((d,o.type,bool(o.type=='MESH' and o.data.uv_layers)))
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.get('ref') or m.name not in us: continue
        N=m.node_tree.nodes; l=m.node_tree.links; b=N.get('Principled BSDF')
        if not b or b.inputs['Alpha'].links or b.inputs['Alpha'].default_value<1: continue
        if b.inputs['Emission Strength'].default_value>.3 and not b.inputs['Emission Strength'].links: continue
        c=classe(m,b)
        if not c: continue
        m['ref']=1; fb,di,fi,me,qu,fr,ru,ma=PAR[c]; ds=sorted(x[0] for x in us[m.name]); D=ds[len(ds)//2]; uvok=all(x[2] for x in us[m.name]) and c in ('madeira','taco','pano','metal') and bool(m.get('tex')); grande=D>22; k=1. if not grande else 1/8.
        tc=N.new('ShaderNodeTexCoord'); oi=N.new('ShaderNodeObjectInfo'); P=tc.outputs['UV' if uvok else 'Object']
        def no(t,**p):
            x=N.new(t)
            for a,v in p.items(): setattr(x,a,v)
            return x
        def lg(a,s): l.new(a,s) if hasattr(a,'node') else setattr(s,'default_value',a)
        def math_(op,a,b_=0.,c_=None,cl=False):
            x=no('ShaderNodeMath',operation=op,use_clamp=cl); lg(a,x.inputs[0]); lg(b_,x.inputs[1])
            if c_ is not None: lg(c_,x.inputs[2])
            return x.outputs[0]
        def ruido(esc,det=5.,rug=.6,vec=None,dist=0.):
            mp=no('ShaderNodeMapping'); l.new(vec or P,mp.inputs[0]); mp.inputs['Scale'].default_value=(esc if isinstance(esc,tuple) else (esc,)*3)
            l.new(desl,mp.inputs['Location']); x=no('ShaderNodeTexNoise'); l.new(mp.outputs[0],x.inputs['Vector']); x.inputs['Scale'].default_value=1.; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rug; x.inputs['Distortion'].default_value=dist; return x.outputs[0]
        def faixa(v,a,b_,c_=0.,d=1.,suave=True):
            x=no('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP' if suave else 'LINEAR'; lg(v,x.inputs[0]); [setattr(x.inputs[i+1],'default_value',q) for i,q in enumerate((a,b_,c_,d))]; return x.outputs[0]
        def mist(f,a,b_,modo='MIX'):
            x=no('ShaderNodeMix',data_type='RGBA',blend_type=modo); x.clamp_factor=True; lg(f,x.inputs[0]); lg(a,x.inputs[6]); lg(b_,x.inputs[7]); return x.outputs[2]
        ds_=no('ShaderNodeVectorMath',operation='SCALE'); ds_.inputs[0].default_value=(37.,19.,11.); l.new(oi.outputs['Random'],ds_.inputs['Scale']); desl=ds_.outputs[0]
        fino=ruido((fi[0]*k,fi[1]*k,fi[1]*k),4.,.62); medio=ruido(me*k,5.,.58,dist=.4); macro=ruido(.45*k,3.,.5)
        ic=b.inputs['Base Color']; cor=ic.links[0].from_socket if ic.links else tuple(ic.default_value)
        # cor: varia por peca, por mancha e no veio
        hs=no('ShaderNodeHueSaturation'); lg(cor,hs.inputs['Color']); l.new(faixa(oi.outputs['Random'],0,1,.488,.512,False),hs.inputs['Hue']); hs.inputs['Saturation'].default_value=1.04; l.new(math_('MULTIPLY',faixa(medio,.25,.75,1-ma,1+ma*.75),faixa(oi.outputs['Random'],0,1,.92,1.10,False)),hs.inputs['Value']); cor=hs.outputs[0]
        cor=mist(faixa(fino,.55,.30,0,.42 if c in ('madeira','taco') else .22),cor,(.30,.16,.14,1),'MULTIPLY')
        nor=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
        if quina and not grande and c!='pano':
            bv=no('ShaderNodeBevel'); bv.samples=3; bv.inputs['Radius'].default_value=min(.012,.02*D+.002); ge=no('ShaderNodeNewGeometry'); dt=no('ShaderNodeVectorMath',operation='DOT_PRODUCT'); l.new(bv.outputs[0],dt.inputs[0]); l.new(ge.outputs['Normal'],dt.inputs[1]); q=math_('MULTIPLY',faixa(dt.outputs['Value'],.995,.86),faixa(medio,.30,.62,.25,1.)); cl=no('ShaderNodeHueSaturation'); l.new(cor,cl.inputs['Color']); cl.inputs['Saturation'].default_value=.80 if c!='metal' else .55; cl.inputs['Value'].default_value=1.75; cor=mist(math_('MULTIPLY',q,qu),cor,cl.outputs[0])
            if nor is None: nor=bv.outputs[0]
        else: q=0.
        if not grande:
            ao=no('ShaderNodeAmbientOcclusion'); ao.samples=3; ao.inputs['Distance'].default_value=min(.30,.08+.10*D); su=math_('MULTIPLY',faixa(ao.outputs['AO'],.80,.18),fr); cor=mist(su,cor,(.16,.075,.085,1),'MULTIPLY')
        l.new(cor,ic)
        # brilho irregular
        r0=b.inputs['Roughness'].default_value; l.new(math_('ADD',faixa(medio,.25,.75,max(.06,r0-ru),min(1.,r0+ru*.6)),faixa(fino,.3,.7,-.05,.05)),b.inputs['Roughness'])
        if c=='metal': b.inputs['Metallic'].default_value=max(b.inputs['Metallic'].default_value,.72) if not m.get('tex') else b.inputs['Metallic'].default_value; b.inputs['Specular IOR Level'].default_value=.6
        if c=='tinta' and r0<.6: b.inputs['Coat Weight'].default_value=.22; b.inputs['Coat Roughness'].default_value=.18
        if c=='pano':
            try: b.inputs['Sheen Weight'].default_value=.25; b.inputs['Sheen Roughness'].default_value=.5
            except Exception: pass
        if c=='taco': b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.22
        # relevo: medio + fino somados
        alt=math_('ADD',math_('MULTIPLY',fino,.55),math_('MULTIPLY',medio,.9 if c in ('pedra','pano','tijolo','pedrinha') else .45)); bp=no('ShaderNodeBump'); bp.inputs['Strength'].default_value=fb; bp.inputs['Distance'].default_value=di/k; l.new(alt,bp.inputs['Height'])
        if nor is not None: l.new(nor,bp.inputs['Normal'])
        l.new(bp.outputs[0],b.inputs['Normal'])
def chao4(nome,cores,esc=1.,rug=.96,cascalho=1.,rastro=None,racha=.6,neb=None,umido=0.):
    """terra de verdade: tres tons, graos, rachaduras e ondas do vento. coordenada em metros (UV). cores=(escura,media,clara,po)"""
    m=bpy.data.materials.new('chao4_'+nome); m.use_nodes=True; m['tex']='terra'; m['ref']=1; N=m.node_tree.nodes; l=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=.18; tc=N.new('ShaderNodeTexCoord')
    def no(t,**p):
        x=N.new(t); [setattr(x,a,v) for a,v in p.items()]; return x
    def lg(a,s): l.new(a,s) if hasattr(a,'node') else setattr(s,'default_value',a)
    def ma(op,a,b_=0.): x=no('ShaderNodeMath',operation=op); lg(a,x.inputs[0]); lg(b_,x.inputs[1]); return x.outputs[0]
    def ru(e,d=6.,r=.6,dist=0.,ex=1.): mp=no('ShaderNodeMapping'); l.new(tc.outputs['UV'],mp.inputs[0]); mp.inputs['Scale'].default_value=(e*esc,e*esc*ex,1); x=no('ShaderNodeTexNoise'); l.new(mp.outputs[0],x.inputs['Vector']); x.inputs['Scale'].default_value=1; x.inputs['Detail'].default_value=d; x.inputs['Roughness'].default_value=r; x.inputs['Distortion'].default_value=dist; return x.outputs[0]
    def fx(v,a,b_,c_=0.,d=1.): x=no('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); lg(v,x.inputs[0]); [setattr(x.inputs[i+1],'default_value',q) for i,q in enumerate((a,b_,c_,d))]; return x.outputs[0]
    def mi(f,a,b_,modo='MIX'): x=no('ShaderNodeMix',data_type='RGBA',blend_type=modo); lg(f,x.inputs[0]); lg(a,x.inputs[6]); lg(b_,x.inputs[7]); return x.outputs[2]
    g=ru(.35,5,.55,.6); d=ru(2.6,7,.62,.3); f=ru(24,5,.7); c=mi(fx(g,.36,.64),cor4(cores[0]),cor4(cores[1])); c=mi(fx(d,.44,.70,0,.85),c,cor4(cores[2])); c=mi(fx(ru(.9,6,.6,1.2),.56,.74,0,.7),c,cor4(cores[3])); c=mi(fx(f,.50,.28,0,.55),c,(.35,.17,.15,1),'MULTIPLY')
    v=no('ShaderNodeTexVoronoi',feature='F1'); mp=no('ShaderNodeMapping'); l.new(tc.outputs['UV'],mp.inputs[0]); mp.inputs['Scale'].default_value=(11*esc,11*esc,1); l.new(mp.outputs[0],v.inputs['Vector']); v.inputs['Scale'].default_value=1; gr=ma('MULTIPLY',fx(v.outputs[0],.36,.12),fx(d,.42,.60)); c=mi(ma('MULTIPLY',gr,.55*cascalho),c,mi(fx(ru(5),.4,.6),cor4(cores[0]),cor4(cores[3])))
    ve=no('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); mp=no('ShaderNodeMapping'); l.new(tc.outputs['UV'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1.5*esc,1.5*esc,1); di=no('ShaderNodeVectorMath',operation='ADD'); l.new(mp.outputs[0],di.inputs[0]); nn=no('ShaderNodeTexNoise'); l.new(mp.outputs[0],nn.inputs['Vector']); nn.inputs['Scale'].default_value=2.; sc_=no('ShaderNodeVectorMath',operation='SCALE'); l.new(nn.outputs[1],sc_.inputs[0]); sc_.inputs['Scale'].default_value=.35; l.new(sc_.outputs[0],di.inputs[1]); l.new(di.outputs[0],ve.inputs['Vector']); ve.inputs['Scale'].default_value=1
    fe=ma('MULTIPLY',fx(ve.outputs[0],.040,.004),fx(g,.42,.58,0,racha)); c=mi(fe,c,(.22,.09,.09,1),'MULTIPLY'); h=ma('ADD',ma('ADD',ma('MULTIPLY',d,1.0),ma('MULTIPLY',f,.16)),ma('SUBTRACT',ma('MULTIPLY',gr,.42*cascalho),ma('MULTIPLY',fe,.55)))
    if rastro:   # marcas de roda: lista de (x centro, largura) ao longo de Y ou ('x', y centro, largura)
        sx=no('ShaderNodeSeparateXYZ'); l.new(tc.outputs['UV'],sx.inputs[0])
        for t in rastro:
            ei=1 if t[0]=='x' else 0; t=t[1:] if t[0]=='x' else t; s=ma('ABSOLUTE',ma('SUBTRACT',ma('ADD',sx.outputs[ei],ma('MULTIPLY',ma('SUBTRACT',g,.5),.12)),t[0])); k=fx(s,t[1]*.62,t[1]*.42); wv=no('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); l.new(tc.outputs['UV'],wv.inputs['Vector']); wv.inputs['Scale'].default_value=3.6; wv.inputs['Distortion'].default_value=.5; c=mi(ma('MULTIPLY',k,.55),c,cor4(cores[0])); h=ma('SUBTRACT',h,ma('MULTIPLY',k,ma('ADD',.55,ma('MULTIPLY',wv.outputs[1],.35)))); bo=ma('MULTIPLY',fx(s,t[1]*.80,t[1]*.62),fx(s,t[1]*.48,t[1]*.62)); h=ma('ADD',h,ma('MULTIPLY',bo,.4))
    if neb: c,em=nebl(m,c,neb); l.new(em[0],b.inputs['Emission Color']); l.new(em[1],b.inputs['Emission Strength'])
    l.new(c,b.inputs['Base Color']); l.new(fx(d,.3,.7,rug-.10-umido*.4,rug),b.inputs['Roughness']); bp=no('ShaderNodeBump'); bp.inputs['Strength'].default_value=.85; bp.inputs['Distance'].default_value=.045; l.new(h,bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
import sys
def ciclos(am=24,esc=100):
    """liga o Cycles na placa de video, com limpeza de ruido"""
    sc=bpy.context.scene; bpy.ops.preferences.addon_enable(module='cycles'); p=bpy.context.preferences.addons['cycles'].preferences; 
    if sys.platform=='darwin': p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',d.type=='METAL') for d in p.devices]
    else:   # 2-5d-skill: the processor unless a graphics card is asked for and found
        achou=False
        if os.environ.get('SHORTS_GPU'):
            for t_ in ('OPTIX','CUDA','HIP','ONEAPI'):
                try: p.compute_device_type=t_; p.get_devices()
                except Exception: continue
                u_=[d for d in p.devices if d.type==t_]
                if u_: [setattr(d,'use',d.type==t_) for d in p.devices]; achou=True; break
        if not achou: os.environ['CPU']='1'
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU' if os.environ.get('CPU') else 'GPU'; c.samples=am; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.adaptive_min_samples=8; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=not os.environ.get('CPU'); c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.transparent_max_bounces=8; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4.; c.sample_clamp_direct=8.; c.seed=7; c.use_animated_seed=False if hasattr(c,'use_animated_seed') else None; sc.render.use_persistent_data=not os.environ.get("SEMPRE_NOVO"); sc.render.resolution_percentage=esc
