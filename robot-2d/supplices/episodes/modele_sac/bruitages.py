# sons.py : bruitages de l'episode, un bloc par plan (outils : voir montage.py et moteur/som/sons.py)
plouf=lambda t,g=-6,k=1:(X(baque(.8,46,9),t,g),X(norm(pf(branco(.9,12+k),300,5000))*np.exp(-T(.9)/.28),t,g-4))
coup=lambda t,g=-5,f=70:(X(baque(.35,f,3),t,g),X(madeira(230,.3,3),t,g-4))
def bat(t,g=-6): X(baque(.22,58,1),t,g); X(baque(.20,50,2),t+.17,g-3)
def bul(t,d,g,sem=1):
    R=np.random.default_rng(sem)
    for q in np.arange(0,d,.13): X(pop(float(R.uniform(180,320)),float(R.uniform(500,900))),t+q+float(R.uniform(0,.06)),g-float(R.uniform(0,6)))
def feu(n,g=-24): X(crepita(f_(n)-d_(n),45,DEB[n],.0,900,7000),d_(n),g)
[X(zunido(.22,600,2100,i),d_(n)-.11,-21) for i,n in enumerate(plano.IDS) if n not in('00','23')]
[X(norm(pf(branco(.10,q),1500,6000))*np.exp(-T(.10)/.03),q/24,-20) for q in range(52,DEB['02']-2,7)]
X(grogne(.7,78,5),plano.CHIEN/24-.03,-13); X(feule(.6,6),plano.CHAT/24,-14)
X(gente_(1.2,20,3),d_('02'),-20); X(pancada(120,1.6,.5,2),d_('02'),-15)
X(bigorna(1.3,520,4),d_('03')+.05,-15); X(espanto(.9,3),d_('03')+.5,-17)
[X(passo(q),d_('04')+q*.13,-12) for q in range(8)]; coup(plano.ATTRAPE/24); X(viva(1.0,4),plano.ATTRAPE/24,-18)
X(madeira(140,.6,5),d_('05')+.1,-12); X(gente_(1.3,20,5),d_('05'),-21)
X(papel(.5,6,60),d_('06')+.12,-12); X(viva(1.1,6),d_('06')+.2,-18)
coup(d_('07')+.05,-7,60); [X(capim(.16,q),d_('07')+.2+q*.2,-17) for q in range(6)]
for n,b in(('08',grogne(.9,78,8)),('09',feule(.8,9))): coup(plano.TOMBE[n]/24,-6,60); X(b,plano.TOMBE[n]/24+.30,-11)
X(feule(.4,19),f_('09')-.5,-15); X(pop(),d_('10')+.3,-11); X(feule(1.0,20)*.7,d_('10')+.45,-22)
h=plano.PAPIER/24; X(papel(.35,11),h-.02,-13); [X(capim(.13,q),h+.2+q*.15,-19) for q in range(int((f_('11')-h-.5)/.15))]; X(tinido(2600,.6,11),f_('11')-.35,-19)
a=d_('12'); D=(FINP['12']-DEB['12']-5)/24; [(X(capim(.14,q),a+D*(q+.5)/8,-14),X(clique(.05,900,6000,.008,q),a+D*(q+.9)/8,-15)) for q in range(8)]
X(baque(1.2,38,13),plano.NOIRCI/24-.1,-6)
[X(norm(pf(branco(.22,q),250,1800))*np.sin(np.pi*T(.22)/.22),d_('14')+.1+q*.25,-15) for q in range(int((f_('14')-d_('14')-.2)/.25))]
[X(norm(pf(branco(.34,q),500,2600))*np.sin(np.pi*T(.34)/.34)**2,d_('15')+.3+q*.55,-17) for q in range(4)]
[X(norm(pf(branco(.26,q),700,3200))*np.sin(np.pi*T(.26)/.26)**2,d_('15b')+.15+q*.38,-15) for q in range(6)]; [bat(d_('15b')+.1+q*.6,-11) for q in range(4)]
X(risada(1.1,16),f_('16')-1.15,-19); X(papel(.3,17),d_('17'),-14); X(tinido(3100,.7,17),d_('17')+.25,-18)
for i,q in enumerate(plano.MORD[:2]): coup(q/24,-4); X(feule(.35,q) if i else grogne(.40,82,q),q/24-.12,-9)
feu('19',-15); [bat(d_('19')+.05+q*.36,-8) for q in range(int((f_('19')-d_('19'))/.36))]
[X(passo(30+q,120),d_('20')+.1+q*.31,-9) for q in range(4)]; X(vento(1.4,21),d_('21'),-15); X(madeira(120,.7,21),d_('21')+.2,-15)
[(X(baque(.7,44,i),q/24,-5),X(gente_(.5,20,i),q/24,-19)) for i,q in enumerate(plano.COMPTE)]
X(assobio_cai(f_('23')-d_('23'),1900,420),d_('23')+.02,-15); X(vento(f_('23')-d_('23'),23),d_('23'),-12); X(viva(.8,23),d_('23'),-18)
[X(corta_(q),d_('24')+.25+q*.42,-14) for q in range(3)]; X(grogne(.5,84,24),d_('24')+.1,-13); X(feule(.4,24),d_('24')+.6,-14)
plouf(d_('25')+.02,0); X(corta_(9),d_('25')+.35,-9); X(feule(.4,25),d_('25')+.8,-15)
bul(d_('26'),f_('26')-d_('26')-.1,-13,2); X(baque(.9,40,26),d_('26'),-7)
for n in('27','28'): [X(norm(pf(branco(.24,q),400,2600))*np.sin(np.pi*T(.24)/.24),d_(n)+.05+q*.34,-14) for q in range(int((f_(n)-d_(n))/.34))]
X(grogne(.3,110,27),d_('27')+.5,-17); X(feule(.35,28),d_('28')+.35,-16); bul(d_('29'),f_('29')-d_('29'),-15,5)
t=d_('29b')+.1; g=.65
while t<f_('29b')-.25: bat(t,-5); t+=g; g*=1.32
bul(d_('29b'),f_('29b')-d_('29b'),-18,7); X(brilho_(),d_('30')+.1,-20); m=mots('30'); [X(pop(),(m[2]+7*k)/24,-10) for k in(0,1)]; X(grogne(.35,90,30),m[2]/24+.05,-15); X(feule(.4,30),m[2]/24+.40,-15)
