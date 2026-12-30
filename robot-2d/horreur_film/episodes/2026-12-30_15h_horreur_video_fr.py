# La video maudite : le telephone (et la femme sur l'ecran), dessine par-dessus les plans qui ont un champ "tel".
from acteurs import *
import plano
def dessine(Q, q, i, acteurs):
    J = plano.D['plans'][i].get('tel')
    if not J: return
    s = J.get('s', 150); x = J.get('x', 540); y = J.get('y', 1240); ang = J.get('r', -7) + 2.5 * math.sin(q * .11); dy = 9 * math.sin(q * .15); g = (q % 17) in (0, 1)
    def fn(c):
        c.save(); c.translate(x, y + dy); c.rotate(ang)
        c.drawPath(el(0, 0, s * 1.15, s * 1.45), F('#A63CF0', .20))
        b = ret(-s * .66, -s * 1.18, s * .66, s * 1.18, s * .18); c.drawPath(b, S(s * .11, '#C9A8FF')); c.drawPath(b, F('#17101F'))
        c.drawPath(ret(-s * .56, -s * 1.02, s * .56, s * 1.02, s * .08), F('#4A2A80' if g else '#2A1650'))
        u = s * .06 if g else 0
        c.drawPath(cur([(-s * .50 + u, s * .85), (-s * .46 + u, -s * .30), (-s * .25 + u, -s * .74), (s * .25 + u, -s * .74), (s * .46 + u, -s * .30), (s * .50 + u, s * .85), (0 + u, s * .62)], True), F('#08040E'))
        c.drawPath(el(u, -s * .12, s * .31, s * .46), F('#EDE6F8'))
        for k in (-1, 1): c.drawPath(el(u + k * s * .13, -s * .24, s * .095, s * .12), F('#0A0410')); c.drawPath(el(u + k * s * .13, -s * .24, s * .028, s * .032), F('#C070FF'))
        c.drawPath(el(u, s * .13, s * .09, s * (.15 + .03 * math.sin(q * .5))), F('#2A0A40'))
        c.drawPath(cur([(u - s * .05, -s * .66), (u - s * .20, -s * .20), (u - s * .30, s * .40)]), S(s * .09, '#08040E'))
        c.drawPath(ret(-s * .40, s * .90, s * .40, s * .945, s * .02), F('#3A2A4E')); c.drawPath(ret(-s * .40, s * .90, -s * .40 + s * .80 * ((q % 96) / 96), s * .945, s * .02), F('#A63CF0'))
        c.restore()
    Q.pinta(fn)
