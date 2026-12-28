# The quarter's buildings as the survey has them: footprint, storeys, height, period, shops, street names. Read by geo_build.py and geo_build_hd.py.
import sys,time,pickle; from geo_lib import *
from scipy.ndimage import map_coordinates; from collections import Counter,defaultdict
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../'); Z=pickle.load(open(O+'Geo/zones.pkl','rb')); D=np.load(O+'Geo/dem.npz'); D0=D['D0']; t0=time.time()
rd=lambda x,y:map_coordinates(D0,[(np.asarray(y)-Y0)/.5,(np.asarray(x)-X0)/.5],order=1,mode='nearest'); g1=lambda c:float(rd(c[0:1],c[1:2])[0])+.14
pub=fix=Z['road'].union(Z['side']).union(Z['mix']).union(Z['green']); pubb=pub.buffer(.9); shapely.prepare(pubb)
P=[]
for f in J('volumesbatisparis'):
    g=geo(f); q=f['properties']; s=q['l_plan_h']
    if g is None: continue
    n=(int(s.split('+')[1]) if '+' in s else 0) if s else -1
    for p in polys(g.simplify(.12)):
        if p.area>6: P.append([shapely.geometry.polygon.orient(p,1.),n,q['n_sq_pf']])
ign=[(geo(f),f['properties']['hauteur']) for f in J('ign_bat') if f['properties']['hauteur']]; it=STRtree([g for g,_ in ign]); T=Tr=STRtree([p[0] for p in P]); mx=Counter()
for q in P: # no storey count in the register: take the height IGN measured
    if q[1]<0: b=max(((ign[i][0].intersection(q[0]).area,ign[i][1]) for i in it.query(q[0])),default=(0,4)); q[1]=int(min(9,max(0,round((b[1]-4.2)/3.05))))
for p,n,k in P: mx[k]=max(mx[k],n)
def style(k,n,c):
    r=h01(k); near=c[1]>210 and c[0]>60 or c[1]>330
    if n>=8: return 'moderne'
    if n<=3: return 'faubourg'
    return 'faubourg' if r<(.62 if near else .3) else 'moderne' if r>.965 else 'haussmann'
H=[]
for p,n,k in P:
    c=np.array(p.centroid.coords[0]); st=style(k,mx[k],c); gf={'haussmann':4.3,'faubourg':3.7,'moderne':3.8}[st]; fh={'haussmann':3.15,'faubourg':2.95,'moderne':2.85}[st]
    ms=st=='haussmann' and n>=4; nf=n-1 if ms else n; he=gf+fh*nf
    if n==mx[k] and n>=3:
        q=it.query(p); b=max(((ign[i][0].intersection(p).area,ign[i][1]) for i in q),default=(0,0))
        if b[0]>p.area*.4: s=np.clip(b[1]/he,.9,1.13); fh*=s; gf*=min(s,1.05); he=gf+fh*nf
    if n==0: he=3.4+h01(k,1)*.8
    H.append(dict(p=p,n=n,k=k,st=st,gf=gf,fh=fh,ms=ms,nf=nf,he=he,z=g1(c),tone=int(h01(k,7)*3)))
for h in H: h['z']=float(np.median([g1(np.array(c)) for c in h['p'].exterior.coords]))
osm=[e for e in json.load(open(R+'osm.json'))['elements'] if e.get('tags')]
LAB=['BOULANGERIE','CAFE','BRASSERIE','RESTAURANT','PHARMACIE','TABAC','COIFFEUR','LIBRAIRIE','FLEURISTE','OPTICIEN','MODE','ALIMENTATION','BANQUE','HOTEL','CAVISTE','SKATE SHOP']
MAP=dict(bakery=0,pastry=0,cafe=1,bar=1,pub=2,restaurant=3,fast_food=3,pharmacy=4,tobacco=5,hairdresser=6,beauty=6,books=7,stationery=7,florist=8,optician=9,clothes=10,shoes=10,fashion_accessories=10,supermarket=11,convenience=11,greengrocer=11,bank=12,hotel=13,wine=14,alcohol=14)
sh=[]
for e in osm:
    t=e['tags']; v=t.get('shop') or t.get('amenity') or t.get('tourism')
    if not v or not(t.get('shop') or v in MAP): continue
    c=(e['lon'],e['lat']) if 'lat' in e else ((e['bounds']['minlon']+e['bounds']['maxlon'])/2,(e['bounds']['minlat']+e['bounds']['maxlat'])/2) if 'bounds' in e else None
    if c: sh.append((np.array(m(c)),15 if t.get('sport')=='skateboard' or t.get('name')=='Nozbone' else MAP.get(v,10 if t.get('shop') else 3)))
sc=np.array([s[0] for s in sh]); print('shops',len(sh)); names=[(geo(f),f['properties']['typo_min'],f['properties']['arrdt'][0]) for f in J('denominations-emprises-voies-actuelles')]
NM=sorted({(n,a) for _,n,a in names}); json.dump(NM,open(O+'Geo/names.json','w'),ensure_ascii=False)
WM={'haussmann':['pierre_a','pierre_b','pierre_c'],'faubourg':['enduit_a','enduit_b','enduit_c'],'moderne':['beton','enduit_a','beton']}
