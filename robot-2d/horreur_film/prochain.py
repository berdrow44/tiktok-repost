# prochain.py : choisit l'episode de reserve.json a fabriquer maintenant (passage a l'heure prevue, sans Claude). Affiche son nom, ou rien.
# Un episode est retenu de son heure ("quand", heure de Paris) jusqu'a 3 h apres, s'il n'est pas deja dans etat.json. Rate ou en retard de plus de 3 h : saute, jamais deux d'un coup.
import datetime, json, os, zoneinfo
ICI = os.path.dirname(os.path.abspath(__file__)); L = lambda f, d: json.load(open(f'{ICI}/{f}', encoding='utf-8')) if os.path.exists(f'{ICI}/{f}') else d
def choisir(t, reserve, faits):
    for x in reserve:
        q = datetime.datetime.fromisoformat(x['quand']).replace(tzinfo=zoneinfo.ZoneInfo('Europe/Paris'))
        if q <= t < q + datetime.timedelta(hours=3) and x['episode'] not in faits: return x['episode']
if __name__ == '__main__':
    print(choisir(datetime.datetime.now(datetime.timezone.utc), L('reserve.json', []), {v['episode'] for v in L('etat.json', {'videos': []})['videos']}) or '')
