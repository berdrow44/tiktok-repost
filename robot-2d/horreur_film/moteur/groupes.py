# groupes.py : range les plans par decor (un Blender = un seul monde), puis equilibre le nombre de vues. Une ligne par lot, le plus long d'abord.
import sys,ast,collections
H=sys.argv[1]; sys.path[:0]=['.',H]; import plano,turbo,camera as CM
src=ast.parse(open(H+'/mundo.py',encoding='utf-8').read()); corps={}
for n in src.body:
    if isinstance(n,ast.FunctionDef): corps[n.name]='D'+ast.dump(ast.Module(n.body,[]))
    elif isinstance(n,ast.Assign):
        for t in n.targets:
            for x in (t.elts if isinstance(t,ast.Tuple) else [t]):
                if isinstance(x,ast.Name): corps[x.name if hasattr(x,'name') else x.id]='A'+ast.dump(n.value)
monde=collections.defaultdict(list)
for c in plano.CLIPES: monde[getattr(plano.CLIPES[c],'get')('monde') or corps.get(c,'seul '+c)].append((len(turbo.cles(plano,CM,c)),c))
G=[sorted(v,reverse=True) for v in monde.values()]; poids=lambda g:sum(n for n,_ in g)
while len(G)<3 or max(map(poids,G))>1.6*sum(map(poids,G))/3:
    g=max((g for g in G if len(g)>1),key=poids,default=None)
    if not g or poids(g)<16: break
    G.remove(g); a,b=[],[]
    for x in g: (a if poids(a)<=poids(b) else b).append(x)
    G+=[a,b]
for g in sorted(G,key=poids,reverse=True): print('+'.join(c for _,c in g),flush=True)
