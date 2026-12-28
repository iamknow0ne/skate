# What years of use leave on the ground, for the Mac game: grime, damp, leaves and oil as one colour per vertex of ground.bin (which stays as it is),
# and patched trenches, tar seams, manholes and drains as thin pieces on top. Writes Geo/ground_hd.bin, Geo/sol_hd.bin, Geo/out/sol_hd.bytes.
from geo_lib import *; import pickle,math,shapely.ops; from scipy.ndimage import map_coordinates,distance_transform_edt as edt; from PIL import Image,ImageDraw
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../'); Z=pickle.load(open(O+'Geo/zones.pkl','rb')); D=np.load(O+'Geo/dem.npz')['D0']; S=.25; rs=np.random.RandomState(9)
nx,ny=int((X1-X0)/S)+1,int((Y1-Y0)/S)+1
def read_inst(path):
    b=open(path,'rb').read(); o=4; D_={}
    for _ in range(struct.unpack_from('<i',b)[0]): l=struct.unpack_from('<i',b,o)[0]; nm=b[o+4:o+4+l].decode(); o+=4+l; c=struct.unpack_from('<i',b,o)[0]; D_[nm]=np.frombuffer(b,'<f4',c*7,o+4).reshape(-1,7); o+=4+c*28
    return D_
def ras(g):
    im=Image.new('L',(nx,ny),0); d=ImageDraw.Draw(im)
    for p in polys(g):
        d.polygon([((x-X0)/S,(y-Y0)/S) for x,y in np.asarray(p.exterior.coords)[:,:2]],fill=1); [d.polygon([((x-X0)/S,(y-Y0)/S) for x,y in np.asarray(h.coords)[:,:2]],fill=0) for h in p.interiors]
    return np.asarray(im)>0
smp=lambda a,x,y:map_coordinates(a,[(y-Y0)/S,(x-X0)/S],order=1,mode='nearest'); rd=lambda x,y:(lambda r:r if np.ndim(x) else r[0])(map_coordinates(D,[(np.atleast_1d(y)-Y0)/.5,(np.atleast_1d(x)-X0)/.5],order=1,mode='nearest'))
road=Z['road']; R=ras(road); W=ras(Z['side'].union(Z['mix'])); Bt=ras(Z['built'])
dk=edt(~W)*S; db=edt(~Bt)*S; dr=edt(~R)*S # distance to the pavement, to a wall, to the road
tr=[(geo(f),f['properties']) for f in J('les-arbres')]; tr=np.array([(p.x,p.y,min(max(float(q['hauteurenm'] or 9),4),26)) for p,q in tr if X0<p.x<X1 and Y0<p.y<Y1])
def splat(P,rad): # soft discs, kept at their highest
    o=np.zeros((ny,nx),np.float32)
    for (x,y),r in zip(P,rad):
        k=int(r*2.4/S); i,j=int((x-X0)/S),int((y-Y0)/S); a,b,c,d=max(0,i-k),min(nx,i+k+1),max(0,j-k),min(ny,j+k+1)
        if a>=b or c>=d: continue
        Y,X=np.mgrid[c:d,a:b]; o[c:d,a:b]=np.maximum(o[c:d,a:b],np.exp(-(((X-i)**2+(Y-j)**2)*S*S)/(r*r)))
    return o
leaf=splat(tr[:,:2],tr[:,2]*.30)
# drains every 30 to 45 m along the kerbs, on the road side
B=BagHD(); gr=[]; L_=[]
for p in polys(Z['side']):
    for r in [p.exterior,*p.interiors]:
        g=r.intersection(road.buffer(.15)); g=shapely.ops.linemerge(g) if g.geom_type=='MultiLineString' else g; L_+=[l for l in lines(g) if l.length>6]
