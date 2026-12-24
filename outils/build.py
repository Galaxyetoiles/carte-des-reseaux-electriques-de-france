import csv,json,sys,collections,math,re
csv.field_size_limit(10**9);d,out=sys.argv[1:3]
def rd(f):return list(csv.DictReader(open(d+'/'+f),quotechar="'"))
def simp(P,t):
    keep={0,len(P)-1};st=[(0,len(P)-1)]
    while st:
        a,b=st.pop();m=0;k=None
        ax,ay=P[a];bx,by=P[b];c=math.cos(math.radians(ay));dx=(bx-ax)*c;dy=by-ay;L=math.hypot(dx,dy)
        for i in range(a+1,b):
            px=(P[i][0]-ax)*c;py=P[i][1]-ay
            q=abs(px*dy-py*dx)/L if L else math.hypot(px,py)
            if q>m:m,k=q,i
        if m>t:keep.add(k);st+=[(a,k),(k,b)]
    return [P[i] for i in sorted(keep)]
def geom(s,t=.0015):
    P=[tuple(map(float,p.split())) for p in re.search(r'\(+([^)]*)\)',s)[1].split(',')]
    return [[round(x,4),round(y,4)] for x,y in simp(P,t)]
rows=[]
def lines(s,sel):
    B={b['bus_id']:b for b in rd(s+'/buses.csv')};used={}
    for l in rd(s+'/lines.csv'):
        v={'220':'225','380':'400'}.get(l['voltage'],l['voltage'])
        a,b=B[l['bus0']],B[l['bus1']];c={a['country'],b['country']}
        if 'FR' not in c or v not in sel or l['under_construction']=='t':continue
        rows.append(dict(t='l',v=v,n=int(float(l['circuits'])),km=round(float(l['length'])/1000,1),u=int(l['underground']=='t'),x=''.join(c-{'FR'}),g=geom(l['geometry'])))
        for q in(a,b):
            if q['country']=='FR':used[q['bus_id']]=(v,q)
    st={}
    for v,q in used.values():
        k=q['bus_id'].rsplit('-',1)[0]
        if k not in st or int(v)>int(st[k][0]):st[k]=(v,q)
    for v,q in st.values():rows.append(dict(t='s',v=v,g=[round(float(q['x']),4),round(float(q['y']),4)]))
    return B
B=lines('osm',{'400','225'});lines('gb',{'150'})
for l in rd('osm/links.csv'):
    P=geom(l['geometry']);c={B.get(l[k],{}).get('country') for k in('bus0','bus1')}
    if 'FR' in c or any(6<p[0]<7.3 and 44.8<p[1]<45.6 for p in P):
        print('DC',l['link_id'],c,l['p_nom'],l['length'],P[0],P[-1],l['under_construction'])
        rows.append(dict(t='d',id=l['link_id'],v=l['voltage'],mw=int(float(l['p_nom'])),km=round(float(l['length'])/1000),g=P))
N=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open(d+'/pp.csv')):
    if r['Country']=='France' and r['Fueltype']=='Nuclear':print('NUC',r['Name'],r['Capacity'],r['DateIn'],r['DateOut'],r['lat'],r['lon'])
R=collections.defaultdict(lambda:collections.Counter());D=collections.Counter()
for r in json.load(open(d+'/longueurs.json')):
    if r['annee']!='2025':continue
    v,k=r['niveau_tension_kv'],r['longueur_circuit_km'] or 0
    R[r['nom_region']][v]+=k;R['France'][v]+=k
    if v in('45','63','90'):D[str(r['insee_departement']).zfill(2)]+=k
for a,b in R.items():rows.append(dict(t='r',name=a,km={k:round(x) for k,x in b.items()}))
for f in json.load(open(d+'/dep.geojson'))['features']:
    c=f['properties']['code'];rows.append(dict(t='p',c=c,name=f['properties']['nom'],km=round(D[c]) if c in D else None,geo=f['geometry']))
print('dep sans', [r['c'] for r in rows if r['t']=='p' and r['km'] is None])
for f in json.load(open(d+'/regions.geojson'))['features']:rows.append(dict(t='R',name=f['properties']['nom'],geo=f['geometry']))
W=json.load(open(d+'/npm/package/countries-50m.json'));sc,tr=W['transform']['scale'],W['transform']['translate'];A=[]
for a in W['arcs']:
    x=y=0;o=[]
    for p in a:x+=p[0];y+=p[1];o.append([round(x*sc[0]+tr[0],3),round(y*sc[1]+tr[1],3)])
    A.append(o)
def ring(r):
    o=[]
    for i in r:
        s=A[i] if i>=0 else A[~i][::-1];o+=s[1:] if o else s
    return o
for g in W['objects']['countries']['geometries']:
    n=g['properties']['name']
    if n in('Spain','Italy','Switzerland','Germany','Belgium','Luxembourg','Netherlands','United Kingdom','Andorra','Austria','Portugal','Ireland','Monaco'):
        polys=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]
        ps=[[ring(r) for r in p] for p in polys]
        ps=[p for p in ps if any(-14<q[0]<20 and 36<q[1]<60 for q in p[0])]
        rows.append(dict(t='c',name=n,geo=dict(type='MultiPolygon',coordinates=ps)))
open(out,'w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in rows)+'\n]\n')
print(collections.Counter(r['t'] for r in rows),collections.Counter((r['v'],r['u']) for r in rows if r['t']=='l'),collections.Counter(r['x'] for r in rows if r['t']=='l'))
print({k:dict(v) for k,v in R.items()}['France'])
