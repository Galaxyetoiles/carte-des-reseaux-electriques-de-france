"""Relie chaque commune à ses postes sources. Écrit postes.json [nom, tension, longitude, latitude]
et ajoute à communes.json deux champs : rangs des postes, 1 si le lien est estimé.
Lien constaté : une installation de la commune, raccordée en HTA ou BT, dépend de ce poste (registre national).
Les liens à plus de 30 km du centre du poste sont écartés.
Lien estimé : postes des 5 communes liées les plus proches (moins de 12 km)."""
import json,sys,math,collections,unicodedata,re
from noms import titre,article
d,com,out=sys.argv[1:4]
pos=json.load(open(d+'/positions.json'));codes=json.load(open(d+'/codes.json'));C=json.load(open(com))
P={p['code_poste'].strip():p for p in json.load(open(d+'/postes-rte.json'))}
norm=lambda s:re.sub('[^a-z]','',unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower())
L=collections.defaultdict(collections.Counter)
actuelle={tuple(pos[c]):c for c in codes}
for r in json.load(open(d+'/postes-communes.json')):
    k=r['codeinseecommune']
    if r['tensionraccordement'] in('HTA','BT') and k in pos and 'CLIENT' not in P.get(r['postesource'],{}).get('nom_poste',''):
        L[actuelle.get(tuple(pos[k]),k)][r['postesource']]+=r['n']
L={k:v for k,v in L.items() if k in set(codes)}
# Un lien à plus de 30 km du centre des communes du poste est une erreur de saisie : on l'écarte.
M=collections.defaultdict(list)
for k,v in L.items():
    for p in v:M[p].append(pos[k])
loin=0
for k in list(L):
    for p in list(L[k]):
        X=sorted(a for a,_ in M[p]);Y=sorted(b for _,b in M[p]);x,y=X[len(X)//2],Y[len(Y)//2]
        if math.hypot((pos[k][0]-x)*math.cos(math.radians(y)),pos[k][1]-y)*111>30:del L[k][p];loin+=1
    if not L[k]:del L[k]
print(loin,'liens aberrants écartés')
g=collections.defaultdict(list)
for k in L:x,y=pos[k];g[int(x*7),int(y*10)].append(k)
def estime(k):
    x,y=pos[k];q=sorted((math.hypot((pos[m][0]-x)*math.cos(math.radians(y)),pos[m][1]-y)*111,m) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2) for m in g[int(x*7)+i,int(y*10)+j] if m!=k)
    S=collections.Counter()
    for a,m in q[:5]:
        if a<12:
            for p,v in L[m].items():S[p]+=v/sum(L[m].values())/(a+.5)
    b=S.most_common(2)
    return [p for p,_ in b[:1 if b and b[0][1]>=.75*sum(S.values()) else 2]]
t=ok=0
for k in list(L)[::4]:
    e=estime(k)
    if e:t+=1;ok+=any(p in L[k] for p in e)
print('estimation vérifiée sur',t,'communes connues :',round(100*ok/t),'% justes')
D=[]
for k in codes:
    if k in L:
        n=sum(L[k].values());D.append(([p for p,v in L[k].most_common(6) if v>=.03*n or v==L[k].most_common(1)[0][1]],0))
    else:D.append((estime(k) if k[:2] not in('2A','2B') else [],1))
Z=collections.defaultdict(list)
for k,(ps,e) in zip(codes,D):
    for p in ps:Z[p].append((k,L[k][p] if not e else 0))
nomc=dict(zip(codes,(c[0] for c in C)));rows=[];I={}
for p,v in sorted(Z.items()):
    q=P.get(p,{});brut=re.sub(r' ?/.*| ?\(.*?(BIS|KV).*?\)','',q.get('nom_poste') or p)
    w=[k for k,n in v if n] or [k for k,_ in v];s=norm(re.sub(r'\(.*','',brut))
    m=next((k for k in w if norm(nomc[k])==s),None)
    if m:x,y=pos[m]
    else:
        X=sorted(pos[k][0] for k in w);Y=sorted(pos[k][1] for k in w);x,y=X[len(X)//2],Y[len(Y)//2]
    I[p]=len(rows);rows.append([titre(article(brut)) if q.get('nom_poste') else 'code '+p,q.get('tension'),round(x,3),round(y,3)])
json.dump(I,open(d+'/postes-index.json','w'))
ecrire=lambda f,R:open(f,'w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in R)+'\n]\n')
ecrire(out,rows);ecrire(com,[c[:5]+[[I[p] for p in ps],e] for c,(ps,e) in zip(C,D)])
print(len(rows),'postes ;',sum(not e for _,e in D),'communes constatées,',sum(e and bool(p) for p,e in D),'estimées,',sum(not p for p,_ in D),'sans poste')