shapely.prepare(road)
for l in L_:
    s=rs.uniform(4,20)
    while s<l.length-2:
        a,b=np.array(l.interpolate(s).coords[0])[:2],np.array(l.interpolate(s+.3).coords[0])[:2]; d=(b-a)/max(np.hypot(*(b-a)),1e-6); n=np.array([d[1],-d[0]])
        for k in(1,-1):
            c=a+n*k*.30
            if road.contains(Point(c)) and smp(dk,c[0:1],c[1:2])[0]>.05: gr.append((*c,np.degrees(np.arctan2(-d[1],d[0])))); break
        s+=rs.uniform(30,45)
gr=np.array(gr); [B.put('grille',x,float(rd(x,y)),y,a) for x,y,a in gr]; wet=splat(gr[:,:2],np.full(len(gr),1.5))
pk=unary_union([g for g in(geo(f) for f in J('stationnement-sur-voie-publique-emprises')) if g is not None]); oil=np.minimum(ras(pk)*1.,1)
# ---- patches: rectangles cut along or across the street, a tar seam round each
def axis(c): # direction of the nearest kerb
    l=min(L_,key=lambda q:q.distance(Point(c))); s=l.project(Point(c)); a,b=np.array(l.interpolate(max(0,s-1)).coords[0])[:2],np.array(l.interpolate(min(l.length,s+1)).coords[0])[:2]; v=b-a; return v/max(np.hypot(*v),1e-6)
paint=unary_union([g for g in(geo(f) for f in J('plan-de-voirie-passages-pietons')) if g is not None]).buffer(.3) 
free=road.buffer(-.45).difference(paint); shapely.prepare(free); n=int(road.area/95); pts=np.stack([rs.uniform(X0,X1,n*9),rs.uniform(Y0,Y1,n*9)],1); pts=pts[shapely.contains(free,shapely.points(pts))][:n]; used=[]; np_=ns=0
z3=lambda x,y:rd(x,y)+.0035; z5=lambda x,y:rd(x,y)+.006
for i,c in enumerate(pts):
    d=axis(c); e=np.array([-d[1],d[0]]); t=rs.rand()
    if t<.45: L,w=rs.uniform(3,13),rs.uniform(.5,1.1)
    elif t<.6: L,w=rs.uniform(.5,1.0),rs.uniform(3,9)
    elif t<.78: L,w=rs.uniform(1.2,3.4),rs.uniform(1.,2.4)
    else: # a sealed crack: a wandering ribbon of tar
        P=[c]; a=math.atan2(*(d if rs.rand()<.6 else e)[::-1])
        for _ in range(rs.randint(8,26)): a+=rs.normal(0,.28); P.append(P[-1]+np.array([math.cos(a),math.sin(a)])*rs.uniform(.25,.5))
        q=LineString(P).buffer(rs.uniform(.018,.034),cap_style='round',resolution=2).intersection(free); B.tone=(0,0,0); B.flat('h_goudron',q,z5,6,2); ns+=1; continue
    q=Polygon([c+d*L*a+e*w*b for a,b in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))])
    if any(q.intersects(u) for u in used[-40:]): continue
    used.append(q); g=q.intersection(free)
    if g.area<.4: continue
    B.tone=(int(rs.rand()*255),0,0); B.flat('h_rustine',g,z3,6,2); B.flat('h_goudron',g.buffer(.025,join_style='mitre').difference(g.buffer(-.02,join_style='mitre')).intersection(free),z5,6,2); np_+=1
    if rs.rand()<.25 and min(L,w)>.95: B.put('regard',c[0],float(rd(*c))+.004,c[1],rs.uniform(0,360))
# manholes down the middle of the streets, small covers on the pavements
m_=0
for c in pts[::3]:
    if 2.4<smp(dk,c[0:1],c[1:2])[0]<7: B.put('regard',c[0],float(rd(*c)),c[1],rs.uniform(0,360)); m_+=1
