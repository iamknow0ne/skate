# Mesh building and map helpers. World: x east, y up, z north, metres, origin at the statue of the Republic.
import json,os,struct,numpy as np,shapely,mapbox_earcut as ec
from shapely.geometry import Polygon,MultiPolygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import STRtree
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Geo/raw/')
LON,LAT,KX,KY=2.36383,48.867505,73371.,111209.
S,W,N,E=48.8652,2.3592,48.8728,2.3694
X0,Y0,X1,Y1=(W-LON)*KX,(S-LAT)*KY,(E-LON)*KX,(N-LAT)*KY
def J(n): return json.load(open(R+n+'.json'))['features']
def m(c): return ((c[0]-LON)*KX,(c[1]-LAT)*KY)
def geo(f):
    g=f['geometry']; t,c=g['type'],g['coordinates']
    if t=='Point': return Point(m(c))
    if t=='LineString': return LineString([m(q) for q in c]) if len(c)>1 else None
    P=[c] if t=='Polygon' else c; o=[]
    for p in P:
        q=Polygon([m(k) for k in p[0]],[[m(k) for k in h] for h in p[1:]]) if len(p[0])>3 else None
        if q is None: continue
        q=q if q.is_valid else q.buffer(0)
        if not q.is_empty: o.append(q)
    return unary_union(o) if o else None
def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    return [p for q in getattr(g,'geoms',[]) for p in polys(q)]
def lines(g):
    if g is None or g.is_empty: return []
    if g.geom_type in('LineString','LinearRing'): return [g]
    return [p for q in getattr(g,'geoms',[]) for p in lines(q)]
def tri(p):
    rs=[np.asarray(p.exterior.coords)[:-1]]+[np.asarray(h.coords)[:-1] for h in p.interiors]
    v=np.concatenate(rs)[:,:2]; e=np.cumsum([len(r) for r in rs]).astype(np.uint32)
    return v,ec.triangulate_float64(v,e).reshape(-1,3)
def h01(*k):
    x=2166136261
    for c in repr(k).encode(): x=((x^c)*16777619)&0xffffffff
    x^=x>>15; x=(x*2246822519)&0xffffffff; x^=x>>13
    return (x&0xffffff)/0x1000000
