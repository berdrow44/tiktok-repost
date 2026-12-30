"""Met la vidéo sur YouTube une seule fois, et la note dans etat.json. Jamais un test. NE PAS MODIFIER."""
import datetime,json,os,sys
RAC=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(RAC),'robot'));EP=os.environ['EPISODE'];V=sys.argv[1];D=json.load(open(f'{RAC}/episodes/{EP}.json',encoding='utf-8'));FI=RAC+'/etat.json';E=json.load(open(FI,encoding='utf-8'))
if D.get('test',True) is not False:print('Essai : pas de publication');sys.exit()
if any(v['episode']==EP for v in E['videos']):print('Déjà publié');sys.exit()
c=json.load(open(os.environ['TRAVAIL']+'/controle.json',encoding='utf-8'))
if not 60<=c['duree']<=110 or not -18<=c['volume_LUFS']<=-12:sys.exit(f'Contrôle raté, rien publié : {c}')
import youtube
os.environ['LANGUE']='fr';i=youtube.envoyer(V,D['titre'],D['description'],D.get('tags',[]),statut=D.get('statut','public'))
E['videos'].append(dict(id=i,episode=EP,titre=D['titre'],resume=D.get('resume',''),corps=[x['image'] for x in D['parasite']['corps']],animal=D['animal'],date=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes')));json.dump(E,open(FI,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
