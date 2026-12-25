# objetos 2D que os personagens seguram ou que voam (unidades de cabeca, canvas ja no espaco do boneco) e efeitos de tela
from bonecos import *
import random
def serra(c,A,B,arco=.36,cor='#4A3A40',cabo='#D8691E',lam='#B8866A'):
    """serra de arco: A = cabo, B = ponta"""
    A,B=np.array(A,float),np.array(B,float); u=(B-A)/np.hypot(*(B-A)); n=np.array([u[1],-u[0]]); n=n if n[1]<0 else -n; c.drawLine(*A,*B,S(.040)); c.drawLine(*A,*B,S(.022,lam)); p=skia.Path(); a=A+n*arco*.55+u*.02; b=B+n*arco*.62-u*.10; p.moveTo(*A); p.lineTo(*a); p.lineTo(*(b)); p.quadTo(*(B+n*arco*.60+u*.03),*(B+n*arco*.38+u*.02)); p.lineTo(*B); c.drawPath(p,S(.062)); c.drawPath(p,S(.030,cor)); c.drawLine(*(A-u*.06-n*.03),*(A+u*.05+n*.05),S(.105)); c.drawLine(*(A-u*.06-n*.03),*(A+u*.05+n*.05),S(.068,cabo))
def serra_branca(c,A,B,cabo):
    A,B,H=[np.array(k,float) for k in (A,B,cabo)]
    for w,cr in ((.050,TR),(.024,'#F4F2F0')): p=skia.Path(); p.moveTo(*(A+[0,.17])); p.lineTo(*A); p.lineTo(*B); p.lineTo(*H); c.drawPath(p,S(w,cr)); c.drawLine(*(A+[0,.17]),*(H-[.03,.02]),S(w*.8,cr))
    c.drawLine(*H,*(H+[.03,.15]),S(.115)); c.drawLine(*H,*(H+[.03,.15]),S(.075,'#A87A56'))
def sanduiche(c,x,y,k=1.0,r=-6,mordida=0):
    c.save(); c.translate(x,y); c.rotate(r); c.scale(k,k)
    for y0,y1,cr in ((.05,.14,'#E8D2A0'),(-.02,.07,'#C8A878'),(-.12,.02,'#F0DEB4')): g=pol([(-.24,y0+.02),(-.05,y0-.05),(.24,y0),(.24,y1),(-.04,y1+.03),(-.24,y1)]); c.drawPath(g,F(cr)); c.drawPath(g,S(.028))
    for x,y in ((-.12,.02),(.14,.05)): c.drawPath(el(x,y,.070,.060),F(TR))
    c.restore()
def balde(c,x,y,r=.15,cor=('#7A3A34','#4C2228'),boca='#3A66A8'): p=pol([(x-r,y-r*.6),(x+r,y-r*.6),(x+r*.86,y+r*.95),(x-r*.86,y+r*.95)]); c.drawPath(p,F(cor[0],1,gl((x-r,y),(x+r,y),['#9A5046',cor[0],cor[1]],[0,.4,1]))); c.drawPath(p,S(.030)); e=el(x,y-r*.6,r,r*.32); c.drawPath(e,F(boca)); c.drawPath(e,S(.028))
def corneta(c,A,B): A,B=np.array(A,float),np.array(B,float); c.drawLine(*A,*B,S(.070)); c.drawLine(*A,*B,S(.042,'#E8C86A')); e=el(B[0]+.10,B[1],.095,.150); c.drawPath(e,F('#6A4A22')); c.drawPath(e,S(.062)); c.drawPath(e,S(.034,'#E2B84E'))
def xicara(c,x,y,k=1.0,r=0):
    c.save(); c.translate(x,y); c.rotate(r); c.scale(k,k); e=el(0,.125,.215,.050); c.drawPath(e,F('#E6DFE2')); c.drawPath(e,S(.030)); p=skia.Path(); p.moveTo(-.155,-.075); p.cubicTo(-.145,.055,-.075,.120,0,.120); p.cubicTo(.075,.120,.145,.055,.155,-.075); p.close(); c.drawPath(p,F('#FBF8F6',1,gl((-.15,0),(.15,0),['#FFFFFF','#F6F0EF','#C6BCC6'],[0,.5,1]))); [c.drawLine(a,-.06,a*.55,.11,S(.010,'#C2B8C2')) for a in (-.08,0,.08)]; c.drawPath(p,S(.032)); e=el(0,-.075,.155,.030); c.drawPath(e,F('#8A5A34')); c.drawPath(e,S(.026)); c.restore()
