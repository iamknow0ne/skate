# Streets, kerbs, steps, canal, crossings and street furniture, from the City of Paris street survey.
import sys,time; from geo_lib import *
from scipy.interpolate import griddata; from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates; from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
B=Bag(); t0=time.time(); V='plan-de-voirie-'; AREA=box(X0,Y0,X1,Y1)
def U(n,buf=0): return unary_union([g for g in (geo(f) for f in J(n)) if g is not None]).buffer(buf)
def fix(g): return unary_union(polys(g.buffer(0)))
vol=[(geo(f),f['properties']) for f in J('volumesbatisparis')]; built=unary_union([g for g,_ in vol if g is not None])
road,side,mix,isl,tp,esc,green,water,priv=[fix(U(V+n)) for n in ('chaussees','trottoirs-emprises','aires-mixtes-vehicules-et-pietons','ilots-directionnels','terre-pleins','voies-en-escalier','emprises-espaces-verts','voies-deau','emprises-ilots-prives')]
metro=[geo(f) for f in J(V+'acces-pietons-metro-et-parkings')]; metro=[p for g in metro for p in polys(g) if p.area>3]; metroU=unary_union(metro)
cross=[g for g in (geo(f) for f in J(V+'passages-pietons')) if g is not None]; crossU=unary_union(cross); porte=U(V+'portes-cocheres')
side=fix(side.union(tp).difference(road)); isl=fix(isl); plaza=max((p for p in polys(side) if p.contains(Point(20,-5))),key=lambda p:p.area); print('plaza',plaza.area,time.time()-t0)
# ---- rasters
G=.5; nx,ny=int((X1-X0)/G)+1,int((Y1-Y0)/G)+1
def ras(g,s=G):
    im=Image.new('L',(int((X1-X0)/s)+1,int((Y1-Y0)/s)+1),0); d=ImageDraw.Draw(im)
    for p in polys(g):
        d.polygon([((x-X0)/s,(y-Y0)/s) for x,y in p.exterior.coords],fill=1)
        for h in p.interiors: d.polygon([((x-X0)/s,(y-Y0)/s) for x,y in h.coords],fill=0)
    return np.asarray(im)>0
g2=.25; drop=distance_transform_edt(~(ras(crossU.buffer(.4),g2)|ras(porte.intersection(road.buffer(3)).buffer(.2),g2)))*g2
def smp(a,s,x,y,o=1): return map_coordinates(a,[(np.asarray(y)-Y0)/s,(np.asarray(x)-X0)/s],order=o,mode='nearest')
KERB=.14
def rise(x,y): t=np.clip(smp(drop,g2,x,y)/1.6,0,1); return .018+(KERB-.018)*t*t*(3-2*t)
pt=[(*m(f['geometry']['coordinates']),f['properties']['altitude_en_metre']) for f in J(V+'points-de-nivellement-etiquettes') if f['properties']['altitude_en_metre']]; pt=np.unique(np.round(np.array(pt),2),axis=0)
P=shapely.points(pt[:,:2]); onr=shapely.contains(road.buffer(-.05),P)|shapely.contains(mix,P); ons=shapely.contains(side.buffer(-.05),P)&~shapely.contains(unary_union([esc,metroU]).buffer(.6),P); k=onr|ons; pt=pt[k]; onr=onr[k]; ons=ons[k]&~onr
pt[ons,2]-=rise(pt[ons,0],pt[ons,1])
# terrace: six 15 cm steps along the north-east side of the square
nw,eo,wo,so=np.array([-36.4,84.2]),np.array([6.5,44.4]),np.array([-46.3,70.6]),np.array([-7.2,31.4]); ti=Polygon([(-36.3,80.8),(4.4,44.2),(-7.2,31.4),(-46.3,70.6)])
band=Polygon([nw+(0,1.2),eo+(1.2,0),so+(.6,-.6),wo+(-.6,.6)]); inT=shapely.contains(ti.buffer(.05),shapely.points(pt[:,:2])); inB=shapely.contains(band,shapely.points(pt[:,:2]))&~inT
tr=cKDTree(pt[:,:2]); _,ii=tr.query(pt[:,:2],k=13); med=np.median(pt[ii,2],axis=1); ok=np.abs(pt[:,2]-med)<.3; ok&=~(np.hypot(pt[:,0],pt[:,1])<11.5)
gx,gy=np.meshgrid(X0+np.arange(nx)*G,Y0+np.arange(ny)*G)
def field(sel,sg):
    q=pt[sel]; z=griddata(q[:,:2],q[:,2],(gx,gy),'linear'); zn=griddata(q[:,:2],q[:,2],(gx,gy),'nearest'); z=np.where(np.isnan(z),gaussian_filter(zn,20),z); return gaussian_filter(z,sg)
