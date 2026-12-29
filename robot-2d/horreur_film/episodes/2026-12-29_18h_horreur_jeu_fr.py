# Le de noir du jeu maudit (et sa boite), dessine par-dessus les plans qui ont un champ "jeu".
from acteurs import *
import plano
PTS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}
def dessine(Q, q, i, acteurs):
    J = plano.D['plans'][i].get('jeu')
    if not J: return
    q0, q1 = plano.T['plans'][i]; t = q - q0; fin = int((q1 - q0) * J.get('roule', 0.))
    s = J.get('s', 150); x = J.get('x', 540); y = J.get('y', 1190); face = J.get('face', 6); ang = -8 + 3 * math.sin(q * .09); dy = 10 * math.sin(q * .14)
    if t < fin: k = 1 - t / max(1, fin); face = 1 + (q // 3 * 5) % 6; ang = 400 * k * k; dy = -260 * abs(math.sin(k * 7)) * k
    def fn(c):
        if J.get('boite'):
            c.save(); c.translate(540, J.get('yb', 1690)); c.rotate(-4); b = ret(-330, -170, 330, 170, 30); c.drawPath(b, S(22, '#0C0610')); c.drawPath(b, F('#4A1E6E')); c.drawPath(ret(-290, -132, 290, 132, 20), S(10, '#E8C46A'))
            for u in (-150, 150): c.drawPath(el(u, 0, 62, 62), F('#160A20')); [c.drawPath(el(u + a * 25, b_ * 30, 10, 10), F('#E8C46A')) for a, b_ in PTS[6]]
            for u in (-28, 28): c.drawPath(el(u, -16, 20, 24), F('#E8C46A'))
            c.drawPath(cur([(-62, 38), (0, 70), (62, 38)]), S(14, '#E8C46A')); c.restore()
        c.save(); c.translate(x, y + dy); c.rotate(ang)
        c.drawPath(el(0, 0, s * 1.05, s * 1.05), F('#A63CF0', .22))
        r = ret(-s * .62, -s * .62, s * .62, s * .62, s * .2); c.drawPath(r, S(s * .14, '#C9A8FF')); c.drawPath(r, F('#17101F'))
        c.drawPath(ret(-s * .50, -s * .53, s * .50, -s * .38, s * .07), F('#3A2A4E'))
        for a, b_ in PTS[face]: c.drawPath(el(a * s * .30, b_ * s * .33, s * .115, s * .115), F('#FFFFFF'))
        c.restore()
    Q.pinta(fn)