def caneca(c,x,y,k=1.0,r=0,dentro=0):
    c.save(); c.translate(x,y); c.rotate(r); c.scale(k,k); p=ret(-.140,-.145,.140,.170,.045); c.drawPath(ret(-.235,-.07,-.11,.10,.05),S(.050)); c.drawPath(ret(-.235,-.07,-.11,.10,.05),S(.022,'#3E6CB4')); c.drawPath(p,F('#3C68B2',1,gl((-.14,0),(.14,0),['#5E8CD2','#3C68B2','#274A84'],[0,.4,1]))); rn=random.Random(4); c.save(); c.clipPath(p,doAntiAlias=True); [c.drawPath(el(rn.uniform(-.13,.13),rn.uniform(-.12,.16),.007,.007),F('#EAF2FC')) for _ in range(26)]; c.restore(); c.drawPath(p,S(.036)); h=.030+.085*dentro; e=el(0,-.145,.140,h); c.drawPath(e,F('#2A4470')); c.save(); c.clipPath(e,doAntiAlias=True); c.drawPath(el(0,-.145+h*.35,.130,h*.92),F('#6E4024')); c.restore(); c.drawPath(e,S(.030)); c.restore()
def cafe(c,P,w=.070): q=cur(P); c.drawPath(q,S(w+.040)); c.drawPath(q,S(w,'#8A5028')); c.drawPath(q,S(w*.28,'#C8864E',.8))
def bandana(c,x,y,r=0): c.save(); c.translate(x,y); c.rotate(r); [ (c.drawPath(g,F('#C2303C')),c.drawPath(g,S(.026))) for g in (pol([(-.02,.02),(-.10,.20),(-.02,.24),(.04,.10)]),pol([(.02,.02),(.10,.17),(.12,.06),(.05,.0)]),pol([(-.09,-.05),(.09,-.05),(.07,.06),(-.07,.06)]))]; [c.drawPath(el(a,b,.010,.010),F('#FFFFFF')) for a,b in ((-.05,.15),(-.01,.18),(.06,.09),(0,0),(-.05,.0))]; c.restore()
def vidro(c,x,y,r):
    """bolinha de vidro transparente: borda clara, sombra embaixo e dois brilhos"""
    c.drawPath(el(x+r*.25,y+r*1.02,r*1.05,r*.22),F('#2A1C40',.35)); c.drawPath(el(x,y,r,r),F('#FFFFFF',1,gr((x+r*.1,y+r*.15),r*1.02,[('#C9A8C4',.10),('#D8C4DC',.22),('#F4ECF8',.62),('#8E86B0',.80)],[0,.55,.86,1]))); c.drawPath(el(x+r*.16,y+r*.42,r*.52,r*.30),F('#FFE9D8',.42)); c.drawPath(el(x-r*.10,y+r*.05,r*.30,r*.36),F('#5A6CB8',.30)); c.drawPath(el(x-r*.38,y-r*.42,r*.20,r*.13),F('#FFFFFF',.95)); c.drawPath(el(x+r*.42,y+r*.36,r*.10,r*.07),F('#FFFFFF',.7)); c.drawPath(el(x,y,r*.97,r*.97),S(r*.05,'#F8F4FF',.75))