D0=field(ok&~inT&~inB,3.); D1=field(ok&inT&(pt[:,2]>37.05)|ok&~inT&~inB&(np.hypot(pt[:,0]+20,pt[:,1]-55)<70)&(pt[:,2]>36.7)&~shapely.contains(road.buffer(3),shapely.points(pt[:,:2])),3.) ; Z0=float(D0[int(-Y0/G),int(-X0/G)]); D0-=Z0; D1-=Z0; print('datum',Z0,D0.min(),D0.max(),time.time()-t0)
ntop=lambda x,y:(37.40-KERB)-Z0+0*x
rd=lambda x,y:smp(D0,G,x,y); sd=lambda x,y:rd(x,y)+rise(x,y); shapely.prepare(ti)
def slope_in(x,y):
    # inside the terrace the paving eases from the plaza's own slope up to the top step
    d=shapely.distance(shapely.points(x,y),LineString([(-36.3,80.8),(4.4,44.2)])); t=np.clip(d/16.,0,1); t=t*t*(3-2*t); top=37.33-Z0+(np.asarray(x)+36)*.0022; return np.maximum(sd(x,y),top*(1-t)+t*sd(x,y))
# ---- surfaces
gut=fix(road.intersection(side.union(isl).buffer(.32))).difference(crossU); kb=fix(side.buffer(-.0).difference(side.buffer(-.22)).intersection(road.buffer(.35)))
trees=[(geo(f),f['properties']) for f in J('les-arbres')]; trees=[(p,q) for p,q in trees if AREA.contains(p)]
sq=[]
for p,q in trees:
    if side.contains(p) and not kb.intersects(p.buffer(.3)): sq.append(p.buffer(.85,quad_segs=8) if not plaza.contains(p) else box(p.x-.8,p.y-.8,p.x+.8,p.y+.8))
sqU=unary_union(sq).difference(kb).difference(built)
beds=[Polygon(g.coords) if False else None for g in []]
hole=unary_union([metroU,esc,built])
rest=lambda g:fix(g.difference(hole))
B.flat('asphalt',rest(road.difference(gut).difference(water)),rd,6,3); B.flat('paves',rest(gut),rd,6,2)
ringO=Point(0,0).buffer(10.5,48)
pz=plaza.difference(kb).difference(sqU).difference(ringO); B.flat('dalle',rest(pz.difference(ti)),sd,3,1); B.flat('dalle',rest(pz.intersection(ti)),slope_in,2,1)
B.flat('trottoir',rest(side.difference(plaza).difference(kb).difference(sqU)),sd,3,1); B.flat('granit',rest(kb),sd,3,.6)
B.flat('terre',rest(sqU.difference(ti)),lambda x,y:sd(x,y)-.01,3,1); B.flat('terre',rest(sqU.intersection(ti)),lambda x,y:slope_in(x,y)-.01,3,1)
B.flat('paves',rest(mix),sd,4,2)
for p in polys(isl.difference(crossU)): B.prism('granit',p,lambda x,y:rd(x,y)-.3,lambda x,y:rd(x,y)+KERB,'paves')
B.flat('asphalt',isl.intersection(crossU),lambda x,y:rd(x,y)+.02,4,2)
gr=fix(green.difference(built)); paths=fix(gr.difference(gr.buffer(-.01)).buffer(1.)) 
B.flat('stabilise',fix(gr),sd,5,2)
cour=fix(AREA.difference(unary_union([road,side,mix,isl,green,water,built,metroU,esc]).buffer(.02))); near_=fix(cour.intersection(unary_union([side,mix,road]).buffer(1.7))); B.flat('trottoir',near_,sd,3,1); B.flat('cour',fix(cour.difference(near_)),sd,8,4)
B.flat('trottoir',fix(esc.difference(built).difference(metroU).difference(water)),sd,4,2) # the ground carries on under the open stairs
# kerb faces: where pavement meets road
def shared(a,b,d=.12): return lines(a.boundary.intersection(b.buffer(d)))
from shapely.ops import linemerge
sB=[]
for p in polys(side):
    for r in [shapely.geometry.polygon.orient(p,1.).exterior,*shapely.geometry.polygon.orient(p,1.).interiors]:
        g=r.intersection(road.buffer(.15)); g=linemerge(g) if g.geom_type=='MultiLineString' else g
        sB+=[q for q in lines(g) if q.length>.1]