TILE=96.
class Bag:
    """Triangles grouped by (tile, material)."""
    def __init__(s): s.d={}; s.inst={}; s.edges=[]
    def add(s,mat,V,Nn,U,T,key=None):
        V=np.asarray(V,np.float32); c=key if key is not None else V.mean(0)
        k=(int(c[0]//TILE),int(c[2]//TILE),mat); L=s.d.setdefault(k,[[],[],[],[],0])
        L[0].append(V);L[1].append(np.asarray(Nn,np.float32));L[2].append(np.asarray(U,np.float32));L[3].append(np.asarray(T,np.int32).reshape(-1,3)+L[4]);L[4]+=len(V)
    def quad(s,mat,a,b,c,d,n,uv=None,key=None):
        """a,b,c,d round the face; n is the way it faces. uv defaults to metres along the face."""
        P=np.array([a,b,c,d],float); n=np.asarray(n,float)
        if uv is None:
            u=P[1]-P[0]; lu=np.linalg.norm(u) or 1; w=P[3]-P[0]; lw=np.linalg.norm(w) or 1
            o=P[0]@(u/lu); q=P[0][1] if abs(w[1])>.01 else P[0]@(w/lw); uv=[(o,q),(o+lu,q),(o+lu,q+lw),(o,q+lw)]
        T=[[0,1,2],[0,2,3]]
        if np.cross(P[1]-P[0],P[2]-P[0])@n<0: T=[[0,2,1],[0,3,2]]
        s.add(mat,P,np.tile(n/np.linalg.norm(n),(4,1)),uv,T,key)
    def flat(s,mat,p,hf,cell=3.,seg=1.,key=None):
        """A polygon laid on a height function, cut into cells so it follows the slope."""
        for q in polys(p):
            if q.area<.004: continue
            if cell and max(q.bounds[2]-q.bounds[0],q.bounds[3]-q.bounds[1])>cell:
                x0,y0,x1,y1=q.bounds; gx=np.arange(np.floor(x0/cell),np.ceil(x1/cell))*cell; gy=np.arange(np.floor(y0/cell),np.ceil(y1/cell))*cell
                A,B=[k.ravel() for k in np.meshgrid(gx,gy)]; bx=shapely.box(A,B,A+cell,B+cell); shapely.prepare(q)
                inn=shapely.contains_properly(q,bx); hit=shapely.intersects(q,bx)&~inn
                parts=list(bx[inn])+[z for z in shapely.intersection(q,bx[hit])]
            else: parts=[q]
            for g in parts:
                for z in polys(g):
                    if z.area<.002: continue
                    if seg: z=shapely.segmentize(z,seg)
                    v,t=tri(z)
                    if len(t)==0: continue
                    y=hf(v[:,0],v[:,1]); P=np.stack([v[:,0],y,v[:,1]],1)
                    nn=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]); fl=nn[:,1]<0; t=t.copy(); t[fl]=t[fl][:,[0,2,1]]; nn[fl]*=-1
                    vn=np.zeros_like(P); [np.add.at(vn,t[:,i],nn) for i in range(3)]; l=np.linalg.norm(vn,axis=1,keepdims=True); vn=np.where(l>1e-9,vn/np.maximum(l,1e-9),[0,1,0])
                    s.add(mat,P,vn,v,t,key)
    def wall(s,mat,pts,lo,hi,out=1,key=None):
        """Vertical strip under a 2D polyline. lo, hi: functions or numbers. out=1 faces right of travel."""
        p=np.asarray(pts,float)[:,:2]; f=lambda h:h(p[:,0],p[:,1]) if callable(h) else np.full(len(p),float(h))
        a,b=f(lo),f(hi); L=0
        for i in range(len(p)-1):
            d=p[i+1]-p[i]; l=np.hypot(*d)
            if l<.003: continue
            n=np.array([d[1],0,-d[0]])/l*out
            P=[(p[i][0],a[i],p[i][1]),(p[i+1][0],a[i+1],p[i+1][1]),(p[i+1][0],b[i+1],p[i+1][1]),(p[i][0],b[i],p[i][1])]
            s.quad(mat,*P,n,[(L,a[i]),(L+l,a[i+1]),(L+l,b[i+1]),(L,b[i])],key); L+=l
    def prism(s,mat,p,lo,hi,topmat=None,key=None,cell=3.):
        """Solid block with footprint p."""
        for q in polys(p):
            q=shapely.geometry.polygon.orient(q,1.); s.flat(topmat or mat,q,hi if callable(hi) else (lambda x,y:np.full(len(x),float(hi))),cell,1.,key)
            for r in [q.exterior,*q.interiors]: s.wall(mat,shapely.segmentize(r,2.).coords,lo,hi,1,key)
    def box(s,mat,c,ax,sx,sy,sz,key=None,skip=''):
        """Box centred on c (bottom centre), ax = 2D unit direction of its x side."""
        c=np.asarray(c,float); X=np.array([ax[0],0,ax[1]]); Z=np.array([-ax[1],0,ax[0]]); Y=np.array([0,1.,0]); X2,Z2=X*sx/2,Z*sz/2; k=c if key is None else key
        q=lambda n,a,b,cc,d:s.quad(mat,a,b,cc,d,n,None,k)
        if 't' not in skip: q(Y,c-X2-Z2+Y*sy,c+X2-Z2+Y*sy,c+X2+Z2+Y*sy,c-X2+Z2+Y*sy)
        if 'd' not in skip: q(-Y,c-X2-Z2,c+X2-Z2,c+X2+Z2,c-X2+Z2)
        for n,h,w in ((Z,Z2,X2),(-Z,-Z2,X2),(X,X2,Z2),(-X,-X2,Z2)): q(n,c+h-w,c+h+w,c+h+w+Y*sy,c+h-w+Y*sy)
    def put(s,name,x,y,z,yaw=0,sx=1,sy=1,sz=1): s.inst.setdefault(name,[]).append((x,y,z,yaw,sx,sy,sz))
    def edge(s,kind,P): s.edges.append((kind,np.asarray(P,np.float32)))
    def save(s,path):
        with open(path,'wb') as f:
            ks=sorted(s.d); f.write(struct.pack('<i',len(ks))); nt=0
            for k in ks:
                V,Nn,U,T,_=s.d[k]; V,Nn,U,T=map(np.concatenate,(V,Nn,U,T)); nt+=len(T); b=k[2].encode()
                f.write(struct.pack('<iii',k[0],k[1],len(b))+b+struct.pack('<ii',len(V),len(T)*3)); f.write(V.astype('<f4').tobytes()+Nn.astype('<f4').tobytes()+U.astype('<f4').tobytes()+T.astype('<i4').tobytes())
        return len(ks),nt
    def save_inst(s,path):
        with open(path,'wb') as f:
            f.write(struct.pack('<i',len(s.inst)))
            for k,v in sorted(s.inst.items()): b=k.encode(); a=np.asarray(v,'<f4'); f.write(struct.pack('<i',len(b))+b+struct.pack('<i',len(a))+a.tobytes())
    def save_edges(s,path):
        with open(path,'wb') as f:
            f.write(struct.pack('<i',len(s.edges)))
            for k,p in s.edges: f.write(struct.pack('<ii',k,len(p))+p.astype('<f4').tobytes())
class BagHD(Bag):
    """The Mac game's meshes: two more channels. uv1 = (height above the pavement, 0..1 up to the moulding above), colour = (tint, free, streak source, stone work) in bytes."""
    tone=(0,0,2); base=0.; o1=None; oc=None
    def add(s,mat,V,Nn,U,T,key=None):
        V=np.asarray(V,np.float32); n=len(V); c=key if key is not None else V.mean(0); k=(int(c[0]//TILE),int(c[2]//TILE),mat); L=s.d.setdefault(k,[[],[],[],[],0,[],[]])
        L[0].append(V);L[1].append(np.asarray(Nn,np.float32));L[2].append(np.asarray(U,np.float32));L[3].append(np.asarray(T,np.int32).reshape(-1,3)+L[4]);L[4]+=n
        L[5].append(np.asarray(s.o1,np.float32) if s.o1 is not None else np.stack([V[:,1]-s.base,0*V[:,1]],1).astype(np.float32)); L[6].append(np.clip(np.asarray(s.oc,float)*255+.5,0,255).astype(np.uint8) if s.oc is not None else np.tile(np.array([s.tone[0],s.tone[1],0,s.tone[2]],np.uint8),(n,1))); s.o1=s.oc=None
    @staticmethod
    def pack(L): V,Nn,U,T=map(np.concatenate,L[:4]); return struct.pack('<ii',len(V),len(T)*3)+V.astype('<f4').tobytes()+Nn.astype('<f4').tobytes()+U.astype('<f4').tobytes()+np.concatenate(L[5]).astype('<f4').tobytes()+np.concatenate(L[6]).tobytes()+T.astype('<i4').tobytes(),len(T)
    def save(s,path):
        nt=0
        with open(path,'wb') as f:
            f.write(struct.pack('<i',len(s.d)))
            for k in sorted(s.d): b=k[2].encode(); q,t=s.pack(s.d[k]); nt+=t; f.write(struct.pack('<iii',k[0],k[1],len(b))+b+q)
        return len(s.d),nt
