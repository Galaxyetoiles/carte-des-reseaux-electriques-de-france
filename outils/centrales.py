"""Écrit centrales.json : installations de production et de stockage d'au moins 1 MW, une centrale par ligne.
Champs : n nom, f filière, t technologie, mw, gwh injectés sur 12 mois (null si non communiqué), e état,
d mise en service, c commune, dep, kv, g position (centre de la commune si x=0), u groupes [nom, mw, gwh, état, date]."""
import json,sys,re,csv,math,collections
csv.field_size_limit(10**9)
d,out=sys.argv[1:3]
R=json.load(open(d+'/registre.json'));pos=json.load(open(d+'/positions.json'))
petits={'de','du','des','la','le','les','sur','sous','en','et','au','aux','à','a','lès'}
def titre(s):
    s=re.sub(r'\bSTE?(?=[- ])',lambda m:'SAINTE' if m[0]=='STE' else 'SAINT',s).replace(' - ','-')
    s=re.sub(r"\b([LD]) ",r"\1'",s.strip())
    w=[x if i and x in petits else re.sub(r"(^|[-'(])(\w)",lambda m:m[1]+m[2].upper(),x) for i,x in enumerate(s.lower().split())]
    return re.sub(r"-(De|Du|Des|La|Le|Les|Sur|Sous|En|Et|Au|Aux)-",lambda m:m[0].lower(),re.sub(r"\b([LD])'",lambda m:m[1].lower()+"'",' '.join(w)))
def nom(r):
    """Renvoie (nom de la centrale, nom du groupe)."""
    s=(r['nominstallation'] or '').strip()
    if not s or s.lower() in('confidentiel','privé','prive','nc'):return None,None
    if r['gestionnaire']!='RTE':return (titre(s) if s.isupper() else s),None
    m=re.match(r"^.{4,8}? ?- ?(?:(GROUPE|ADP) (\S+) DE LA )?(?:CENTRALE|FERME) \w+ (?:DE |DU |D')?(.+?)(?:-\d)?$",s)
    if not m:return titre(re.sub(r'^.*?STOCKAGE N0 0?(\d+) DE (.+?)(-\d)?$',r'\2 \1',re.sub(r'^\S{4,8} ?- ?','',s))),None
    b=re.sub(r"^(.+?) ?\((LE|LA|LES|L ?'?)\)(.*)$",lambda k:(k[2].strip(" '")+("'" if k[2][0]=='L' and len(k[2].strip(" '"))==1 else ' ')+k[1]+k[3]),m[3])
    b=re.sub(r'\s*\((?:TG|TV|G|T)?\s*\d+\)$','',b)
    b=re.sub(r'^DE ','',b)
    b=re.sub(r'^(LES |LA )?PHOTO\w+ (DE |DU |DES )?','',b)
    return titre(b),(m[2].lstrip('0') if m[1] else None)
EIC={}
for p in csv.DictReader(open(d+'/pp.csv')):
    if p['Country']=='France' and p['lat']:
        for e in re.findall(r"'([^']+)'",p['EIC']):EIC[e]=[float(p['lon']),float(p['lat'])]
G=collections.OrderedDict();no=collections.Counter()
for r in sorted(R,key=lambda r:-r['puismaxinstallee']):
    if str(r['codedepartement'] or '').startswith(('97','98')):no['outre-mer']+=1;continue
    if not r['regime']:no['agrégats de moins de 36 kW']+=1;continue
    p=pos.get(r['codeinseecommune'])
    if not p:no['commune inconnue']+=1;continue
    n,u=nom(r);k=(n,r['codeinseecommune'],r['filiere']) if u else id(r)
    G.setdefault(k,[]).append((r,n,u,p))
def valeurs(r):
    e=r['energieannuelleglissanteinjectee']
    # EDF-SEI (Corse) publie 0 partout : ce n'est pas une mesure.
    e=None if e is None or r['gestionnaire']=='EDF-SEI' and not e else round(e/1e6,2)
    j=r['datemiseenservice_date']
    # 1990-05-01 et 1997-10-09 sont des dates par défaut du registre.
    j=None if j in('1990-05-01','1997-10-09') else j
    return round(r['puismaxinstallee']/1e3,1),e,'r' if r['regime']=='En retrait provisoire' else 'x' if e is None else 'p' if e>0 else 's',j
rows=[]
for L in G.values():
    r,n,_,p=L[0];U=[(u,*valeurs(q)) for q,_,u,_ in L];E=[u[2] for u in U if u[2] is not None];S=[u[3] for u in U]
    e=next(s for s in 'psxr' if s in S);x=0;q=EIC.get(r['codeeicresourceobject'])
    if q and math.hypot((q[0]-p[0])*.7,q[1]-p[1])*111<20:p=[round(v,4) for v in q];x=1
    t=[v for v in(r['technologie'],r['combustible']) if v and v!='Autre']
    o=dict(n=n,f=r['filiere'],t=t,mw=round(sum(u[1] for u in U),1),gwh=round(sum(E),2) if E else None,e=e,d=min((u[4] for u in U if u[4]),default=None),c=r['commune'],dep=r['codedepartement'],kv=r['tensionraccordement'],g=p,x=x)
    if len(U)>1:o['u']=sorted(U,key=lambda u:(len(u[0]),u[0]))
    rows.append(o)
rows.sort(key=lambda o:-o['mw'])
open(out,'w').write('[\n'+',\n'.join(json.dumps(o,ensure_ascii=False,separators=(',',':')) for o in rows)+'\n]\n')
print(len(rows),'centrales ; écartées :',dict(no))
T=collections.defaultdict(lambda:[0,0,0])
for o in rows:t=T[o['f']];t[0]+=1;t[1]+=o['mw']/1e3;t[2]+=(o['gwh'] or 0)/1e3
print({k:[v[0],round(v[1],1),round(v[2],1)] for k,v in T.items()});print(collections.Counter((o['e']) for o in rows),sum(o['x'] for o in rows))