for l in sB:
    l=shapely.segmentize(l,.6); c=np.asarray(l.coords)[:,:2]; B.wall('granit',c,lambda x,y:rd(x,y)-.25,sd); r=rise(c[:,0],c[:,1]); on=r>.09; i=0
    while i<len(c):
        j=i
        while j<len(c) and on[j]: j+=1
        if j-i>4: q=c[i:j]; B.edge(0,np.stack([q[:,0],sd(q[:,0],q[:,1]),q[:,1]],1))
        i=max(j,i+1)
print('kerbs',len(sB),time.time()-t0)
# terrace steps
ang=(eo-nw)/np.linalg.norm(eo-nw); nrm=np.array([-ang[1],ang[0]]); nrm=nrm if nrm@np.array([1,1])>0 else -nrm; w1=(wo-nw)/np.linalg.norm(wo-nw); s1=(so-eo)/np.linalg.norm(so-eo)
A0,A1=np.array([-36.3,80.8]),np.array([4.4,44.2]); top=lambda x,y:37.33-Z0+(np.asarray(x)+36)*.0022
for i in range(6):
    o0,o1=(i)*.52,(i+1)*.52; a=lambda o:(A0+nrm*o-ang*o*.92,A1+nrm*o+ang*o*.92); p0,p1=a(o0); q0,q1=a(o1)
    if i==0: p0,p1=A0,A1
    z=lambda x,y,i=i:top(x,y)-.15*i
    if i==0: continue_=0
    B.prism('gradin',Polygon([p0,p1,q1,q0]),lambda x,y:sd(x,y)-.4,lambda x,y,i=i:top(x,y)-.15*(i+0),None)
    B.edge(0,[(q0[0],float(top(q0[0],0))-.15*i,q0[1]),(q1[0],float(top(q1[0],0))-.15*i,q1[1])])
    for e,w,ln in ((q0,w1,12.),(q1,s1,12.)):
        pin=p0 if e is q0 else p1; f=e+w*ln; g=pin+w*ln
        B.prism('gradin',Polygon([pin,e,f,g]).buffer(0),lambda x,y:sd(x,y)-.4,lambda x,y,i=i:np.minimum(top(x,y)-.15*i,1e9),None)
