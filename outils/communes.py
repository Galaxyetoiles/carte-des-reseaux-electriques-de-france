"""Écrit communes.json : [nom, département, population, longitude, latitude], de la plus à la moins peuplée.
Position : bourg selon GeoNames si la commune y figure, sinon centre du territoire communal."""
import json,sys,math,unicodedata,re,collections
d,out=sys.argv[1:3]
def norm(s):
    s=unicodedata.normalize('NFD',s.replace('œ','oe').replace('Œ','oe')).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+',' ',s).strip()
def centre(G):
    best=(0,0,0)
    for p in ([G['coordinates']] if G['type']=='Polygon' else G['coordinates']):
        r=p[0];x0,y0=r[0];A=X=Y=0
        for (a,b),(c,e) in zip(r,r[1:]):
            a-=x0;c-=x0;b-=y0;e-=y0;k=a*e-c*b;A+=k;X+=(a+c)*k;Y+=(b+e)*k
        if A and abs(A)>best[0]:best=(abs(A),x0+X/(3*A),y0+Y/(3*A))
    return best[1:]
def dedans(x,y,G):
    for p in ([G['coordinates']] if G['type']=='Polygon' else G['coordinates']):
        r=p[0];ok=False
        for (a,b),(c,e) in zip(r,r[1:]):
            if (b>y)!=(e>y) and x<(c-a)*(y-b)/(e-b)+a:ok=not ok
        if ok:return True
    return False
def geonames(path):
    b=open(path,'rb').read();i=0
    def var():
        nonlocal i
        v=s=0
        while True:
            c=b[i];i+=1;v|=(c&127)<<s;s+=7
            if c<128:return v
    z=lambda v:(v>>1)^-(v&1)
    lon=lat=0
    while i<len(b):
        n=var();end=i+n;f={}
        while i<end:
            t=var();k,w=t>>3,t&7
            if w==0:
                v=var()
                if k==10:lon+=z(v)
                elif k==11:lat+=z(v)
            else:
                m=var();f[k]=b[i:i+m];i+=m
        if f.get(3)==b'FR':yield f[2].decode(),lon/1e5,lat/1e5
C=json.load(open(d+'/decoupage/communes.json'))
Z={f['properties']['code']:f['geometry'] for f in json.load(open(d+'/communes.geojson'))['features'] if f['geometry']}
P={k:centre(g) for k,g in Z.items()}
G=collections.defaultdict(list)
for n,x,y in geonames(d+'/cities.pbf'):G[norm(n)].append((x,y))
# Communes rétablies ou créées, absentes du fond : on part d'une commune déléguée,
# sinon du centre de la commune dont elles sont issues.
issues={'14666':'14712','85165':'85084','85212':'85084','15031':'15141','15035':'15141','15047':'15141','15171':'15141'}
pos={};rows=[];src=collections.Counter();loin=[]
for c in C:
    k=c['code']
    if c['type']!='commune-actuelle' or k[:2] in('97','98'):continue
    p=P.get(k);how='centre'
    if not p:
        p=next((P[x['code']] for x in C if x.get('chefLieu')==k and x['code'] in P),None) or P.get(issues.get(k));how='approché'
    if not p:print('SANS POSITION',k,c['nom']);continue
    # Le point GeoNames doit tomber dans la commune (ou à moins de 25 km si son contour manque).
    q=[(math.hypot((x-p[0])*math.cos(math.radians(p[1])),y-p[1])*111,x,y) for x,y in G[norm(c['nom'])]]
    q=min((e for e in q if e[0]<25 and (k not in Z or dedans(e[1],e[2],Z[k]))),default=None)
    if q:
        p=q[1:];how='GeoNames'
        if q[0]>8:loin.append((c['nom'],round(q[0])))
    if how=='approché':print('approché',k,c['nom'])
    pos[k]=[round(p[0],4),round(p[1],4)]
    src[how]+=1;rows.append([k,c['nom'],c['departement'],c['population'],round(p[0],3),round(p[1],3)])
# Anciennes communes et arrondissements : position de la commune actuelle (utilisé par centrales.py).
for c in C:
    k=c.get('chefLieu') or c.get('commune')
    if c['code'] not in pos and k in pos:pos[c['code']]=pos[k]
json.dump(pos,open(d+'/positions.json','w'))
rows.sort(key=lambda r:-r[3])
json.dump([r.pop(0) for r in rows],open(d+'/codes.json','w'))
open(out,'w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in rows)+'\n]\n')
print(len(rows),dict(src),'écarts > 8 km :',loin)
