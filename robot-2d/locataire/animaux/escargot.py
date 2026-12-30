"""Modèle d'animal mignon. L'animal est posé sur le sol (y=0, le haut est négatif), centré vers x=0, environ 450 de large et 400 de haut.
PIECES : une fonction par pièce, dans l'ordre où la voix les nomme. e = dict(mou=0..1 sans vie, regard=0..1 regarde le spectateur, ver=0..1 le parasite se voit)."""
from outils import *
DEPART=[(-800,-300),(-300,-1000),(600,-800)]      # d'où arrive chaque pièce
ECLATS=[(60,-60),(-58,-150),(195,-370)]           # où ça claque quand elle se pose
ORDRE=[0,2,1]                                     # ordre de dessin, du fond vers l'avant
FENETRE=(-58,-150,128)                            # x, y, rayon : le rond où l'on voit qu'il n'y a personne dedans
TETE=(170,-350)                                   # le détail dérangeant de la fin (zoom)
def corps(c,t,e):
    c.drawOval(skia.Rect(-200,-14,210,18),P('2c5a1a',a=110))
    forme(c,[(-240,-2),(-150,-44),(20,-58),(105,-130),(150,-214),(215,-226),(238,-168),(206,-84),(176,-14),(60,2),(-120,4)],['f3cf9a','dba569','b97c49'],-226,4)
    b=1-2*e['mou'];c.drawPath(courbe([(196,-146),(212,-146+12*b),(232,-148)],False),P(TRAIT,7));c.drawCircle(178,-150,13,P('f08a7a',a=150))
def coquille(c,t,e):
    r=128;c.save();c.translate(-58,-150);c.drawCircle(0,0,r,P('ffffff',shader=grad((0,-r),(0,r),['ffb45c','e07a3a','a34a2a'])))
    sp=[(rr*math.cos(a),rr*math.sin(a)) for a,rr in((.35*i,r-8-i*4.6) for i in range(26))];c.drawPath(courbe(sp,False),P('7d3522',13));c.drawCircle(0,0,r,P(TRAIT,10));c.restore()
def yeux(c,t,e):
    b=5*math.sin(t*5)*(1-e['mou']);mou=e['mou'];v=e['ver']
    for i,(bx,by,dx) in enumerate(((172,-208,-34),(214,-206,40))):
        dx=dx*(1+1.5*mou);g=1+v*(.75+.45*math.sin(t*13+i*1.6));ex=bx+dx+b;ey=by-150+105*mou-v*26*abs(math.sin(t*6.5+i));l=17*g
        q=courbe([(bx-13,by+8),(bx-l*.9+dx*.3,by-50),(ex-l*1.25,ey+26),(ex,ey-16),(ex+l*1.25,ey+26),(bx+l*.9+dx*.4,by-50),(bx+13,by+8)]);c.drawPath(q,P('e9ba82'))
        if v>0:bandes(c,q,ey-20,by+10,t+i*.4,min(1,v*1.4))
        c.drawPath(q,P(TRAIT,8));oeil_rond(c,ex,ey-14,29,e)
PIECES=[corps,coquille,yeux]