sd=Z['side'].difference(Z['plaza']).buffer(-.5); shapely.prepare(sd); q=np.stack([rs.uniform(X0,X1,9000),rs.uniform(Y0,Y1,9000)],1); q=q[shapely.contains(sd,shapely.points(q))][:420]
KERB=.14
for c in q:
    if smp(dr,c[0:1],c[1:2])[0]>1.9: d=axis(c); B.put('trappe',c[0],float(rd(*c))+KERB+.001,c[1],np.degrees(np.arctan2(-d[1],d[0])),rs.uniform(.7,1.5),1,rs.uniform(.8,1.3)); m_+=1
ax=LineString([(-85,150),(-262,462)]); old=[]
for nm in range(6): old+=[tuple(v[[0,2]]) for v in read_inst(O+'Geo/out/furniture.bytes').get('auto%d'%nm,[])]
cars=0; nogo=paint.buffer(4.5); shapely.prepare(nogo); lane=road.buffer(-.85); shapely.prepare(lane)
for l in L_:
    if l.length<14: continue
    s=rs.uniform(2,6)
    while s<l.length-3:
        a,b=np.array(l.interpolate(s-1).coords[0])[:2],np.array(l.interpolate(s+1).coords[0])[:2]; d=(b-a)/max(np.hypot(*(b-a)),1e-6); c0=(a+b)/2; s+=5.7
        if ax.distance(Point(c0))>17 or rs.rand()<.42: continue
        for k in(1,-1):
            c=c0+np.array([d[1],-d[0]])*k*1.12
            if lane.contains(LineString([c-d*2.2,c+d*2.2])) and not nogo.contains(Point(c)) and np.hypot(c[0]+144,c[1]-259)>15 and smp(dk,c[0:1],c[1:2])[0]<1.6 and all(np.hypot(c[0]-o[0],c[1]-o[1])>5.3 for o in old): B.put('auto%d'%rs.randint(0,6),c[0],float(rd(*c)),c[1],np.degrees(np.arctan2(-d[1],d[0]))); old.append(tuple(c)); cars+=1; break
print('cars on Magenta',cars)
print('patches',np_,'seams',ns,'covers',m_,'drains',len(gr)); print(B.save(O+'Geo/sol_hd.bin')); B.save_inst(O+'Geo/out/sol_hd.bytes')
# ---- one colour per ground vertex, in the order of ground.bin
b=open(O+'Geo/ground.bin','rb').read(); o=4; N=struct.unpack_from('<i',b)[0]; out=[struct.pack('<i',N)]; tot=0
for _ in range(N):
    o+=8; l=struct.unpack_from('<i',b,o)[0]; mat=b[o+4:o+4+l].decode(); o+=4+l; nv,ni=struct.unpack_from('<ii',b,o); o+=8; V=np.frombuffer(b,'<f4',nv*3,o).reshape(-1,3); o+=nv*32+ni*4; x,y=V[:,0],V[:,2]
    onr=mat in('asphalt','paves'); k=smp(dk,x,y); w=smp(db,x,y); r=smp(dr,x,y); lf=smp(leaf,x,y)
    if onr: c0=np.exp(-k/.55)+.25*np.exp(-k/2.2); c1=lf*.30+lf*np.exp(-k/.6)*.65; c2=smp(wet,x,y)*.95+.16*np.exp(-k/.35); c3=smp(oil,x,y)*.9
    else: c0=.85*np.exp(-w/.55)+.35*np.exp(-r/.4); c1=lf*.34+lf*np.exp(-w/.7)*.4; c2=.0*x+.10*np.exp(-w/.4); c3=0*x+.05
    if mat in('peinture','eau','terre','stabilise','cour'): c2=c2*0; c3=c3*0
    out.append(struct.pack('<i',nv)+(np.clip(np.stack([c0,c1,c2,c3],1),0,1)*255).astype(np.uint8).tobytes()); tot+=nv
open(O+'Geo/ground_hd.bin','wb').write(b''.join(out)); print('ground colours',tot)