# monument: ring bench and stepped base
z0=float(sd(np.array([0.]),np.array([-14.]))[0]); C=lambda r,s=64:Point(0,0).buffer(r,s)
B.prism('pierre',C(10.5).difference(C(9.7)),z0-.6,z0+.45); th=np.linspace(0,2*np.pi,97); B.edge(0,np.stack([10.5*np.cos(th),0*th+z0+.45,10.5*np.sin(th)],1))
B.prism('dalle',C(9.7),z0-.5,z0+.12)
for i,(r,h) in enumerate(((7.2,.5),(6.7,.9),(6.2,1.3))): B.prism('pierre',C(r),z0,z0+h)
B.put('monument',0,z0+1.3,0)
# planters with ledges and other low walls on public ground
walls=[g for g in (geo(f) for f in J(V+'murs')) if g is not None and g.length>.05]; pub=unary_union([side,mix,tp]).buffer(-.3)
bx=[(-54.6,34.2),(-48.6,28.7)]
wl=[w for w in walls if plaza.contains(w) and np.hypot(w.centroid.x,w.centroid.y)>12]
if wl:
    pg=[p for p in polys(shapely.polygonize(wl)) ] if False else list(shapely.ops.polygonize(unary_union(wl)))
    pl=polys(unary_union(pg)); print('planters',len(pl),[round(p.area,1) for p in pl])
    for p in pl:
        if not 3<p.area<60: continue
        r=p.minimum_rotated_rectangle; inn=r.buffer(-.32,join_style='mitre'); c=r.centroid; g=float(sd(np.array([c.x]),np.array([c.y]))[0]); h=g+.38
        B.prism('pierre',r.difference(inn),g-.4,h); B.flat('terre',inn,lambda x,y:0*x+h-.07,0,0)
        e=np.asarray(r.exterior.coords); [B.edge(0,[(e[i][0],h,e[i][1]),(e[i+1][0],h,e[i+1][1])]) for i in range(4)]
# fences in the canal gardens
ft=0
for w in walls:
    if green.buffer(1).contains(w) and w.length>1:
        c=np.asarray(shapely.segmentize(w.simplify(.05),1.5).coords)[:,:2]
        for a,b in zip(c[:-1],c[1:]):
            l=np.hypot(*(b-a)); q=(a+b)/2
            if l>.4: B.put('cloture',q[0],float(sd(q[0:1],q[1:2])[0]),q[1],np.degrees(np.arctan2(-(b-a)[1],(b-a)[0])),l/1.5); ft+=1
# ---- canal
wz=[]
for p in polys(water):
    c=p.centroid; z=float(sd(np.array([c.x]),np.array([c.y]))[0]) if False else 35.0-Z0; lv=z-(1.35 if p.area>1500 and c.y>200 else 2.6); wz.append((p,lv)); B.flat('eau',p,lambda x,y:0*x+lv,12,0)
    for r in [shapely.geometry.polygon.orient(p,1.).exterior]: B.wall('pierre',shapely.segmentize(r,3).coords,lv-1,sd,-1)
    cop=fix(p.buffer(.55).difference(p).intersection(unary_union([side,green,gr,mix]).buffer(.3)).difference(esc)); B.prism('pierre',cop,lambda x,y:sd(x,y)-.2,lambda x,y:sd(x,y)+.09,None,None,4)
