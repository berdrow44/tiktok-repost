# defauts.py : reperes de temps attendus par la bibliotheque ; ceux du plano de l'episode s'ils existent, sinon "jamais"
import plano
_g = lambda n, d: getattr(plano, n, d)
NQ = plano.NQ; ARR = _g('ARR', 99999); BIPS = _g('BIPS', [(99999, 1)]); BIPE = _g('BIPE', [(99999, 1)]); BOCA = _g('BOCA', [0.] * (NQ + 90)); NOIR = _g('NOIR', (99990, 99991, 99992)); CHOIX = _g('CHOIX', 99995); FIN = _g('FIN', 99999); PATRON = _g('PATRON', [])
COUPS = _g('COUPS', (5, 18, 31)); CHIEN = _g('CHIEN', 99999); CHAT = _g('CHAT', 99999); CHUTE = _g('CHUTE', 99999); K1 = _g('K1', 99999); COEUR = _g('COEUR', 99999)
