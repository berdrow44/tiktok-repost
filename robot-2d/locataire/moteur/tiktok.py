"""Programme l'épisode sur TikTok par Buffer, juste après YouTube, une seule fois. En essai : vérifie tout et ne programme rien. Clé : BUFFER_API_KEY (secret). NE PAS MODIFIER."""
import base64,datetime as dt,json,os,subprocess,sys,urllib.error,urllib.request
from zoneinfo import ZoneInfo
RAC=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PARIS=ZoneInfo('Europe/Paris');COMPTE='dunkelakte5';HEURE=(18,30)
EP=os.environ['EPISODE'];TR=os.environ['TRAVAIL'];V=sys.argv[1];D=json.load(open(f'{RAC}/episodes/{EP}.json',encoding='utf-8'));FE=RAC+'/etat.json';ET=json.load(open(FE,encoding='utf-8'));essai=D.get('test',True) is not False
fiche=next((v for v in ET['videos'] if v['episode']==EP),None)
if not essai:
    if not fiche:sys.exit("Pas sur YouTube : rien n'est programmé sur TikTok")
    if fiche.get('tiktok'):print('Déjà programmé sur TikTok');sys.exit()
def requete(url,donnees,ent):
    r=urllib.request.Request(url,data=donnees,method='POST',headers={'Authorization':'Bearer '+os.environ['BUFFER_API_KEY'].strip(),'User-Agent':'poster-buffer/1.0',**ent})
    try:
        with urllib.request.urlopen(r,timeout=600) as rep:return json.load(rep)
    except urllib.error.HTTPError as e:sys.exit(f"Buffer a refusé ({e.code}) : {e.read().decode('utf-8','replace')[:300]}")
def gql(q,v=None):
    r=requete('https://api.buffer.com',json.dumps({'query':q,'variables':v or {}}).encode(),{'Content-Type':'application/json'})
    if r.get('errors'):sys.exit('Erreur Buffer : '+json.dumps(r['errors'],ensure_ascii=False)[:500])
    return r['data']
heure=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(PARIS)
duree=json.load(open(TR+'/controle.json',encoding='utf-8'))['duree'];assert duree>60,f"vidéo de {duree} s : il faut plus d'une minute"
texte=D.get('tiktok') or ' '.join(m for m in D['titre'].split() if m.lower()!='#shorts')+' #foundfootage #creature #pourtoi'
org=gql('query{ account { organizations { id } } }')['account']['organizations'][0]['id']
c={x['name']:x for x in gql('query($i: ChannelsInput!){ channels(input:$i){ id name isDisconnected } }',{'i':{'organizationId':org}})['channels']}[COMPTE];assert not c['isDisconnected'],'compte TikTok déconnecté dans Buffer'
now=dt.datetime.now(PARIS);quand=now.replace(hour=HEURE[0],minute=HEURE[1],second=0,microsecond=0)
if quand<now+dt.timedelta(minutes=12):quand=now+dt.timedelta(minutes=15)
if quand.hour>=23 or quand.date()!=now.date():quand=(now+dt.timedelta(days=1)).replace(hour=12,minute=0,second=0,microsecond=0)      # trop tard ce soir : demain midi
deb=quand.replace(hour=0,minute=0).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
P=[e['node'] for e in gql('query($i: PostsInput!){ posts(input:$i, first:50){ edges { node { id status dueAt } } } }',{'i':{'organizationId':org,'filter':{'channelIds':[c['id']],'status':['scheduled','sending','sent'],'dueAt':{'start':deb}}}})['posts']['edges']]
if any(p['dueAt'] and heure(p['dueAt']).date()==quand.date() for p in P):
    print('Déjà un TikTok ce jour-là')
    if not essai and not D.get('tiktok_en_plus'):sys.exit("Rien n'est programmé sur TikTok : il y a déjà une vidéo ce jour-là")
L=TR+'/tiktok.mp4';deb_=f'{min(10.,85*8/duree):.2f}M'      # Buffer : 100 Mo au maximum
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',V,'-c:v','libx264','-preset','medium','-b:v',deb_,'-maxrate','14M','-bufsize','14M','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',L],check=True)
t=os.path.getsize(L);assert t<=100_000_000,f'vidéo de {t/1e6:.0f} Mo, trop lourde'
b=lambda s:base64.b64encode(s.encode()).decode();x=open(L,'rb').read()
m=requete('https://uploads.buffer.com/uploads',x,{'Tus-Resumable':'1.0.0','Content-Type':'application/offset+octet-stream','Upload-Length':str(t),'Upload-Metadata':f"filename {b(EP+'.mp4')},organizationId {b(org)}"});assert m.get('id'),'envoi du fichier raté'
print(f"Fichier reçu par Buffer ({t/1e6:.0f} Mo), compte {COMPTE}, {quand:%d/%m/%Y %H:%M}, texte : {texte}")
if essai:print("ESSAI TIKTOK OK : rien n'est programmé");sys.exit()
r=gql('mutation($i: CreatePostInput!){ createPost(input:$i){ __typename ... on PostActionSuccess { post { id status dueAt } } ... on MutationError { message } } }',{'i':{'text':texte,'channelId':c['id'],'schedulingType':'automatic','mode':'customScheduled','dueAt':quand.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'),'assets':[{'video':{'id':m['id']}}],'metadata':{'tiktok':{'isAiGenerated':True}}}})['createPost']
if 'post' not in r:sys.exit('Buffer a refusé le post : '+r.get('message',r['__typename']))
fiche['tiktok']=dict(compte=COMPTE,post=r['post']['id'],quand=quand.isoformat(timespec='minutes'));json.dump(ET,open(FE,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('PROGRAMMÉ SUR TIKTOK :',COMPTE,f'{quand:%d/%m/%Y %H:%M}')