# footbridges: iron stairs either side and a cambered deck
al=np.array([(*m(f['geometry']['coordinates']),f['properties']['altitude_en_metre']) for f in J(V+'points-de-nivellement-etiquettes') if f['properties']['altitude_en_metre']]); heads=[]
for p in polys(esc):
    r=np.asarray(p.minimum_rotated_rectangle.exterior.coords)[:4]; e=r[1]-r[0]; f=r[2]-r[1]
    if np.hypot(*e)<np.hypot(*f): r=np.roll(r,-1,0); e,f=r[1]-r[0],r[2]-r[1]
    L,wd=np.hypot(*e),np.hypot(*f); a0,a1=(r[0]+r[3])/2,(r[1]+r[2])/2
    if L<4: continue
    if Point(a0).distance(water)<Point(a1).distance(water): a0,a1=a1,a0
    d=(a1-a0)/L; q=al[np.hypot(al[:,0]-a1[0],al[:,1]-a1[1])<4]; q=q[q[:,2]>37.5] if len(q) else q; zt=(q[:,2].max() if len(q) else 40.3)-Z0; zb=float(sd(a0[0:1],a0[1:2])[0]); n=max(3,round((zt-zb)/.165)); run=L/n; sd_=np.array([-d[1],d[0]])
    for i in range(n):
        c=a0+d*run*(i+.5); z=zb+(zt-zb)*(i+1)/n; B.box('fer_vert',(c[0],z-.045,c[1]),d,run+.03,.045,wd-.1); B.box('fer_vert',(*(c-d*run/2)[:1],z-(zt-zb)/n,(c-d*run/2)[1]),d,.012,(zt-zb)/n,wd-.1)
    for s_ in (-1,1):
        o=sd_*s_*(wd/2-.05); A=np.array([a0[0]+o[0],zb,a0[1]+o[1]]); Bb=np.array([a1[0]+o[0],zt,a1[1]+o[1]]); B.edge(1,[A+(0,.98,0),Bb+(0,.98,0)]); B.quad('fer_vert',A-(0,.32,0),Bb-(0,.32,0),Bb+(0,.1,0),A+(0,.1,0),(sd_[0],0,sd_[1])); B.quad('fer_vert',A-(0,.32,0),Bb-(0,.32,0),Bb+(0,.1,0),A+(0,.1,0),(-sd_[0],0,-sd_[1]))
        for i in range(n//2+1): c=A+(Bb-A)*min(1,i*2/n); B.put('barreau',*c,np.degrees(np.arctan2(-d[1],d[0])))
        B.put('maincourante',*((A+Bb)/2+(0,.98,0)),np.degrees(np.arctan2(-d[1],d[0])),np.linalg.norm(Bb-A),1,1); B.inst['maincourante'][-1]=(*B.inst['maincourante'][-1][:3],B.inst['maincourante'][-1][3],np.linalg.norm(Bb-A),np.degrees(np.arctan2(zt-zb,L)),0)
    heads.append((a1,zt,d,wd))
us=set()
for i,(a,z,d,w) in enumerate(heads):
    if i in us: continue
    o=[(np.hypot(*(b[0]-a)),j) for j,b in enumerate(heads) if j!=i and j not in us]
    if not o or min(o)[0]>40: print('single stair head',a,z); continue
    j=min(o)[1]; us|={i,j}; b,zb=heads[j][0],heads[j][1]; L=np.hypot(*(b-a)); dd=(b-a)/L; s_=np.array([-dd[1],dd[0]]); w=min(w,heads[j][3]); n=max(6,int(L/1.2)); h=lambda t:z+(zb-z)*t+.02*L*4*t*(1-t)*.8; print('bridge',L,w,z,zb)
    for q in range(n):
        t0_,t1_=q/n,(q+1)/n; p0,p1=a+dd*L*t0_,a+dd*L*t1_; H0,H1=h(t0_),h(t1_); A3=lambda p,H,k,dy=0:(p[0]+s_[0]*k*w/2,H+dy,p[1]+s_[1]*k*w/2)
        B.quad('bois',A3(p0,H0,-1),A3(p1,H1,-1),A3(p1,H1,1),A3(p0,H0,1),(0,1,0)); B.quad('fer_vert',A3(p0,H0,-1,-.12),A3(p1,H1,-1,-.12),A3(p1,H1,1,-.12),A3(p0,H0,1,-.12),(0,-1,0))
        for k in (-1,1):
            g=.28+.9*(2*t0_-1)**2; g1=.28+.9*(2*t1_-1)**2
            for sg in (1,-1): B.quad('fer_vert',A3(p0,H0,k,-g),A3(p1,H1,k,-g1),A3(p1,H1,k,.06),A3(p0,H0,k,.06),(s_[0]*k*sg,0,s_[1]*k*sg))
            B.edge(1,[A3(p0,H0,k*.98,.98),A3(p1,H1,k*.98,.98)]); mid=(p0+p1)/2; B.put('lattis',*A3(mid,(H0+H1)/2,k*.98),np.degrees(np.arctan2(-dd[1],dd[0])),L/n)
# ---- metro stairs
osm=[e for e in json.load(open(R+'osm.json'))['elements'] if e.get('tags')]; st=[(LineString([m((q['lon'],q['lat'])) for q in e['geometry']]),e['tags']) for e in osm if e['type']=='way' and e['tags'].get('highway')=='steps' and len(e.get('geometry',[]))>1]
for p in metro:
    r=np.asarray(p.minimum_rotated_rectangle.exterior.coords)[:4]; e,f=r[1]-r[0],r[2]-r[1]
    if np.hypot(*e)<np.hypot(*f): r=np.roll(r,-1,0); e,f=r[1]-r[0],r[2]-r[1]
    L,wd=np.hypot(*e),np.hypot(*f); a0,a1=(r[0]+r[3])/2,(r[1]+r[2])/2; near=sorted((l.distance(p.centroid),i) for i,(l,t) in enumerate(st))
    if near and near[0][0]<3:
        l,t=st[near[0][1]]; u=np.array(l.coords[-1])-np.array(l.coords[0]); up=t.get('incline','down' if t.get('step_count') else 'up'); u=u if up!='up' else -u
        if u@(a1-a0)<0: a0,a1=a1,a0
    d=(a1-a0)/L; s_=np.array([-d[1],d[0]]); g=float(np.max((slope_in if ti.contains(p.centroid) else sd)(np.array([a0[0]]),np.array([a0[1]])))); n=min(20,int(L/.3)); run=L/n
    for i in range(n): c=a0+d*run*(i+.5); B.box('granit',(c[0],g-.165*(i+1)-.5,c[1]),d,run,.5,wd)
    bot=g-.165*n-.5; cor=[a0+s_*wd/2,a1+s_*wd/2,a1-s_*wd/2,a0-s_*wd/2]; 
    for q0,q1 in ((cor[0],cor[1]),(cor[1],cor[2]),(cor[2],cor[3])):
        nn=np.array([d[1],0,-d[0]]) if abs((q1-q0)@d)>.1 else np.array([-d[0],0,-d[1]]); mid=(q0+q1)/2; nn=nn if nn@np.array([(a0+a1)[0]/2-mid[0],0,(a0+a1)[1]/2-mid[1]])>0 else -nn
        B.quad('carrelage',(q0[0],bot,q0[1]),(q1[0],bot,q1[1]),(q1[0],g,q1[1]),(q0[0],g,q0[1]),nn); ln=np.hypot(*(q1-q0)); ax=(q1-q0)/ln; o=mid-np.array([nn[0],nn[2]])*.16
        gg=float(sd(o[0:1],o[1:2])[0]); B.box('pierre',(o[0],gg-.5,o[1]),ax,ln+.3,.92,.3); top_=gg+.42; k=max(1,round(ln/1.5)); [B.put('cloture',*( (q0+(q1-q0)*(j+.5)/k)-np.array([nn[0],nn[2]])*.16)[:1],top_,((q0+(q1-q0)*(j+.5)/k)-np.array([nn[0],nn[2]])*.16)[1],np.degrees(np.arctan2(-ax[1],ax[0])),ln/k/1.5,.7) for j in range(k)]
    c=a0-d*.5+s_*(wd/2+.3); B.put('metro',c[0],g,c[1],np.degrees(np.arctan2(-d[1],d[0])))
# ---- paint
for g in cross:
    for p in polys(g.intersection(road)):
        if p.area<3: continue
        r=np.asarray(p.minimum_rotated_rectangle.exterior.coords)[:4]; e,f=r[1]-r[0],r[2]-r[1]; c=np.array(p.centroid.coords[0])
        # stripes run with the traffic: along the axis that does not lead to a kerb
        def reach(v): v=v/np.hypot(*v); return sum(LineString([c,c+v*s*30]).intersection(road).length for s in(-1,1))
        ax=e if reach(e)<reach(f) else f; ot=f if ax is e else e; L=np.hypot(*ax); ax=ax/L; W_=np.hypot(*ot); ot=ot/W_; n=int(L/1.05)
        for i in range(n):
            q=c+ax*(-n*1.05/2+1.05*(i+.5)); s=Polygon([q-ax*.25-ot*W_,q+ax*.25-ot*W_,q+ax*.25+ot*W_,q-ax*.25+ot*W_]).intersection(p); B.flat('peinture',s,lambda x,y:rd(x,y)+.005,6,2)
pis=unary_union([g for g in (geo(f) for f in J(V+'pistes-cyclables-et-couloirs-de-bus')) if g is not None and g.length<4*g.area])
pl=fix(pis.boundary.buffer(.05)).intersection(road.buffer(-.5)).difference(crossU.buffer(.4)); B.flat('peinture',pl,lambda x,y:rd(x,y)+.005,12,4)
# ---- furniture: rebuild objects from their plan outlines
def clusters(n,lev=None):
    L=[geo(f) for f in J(V+'mobiliers-urbains-'+n) if lev is None or f['properties']['lib_level']==lev]; L=[l for l in L if l is not None and l.length>.02]; o=[]
    for p in polys(unary_union([l.buffer(.04) for l in L])):
        r=np.asarray(p.minimum_rotated_rectangle.exterior.coords)[:4]; e,f=r[1]-r[0],r[2]-r[1]
        if np.hypot(*e)<np.hypot(*f): e,f=f,e
        o.append((np.array(p.centroid.coords[0]),np.hypot(*e)-.08,max(0,np.hypot(*f)-.08),np.degrees(np.arctan2(-e[1],e[0])),e/np.hypot(*e)))
    return o
hg=lambda c:float((slope_in if ti.contains(Point(c)) else sd if side.union(green).buffer(.2).contains(Point(c)) else rd)(c[0:1],c[1:2])[0])
SG=side.union(green).buffer(.2); shapely.prepare(SG)
def hg(c): return float((slope_in if ti.contains(Point(c)) else sd if SG.contains(Point(c)) else rd)(c[0:1],c[1:2])[0])
def ok_(c): return X0<c[0]<X1 and Y0<c[1]<Y1
from collections import Counter; Q=Counter(); used=[]
for c,l,w,a,e in clusters('bornes-barrieres-potelets','BORNE'):
    if ok_(c) and l<.6: B.put('potelet',c[0],hg(c),c[1],h01(*c)*360); Q['potelet']+=1
for c,l,w,a,e in clusters('bornes-barrieres-potelets','BARRIERE'):
    if ok_(c) and .5<l<2.6 and w<.5: z=hg(c); B.put('arceau',c[0],z,c[1],a,l); B.edge(1,[(c[0]-e[0]*l/2,z+.78,c[1]-e[1]*l/2),(c[0]+e[0]*l/2,z+.78,c[1]+e[1]*l/2)]); Q['arceau']+=1
    elif ok_(c) and l>=2.6 and w<.5: k=max(1,round(l/1.5)); [B.put('cloture',*(c+e*l*((i+.5)/k-.5))[:1],hg(c),(c+e*l*((i+.5)/k-.5))[1],a,l/k/1.5) for i in range(k)]; Q['barriere']+=1
for c,l,w,a,e in clusters('jardinieres-bancs-corbeilles-de-rue'):
    if not ok_(c): continue
    if 1.7<l<3.2 and .4<w<1.3:
        z=hg(c); B.put('banc',c[0],z,c[1],a); Q['banc']+=1; s=np.array([-e[1],e[0]])
        for k in(-1,1): B.edge(0,[(c[0]-e[0]*1.1+s[0]*k*.42,z+.46,c[1]-e[1]*1.1+s[1]*k*.42),(c[0]+e[0]*1.1+s[0]*k*.42,z+.46,c[1]+e[1]*1.1+s[1]*k*.42)])
    elif .25<l<.9: B.put('corbeille',c[0],hg(c),c[1],h01(*c)*360); Q['corbeille']+=1
for c,l,w,a,e in clusters('abris-voyageurs-points-darrets-bus'):
    if ok_(c) and 2.8<l<7 and w>.8: B.put('abribus',c[0],hg(c),c[1],a); Q['abribus']+=1
for c,l,w,a,e in clusters('kiosques-toilettes-publiques-panneaux-publicita'):
    if not ok_(c): continue
    if 1.<l<2.2 and w/l>.8: B.put('morris',c[0],hg(c),c[1],h01(*c)*360); Q['morris']+=1
    elif 2.2<=l<6 and w>1.3: B.put('kiosque',c[0],hg(c),c[1],a,l/4,1,w/2.4); Q['kiosque']+=1
    elif .9<l<2.2 and w<.6: B.put('panneau',c[0],hg(c),c[1],a); Q['panneau']+=1
sep=[g for g in (geo(f) for f in J(V+'separateurs-franchisssement-stationnement')) if g is not None]
for p in polys(unary_union(sep).difference(crossU)): B.prism('granit',p,lambda x,y:rd(x,y)-.2,lambda x,y:rd(x,y)+.09)
seen=[]
for f in J('eclairage-public'):
    c=np.array(m(f['geometry']['coordinates'])); q=f['properties']; s=(q['support_libelle'] or ''); h=float(q['support_hauteur'] or 0) if q['support_hauteur'] not in(None,'None') else 0
    if not ok_(c) or any(abs(c-o).max()<.4 for o in seen[-60:]): continue
    seen.append(c)
    if q['lib_ouvrag']=='Candélabre':
        if 'AIGUILLE' in s: n,k='mat',1
        elif 'FTE' in s or 'BRZ' in s or 'CANNELE' in s: n,k='lampadaire',1.
        else: n,k='candelabre',1
        if built.contains(Point(c)): continue
        B.put(n,c[0],hg(c),c[1],h01(*c)*360,k,k,k); Q[n]+=1
    else: B.put('console',c[0],hg(c),c[1],0); Q['console']+=1
sg={}
for f in J('signalisation-tricolore'):
    c=np.array(m(f['geometry']['coordinates'])); k=(round(c[0]/1.5),round(c[1]/1.5))
    if ok_(c) and k not in sg and (side.union(isl)).contains(Point(c)): sg[k]=1; B.put('feu',c[0],hg(c),c[1],h01(*c)*360); Q['feu']+=1
for p,q in trees:
    h=float(q['hauteurenm'] or 9); h=min(max(h,4),26); c=np.array([p.x,p.y]); n='platane' if q['genre']=='Platanus' else 'tilleul' if h>7 else 'jeune'
    if built.contains(p): continue
    B.put(n+str(int(h01(p.x,p.y)*3)),p.x,hg(c)-.05,p.y,h01(p.x,p.y,1)*360,h/(15 if n=='platane' else 11 if n=='tilleul' else 6)); Q[n]+=1
print(Q,time.time()-t0)
for f in J('stationnement-sur-voie-publique-emprises'):
    q=f['properties']; g=geo(f)
    if g is None or 'RESIDENTIEL' not in str(q['regpri']).upper() and 'PAYANT' not in str(q['regpri']).upper() and 'LIVRAISON' not in str(q['regpri']).upper(): continue
    for p in polys(g):
        r=np.asarray(p.minimum_rotated_rectangle.exterior.coords)[:4]; e,f_=r[1]-r[0],r[2]-r[1]
        if np.hypot(*e)<np.hypot(*f_): e,f_=f_,e
        L=np.hypot(*e); e=e/L; c=np.array(p.centroid.coords[0]); n=int(L/5.2)
        for i in range(n):
            k=c+e*(i-(n-1)/2)*5.2
            if ok_(k) and h01(*k)<.55 and road.buffer(-.3).contains(Point(k)) and abs(road.distance(Point(k)))<.1: B.put('auto'+str(int(h01(*k,2)*6)),k[0],float(rd(k[0:1],k[1:2])[0]),k[1],np.degrees(np.arctan2(-e[1],e[0])),1 if h01(*k,3)<.5 else -1)
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Geo/out/'); os.makedirs(O,exist_ok=True)
np.savez_compressed(os.path.join(O,'../dem.npz'),D0=D0,Z0=Z0,drop=drop); import pickle; pickle.dump(dict(road=road,side=side,mix=mix,green=green,water=water,built=built,plaza=plaza,porte=porte,Z0=Z0),open(os.path.join(O,'../zones.pkl'),'wb'))
print(B.save(O+'../ground.bin')); B.save_inst(O+'furniture.bytes'); B.save_edges(O+'edges.bytes'); print({k:len(v) for k,v in B.inst.items()},len(B.edges),time.time()-t0)