def bolinha(c,x,y,r=.060): c.drawPath(el(x,y,r,r),F('#FFFFFF',1,gr((x-r*.3,y-r*.3),r*1.5,['#FFFFFF','#F6F4F6','#C9C2D0'],[0,.5,1]))); c.drawPath(el(x,y,r,r),S(r*.42))
def peca(c,x,y,k=1.0,r=-8): c.save(); c.translate(x,y); c.rotate(r); c.scale(k,k); p=pol([(-.17,-.06),(-.03,-.07),(-.03,-.035),(.06,-.045),(.06,-.08),(.17,-.085),(.17,.02),(.05,.03),(.05,.075),(-.17,.085)]); c.drawPath(p,F('#231E24')); c.drawPath(p,S(.020,'#120E12')); c.drawLine(-.15,-.03,-.04,-.04,S(.014,'#6A6070')); c.drawLine(.07,-.055,.15,-.06,S(.014,'#6A6070')); c.restore()
def marreta(c,A,B,cab=.30,cor='#DE7428'):
    """marreta de cravo: cabo com aneis e cabeca comprida que afina nas pontas. A = ponta do cabo, B = cabeca"""
    A,B=np.array(A,float),np.array(B,float); L_=np.hypot(*(B-A)); u=(B-A)/L_; n=np.array([-u[1],u[0]]); c.drawLine(*A,*B,S(.092)); c.drawLine(*A,*B,S(.060,'#DFA23E')); c.drawLine(*(A-n*.010),*(B-n*.010),S(.016,'#F6CE78'))
    for k in (.18,.42,.66): m=A+u*L_*k; c.drawLine(*(m-n*.030),*(m+n*.030),S(.020,'#9A6420'))
    P=[(-.5,-.032),(-.30,-.060),(-.08,-.078),(.08,-.078),(.30,-.060),(.5,-.032),(.5,.032),(.30,.060),(.08,.078),(-.08,.078),(-.30,.060),(-.5,.032)]; q=pol([tuple(B+n*a*cab+u*b) for a,b in P]); c.drawPath(q,F(cor)); c.save(); c.clipPath(q,doAntiAlias=True); c.drawLine(*(B-n*cab*.5+u*.045),*(B+n*cab*.5+u*.045),S(.050,'#A88A2A',.75)); c.drawLine(*(B-n*cab*.5-u*.040),*(B+n*cab*.5-u*.040),S(.026,'#F8B060',.9)); c.restore(); c.drawPath(q,S(.030))
def martelo(c,x,y,L,r,cor='#8A6A52'): c.save(); c.translate(x,y); c.rotate(r); c.drawLine(-L/2,0,L/2,0,S(L*.075)); c.drawLine(-L/2,0,L/2,0,S(L*.045,cor)); p=pol([(-L*.52,-L*.20),(-L*.40,-L*.14),(-L*.40,L*.14),(-L*.52,L*.20),(-L*.56,0)]); c.drawPath(p,F('#5A4A50')); c.drawPath(p,S(L*.03)); c.restore()
def puff(c,x,y,r,a=1.0,semente=0):
    rn=random.Random(semente); p=skia.Path(); n=7; L=[(math.cos(2*math.pi*i/n+.3)*r*.62,math.sin(2*math.pi*i/n+.3)*r*.44,r*rn.uniform(.40,.56)) for i in range(n)]+[(0,0,r*.6)]
    for dx,dy,k in L: q=skia.Path(); q.addOval(skia.Rect.MakeLTRB(x+dx-k,y+dy-k*.9,x+dx+k,y+dy+k*.9)); p=skia.Op(p,q,skia.PathOp.kUnion_PathOp) if not p.isEmpty() else q
    c.drawPath(p,F('#FFFFFF',a,gl((x,y-r),(x,y+r),[('#FFFFFF',a),('#FDFBFD',a),('#DAD2E2',a)],[0,.62,1]))); c.drawPath(p,S(r*.085,'#B4A9BE',a))
