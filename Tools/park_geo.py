# The skatepark on Place de la République: geometry, colliders, grind lines, furniture. Writes Resources/park.bytes (read by Park.cs) and Geo/park.npz (read by park_tex.py).
# Local frame: x along the square's long side (away from the terrace), z away from the statue, y up. World = turn by 41 degrees.
import struct,sys,os,numpy as np
from math import *
from shapely.geometry import Polygon,box,Point
from shapely.ops import unary_union
import shapely
from scipy.spatial import Delaunay
R0=os.environ.get('PAVE') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); OUT=sys.argv[1] if len(sys.argv)>1 else R0+'/Assets/Pave/Resources/park.bytes'; NPZ=sys.argv[2] if len(sys.argv)>2 else R0+'/Geo/park.npz'
YAW=41.; c_,s_=cos(radians(YAW)),sin(radians(YAW))
W=lambda x,y,z:(x*c_+z*s_,y,-x*s_+z*c_)
# ---------- the ground that is there
class Rd:
    def __init__(s,f): s.b=open(f,'rb').read(); s.o=0
    def I(s): v=struct.unpack_from('<i',s.b,s.o)[0]; s.o+=4; return v
    def S(s): n=s.I(); v=s.b[s.o:s.o+n].decode(); s.o+=n; return v
    def A(s,n,t): a=np.frombuffer(s.b,t,n,s.o); s.o+=a.nbytes; return a
def tris():
    r=Rd(R0+'/Assets/StreamingAssets/City/ground.bin'); T=[]
    for _ in range(r.I()):
        r.I(); r.I(); m=r.S(); nv,ni=r.I(),r.I(); v=r.A(nv*3,'<f4').reshape(-1,3); r.A(nv*5,'<f4'); p=v[r.A(ni,'<i4').reshape(-1,3)].astype(float)
        if m=='peinture' or not len(p): continue
        q=np.stack([p[...,0]*c_-p[...,2]*s_,p[...,1],p[...,0]*s_+p[...,2]*c_],-1); k=(q[...,0].min(1)<34)&(q[...,0].max(1)>-28)&(q[...,2].min(1)<48)&(q[...,2].max(1)>9); n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); k&=abs(n[:,1])>.6*np.linalg.norm(n,axis=1)+1e-12
        T.append(q[k])
    return np.concatenate(T)
GT=tris(); _g={}
def gnd(x,z):
    k=(round(x,4),round(z,4))
    if k in _g: return _g[k]
    q=np.array([x,z]); a,b,c=(GT[:,i][:,[0,2]]-q for i in range(3)); cr=lambda p,r:p[:,0]*r[:,1]-p[:,1]*r[:,0]; w2,w0,w1=cr(a,b),cr(b,c),cr(c,a); s=w0+w1+w2; e=1e-7; ok=(((w0>=-e)&(w1>=-e)&(w2>=-e))|((w0<=e)&(w1<=e)&(w2<=e)))&(abs(s)>1e-9); _g[k]=float(((w0*GT[:,0,1]+w1*GT[:,1,1]+w2*GT[:,2,1])[ok]/s[ok]).max()); return _g[k]
# ---------- sizes
S=.175; DK=S+1.6; M=S+1.02; Q2=S+1.2
XW,XE,ZB=-18.3,-2.,39.          # platform: west wall, east lip, back wall
AX,AZ,AR,BZ,BR,FR,TR=-10.3,31.,6.,23.8,4.,1.8,2.1  # deep bowl, shallow end, the fillet between them, transition radius
DA,DB=1.8,1.2; TB=tan(radians(25)); ZF=14.9; RT,RF=.5,1.2; T1=RT*tan(radians(12.5)); T2=RF*tan(radians(12.5))
XP0,XP1,ZP1=-.2,4.6,26.4; XS=28.; ZQ1=35.7; CP=.03; BL=.36
# ---------- mesh bins
class Bin:
    def __init__(s): s.v=[];s.n=[];s.u=[];s.w=[];s.t=[]
    def add(s,v,n,u,t,w=None):
        o=len(s.v); v=np.asarray(v,float); n=np.asarray(n,float); n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); t=np.asarray(t,int).reshape(-1,3); cr=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); k=np.linalg.norm(cr,axis=1)>1e-9; t=t[k]; f=(cr[k]*n[t].sum(1)).sum(1)<0; t[f]=t[f][:,::-1]
        s.v+=v.tolist(); s.n+=n.tolist(); s.u+=np.asarray(u,float).tolist(); s.w+=(np.zeros((len(v),2)) if w is None else np.asarray(w,float)).tolist(); s.t+=(t+o).tolist()
G={}; K={}
def B(n): return G.setdefault(n,Bin())
def add(m,v,n,u,t,w=None,col=None):
    B(m).add(v,n,u,t,w)
    if col: K.setdefault(col,Bin()).add(v,n,u,t)
# atlas of wear and stains: 7.5 mm a dot, the plan on the left, unrolled walls in the right column
PX=.0075; AW,AH=8192,4096; PX0,PZ0=-22.4,14.0; SX=51.4
plan=lambda x,z:((x-PX0)/PX/AW,(z-PZ0)/PX/AH)
strips=[]  # name, column row in metres, length, height
_sy=[.1]
def strip(name,L,H): y=_sy[0]; _sy[0]+=H+.12; assert _sy[0]<30.7; strips.append((name,y,L,H)); return lambda a,h:((SX+a)/PX/AW,(y+h)/PX/AH)
CO='beton'
def poly(m,P,y,col=None,uv=1.,flip=False):  # flat piece at height y (number or function)
    for p in ([P] if P.geom_type=='Polygon' else P.geoms):
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            q=np.array(t.exterior.coords)[:3]; add(m,[(a,y(a,b) if callable(y) else y,b) for a,b in q],[(0,1,0)]*3,q*uv,[0,1,2],[plan(a,b) for a,b in q],col)
def grid(m,Pf,Nf,Uf,na,nb,col=None,Wf=None):
    v=[];n=[];u=[];w=[]
    for i in range(na):
        for j in range(nb): v.append(Pf(i,j)); n.append(Nf(i,j)); u.append(Uf(i,j)); w.append(Wf(i,j) if Wf else (0,0))
    t=[]
    for i in range(na-1):
        for j in range(nb-1): a=i*nb+j; b=a+nb; t+=[[a,b,a+1],[a+1,b,b+1]]
    add(m,v,n,u,t,w,col)
def rounded(P,r,st=2.):  # polyline with its corners replaced by arcs, a point every st degrees: [(a,y,na,ny)]
    o=[]; P=[np.array(p,float) for p in P]
    for i,p in enumerate(P):
        if i in(0,len(P)-1): d=(P[1]-p) if i==0 else (p-P[-2]); d/=np.linalg.norm(d); o.append((*p,-d[1],d[0])); continue
        d0=p-P[i-1]; d0/=np.linalg.norm(d0); d1=P[i+1]-p; d1/=np.linalg.norm(d1); a=atan2(d0[0]*d1[1]-d0[1]*d1[0],d0@d1); T=r[i-1]*tan(abs(a)/2); n=max(1,ceil(degrees(abs(a))/st)); q=p-d0*T; sg=1 if a>0 else -1; c=q+sg*r[i-1]*np.array([-d0[1],d0[0]])
        for k in range(n+1): t=a*k/n; e=q-c; o.append((*(c+np.array([e[0]*cos(t)-e[1]*sin(t),e[0]*sin(t)+e[1]*cos(t)])),-(d0[0]*sin(t)+d0[1]*cos(t)),d0[0]*cos(t)-d0[1]*sin(t)))
    f=[o[0]]
    for q in o[1:]:
        if hypot(q[0]-f[-1][0],q[1]-f[-1][1])>1e-5: f.append(q)
    return f
def wall(m,P,yb,nrm,col=None,u0=0):  # upright face under the line P [(x,y,z)], down to yb(x,z)
    v=[];n=[];u=[];t=[]; s=u0
    for i,(x,y,z) in enumerate(P):
        if i: s+=hypot(x-P[i-1][0],z-P[i-1][2])
        b=yb(x,z) if callable(yb) else yb; v+=[(x,b,z),(x,y,z)]; n+=[nrm]*2; u+=[(s,b),(s,y)]
        if i: a=2*i-2; t+=[[a,a+1,a+2],[a+1,a+3,a+2]]
    add(m,v,n,u,t,None,col)
low=lambda x,z:gnd(x,z)-.06
lin=lambda a,b,st:[a+(b-a)*i/max(1,ceil(abs(b-a)/st)) for i in range(max(1,ceil(abs(b-a)/st))+1)]
EG=[]  # grind lines
def edge(k,P): EG.append((k,[tuple(p) for p in P]))
def border(P,w,y,s0=0,uk=1.,col='granit',nr=None):  # granite strip along a line; P [(x,z,ox,oz)], the strip lies on the o side
    v=[];u=[];t=[]; s=s0; ys=y if callable(y) else (lambda x,z:y)
    for i,(x,z,ox,oz) in enumerate(P):
        if i: s+=hypot(x-P[i-1][0],z-P[i-1][1])
        for q,h in ((w[0],0),(w[1],1)): v.append((x+ox*q,ys(x,z),z+oz*q)); u.append((s*uk,h))
        if i: a=2*i-2; t+=[[a,a+1,a+2],[a+1,a+3,a+2]]
    add('margelle',v,[nr or (0,1,0)]*len(v),u,t)
    if col: K.setdefault(col,Bin()).add([(q[0]+P[i//2][2]*.004*(i%2),q[1],q[2]+P[i//2][3]*.004*(i%2)) for i,q in enumerate(v)],[(0,1,0)]*len(v),u,t)
    return s
def pipe(m,P,r,seg=12,col=None,cs=8,caps=True,u0=0,closed=False):  # tube along points
    P=[np.array(p,float) for p in P]; n=len(P)
    for (mm,sg,cc) in ((m,seg,None),)+(((None,cs,col),) if col else ()):
        v=[];nn=[];u=[];t=[]; s=u0
        for i,p in enumerate(P):
            a=P[i-1] if i else (P[-2] if closed else P[0]); b=P[i+1] if i<n-1 else (P[1] if closed else P[-1]); d=(p-a)/max(1e-9,np.linalg.norm(p-a))+(b-p)/max(1e-9,np.linalg.norm(b-p)); d/=np.linalg.norm(d); d0=(b-p) if i<n-1 else (p-a); d0=d0/np.linalg.norm(d0); k=1/max(.5,abs(d@d0)); rt=np.cross((0,1,0),d)
            if np.linalg.norm(rt)<.05: rt=np.array([1.,0,0]) if i==0 else rt0
            rt/=np.linalg.norm(rt); rt0=rt; up=np.cross(d,rt)
            if i: s+=np.linalg.norm(p-P[i-1])
            for j in range(sg+1): f=2*pi*j/sg; q=-cos(f)*up+sin(f)*rt; v.append(p+q*r*(k if abs(q@(d-d0))>1e-6 else 1)); nn.append(q); u.append((s,j/sg))
            if i:
                for j in range(sg): e=(i-1)*(sg+1)+j; t+=[[e,e+sg+1,e+1],[e+1,e+sg+1,e+sg+2]]
        if caps and not closed:
            for i,sgn in ((0,-1),(n-1,1)):
                d=(P[1]-P[0]) if i==0 else (P[-1]-P[-2]); d=d/np.linalg.norm(d)*sgn; o=len(v)
                for j in range(sg+1): v.append(v[i*(sg+1)+j]); nn.append(d); u.append((.02,.02))
                t+=[[o,o+j,o+j+1] for j in range(1,sg-1)]
        if mm: add(mm,v,nn,u,t)
        else: K.setdefault(cc,Bin()).add(v,nn,u,t)
def bx(m,x0,x1,y0,y1,z0,z1,col=None,ch=0.):  # box, upper edges cut by ch
    v=[];n=[];u=[];t=[]
    def f(q,nn,uv): o=len(v); v.extend(q); n.extend([nn]*len(q)); u.extend(uv); t.extend([[o,o+i,o+i+1] for i in range(1,len(q)-1)])
    a,b,e,g,h=x0+ch,x1-ch,z0+ch,z1-ch,y1-ch
    f([(a,y1,e),(b,y1,e),(b,y1,g),(a,y1,g)],(0,1,0),[(a,e),(b,e),(b,g),(a,g)])
    for q,nn in (([(x0,y0,z0),(x1,y0,z0),(x1,h,z0),(x0,h,z0)],(0,0,-1)),([(x0,y0,z1),(x1,y0,z1),(x1,h,z1),(x0,h,z1)],(0,0,1)),([(x0,y0,z0),(x0,y0,z1),(x0,h,z1),(x0,h,z0)],(-1,0,0)),([(x1,y0,z0),(x1,y0,z1),(x1,h,z1),(x1,h,z0)],(1,0,0))): f(q,nn,[((p[2] if nn[0] else p[0]),p[1]) for p in q])
    if ch: 
        for q,nn in (([(x0,h,z0),(x1,h,z0),(b,y1,e),(a,y1,e)],(0,1,-1)),([(x0,h,z1),(x1,h,z1),(b,y1,g),(a,y1,g)],(0,1,1)),([(x0,h,z0),(x0,h,z1),(a,y1,g),(a,y1,e)],(-1,1,0)),([(x1,h,z0),(x1,h,z1),(b,y1,g),(b,y1,e)],(1,1,0))): f(q,nn,[(p[0]+p[2],p[1]) for p in q])
    if m=='acier': lx=x1-x0>=z1-z0; u=[(p[0] if lx else p[2],.5 if k_[1]>.9 else .42 if k_[1] else .27) for p,k_ in zip(v,n)]
    add(m,v,n,u,t); 
    if col: K.setdefault(col,Bin()).add(*_box(x0,x1,y0,y1,z0,z1))
def _box(x0,x1,y0,y1,z0,z1):
    v=[];n=[];t=[]
    for q,nn in (([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],(0,1,0)),([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(0,0,-1)),([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(0,0,1)),([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],(-1,0,0)),([(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)],(1,0,0))): o=len(v); v+=q; n+=[nn]*4; t+=[[o,o+1,o+2],[o,o+2,o+3]]
    return v,n,[(0,0)]*len(v),t
def ledge(P,z0,z1,yb,L=1.6,ch=.008,steel=False,m='granit'):  # stone ledge running along x under the line P [(x,y)], made of blocks L long
    P=[np.array(p,float) for p in P]; s=np.r_[0,np.cumsum([np.linalg.norm(P[i+1]-P[i]) for i in range(len(P)-1)])]; at=lambda q:np.array([np.interp(q,s,[p[0] for p in P]),np.interp(q,s,[p[1] for p in P])]); nb=max(1,round(s[-1]/L)); cut=[s[-1]*i/nb for i in range(nb+1)]
    base=lambda x,z:yb(x,z) if callable(yb) else yb
    def run(c0,c1,g,ch,mat,col):
        q=[c0+g]+[a for a in s if c0+g+1e-4<a<c1-g-1e-4]+[c1-g]; X=[at(a) for a in q]
        sec=lambda p,x,b0,b1:[(z0,b0,0,-1),(z0,p-ch,0,-1),(z0,p-ch,1,-1),(z0+ch,p,1,-1),(z0+ch,p,1,0),(z1-ch,p,1,0),(z1-ch,p,1,1),(z1,p-ch,1,1),(z1,p-ch,0,1),(z1,b1,0,1)] if ch else [(z0,b0,0,-1),(z0,p,0,-1),(z0,p,1,0),(z1,p,1,0),(z1,p,0,1),(z1,b1,0,1)]
        v=[];n=[];u=[];t=[]; k=10 if ch else 6
        for i,(x,y) in enumerate(X):
            sl=0 if len(X)<2 else ((X[min(i+1,len(X)-1)]-X[max(i-1,0)])); sl=sl[1]/max(1e-6,sl[0])
            for z,yy,ny,nz in sec(y,x,base(x,z0),base(x,z1)): v.append((x,yy,z)); n.append((-sl*ny,ny,nz)); u.append((q[i],z if ny else yy))
            if i: 
                for j in range(0,k,2): a=(i-1)*k+j; t+=[[a,a+k,a+1],[a+1,a+k,a+k+1]]
        for i,sg in ((0,-1),(len(X)-1,1)): o=len(v); f=sec(X[i][1],X[i][0],base(X[i][0],z0),base(X[i][0],z1)); v+=[(X[i][0],a[1],a[0]) for a in f]; n+=[(sg,0,0)]*k; u+=[(a[0],a[1]) for a in f]; t+=[[o,o+j,o+j+1] for j in range(1,k-1)]
        if mat: add(mat,v,n,u,t)
        else: K.setdefault(col,Bin()).add(v,n,u,t)
    for i in range(nb): run(cut[i],cut[i+1],.0025,ch,m,None)
    run(0,s[-1],0,0,None,'metal' if steel else 'granit')
    if steel:  # angle iron let into both upper edges
        for z,o in ((z0,1),(z1,-1)):
            v=[];n=[];u=[];t=[]; e=.0015; r=.004; k=8; q=s if len(s)>2 else [0,s[-1]]
            for i,a in enumerate(q):
                x,y=at(a)
                for (zz,yy,ny,nz,uu) in ((z-o*e,y-.05,0,-o,.30),(z-o*e,y+e-r,0,-o,.42),(z-o*e,y+e-r,1,-o,.42),(z-o*e+o*r,y+e,1,-o,.46),(z-o*e+o*r,y+e,1,0,.46),(z+o*.05,y+e,1,0,.66),(z+o*.05,y+e,0,o,.02),(z+o*.05,y-.002,0,o,.03)): v.append((x,yy,zz)); n.append((0,ny,nz)); u.append((a,uu))
                if i:
                    for j in range(0,k,2): f=(i-1)*k+j; t+=[[f,f+k,f+1],[f+1,f+k,f+k+1]]
            add('acier',v,n,u,t)
# ---------- the bowl: lip, coping, blocks, transitions, floor
d=AZ-BZ; a_=((AR+FR)**2+d*d-(BR+FR)**2)/(2*d); FX=sqrt((AR+FR)**2-a_*a_); FZ=AZ-a_
def lip():  # (x,z, inward x,z, arc length), clockwise from the middle of the deep end's back wall
    P=[]; 
    def arc(cx,cz,r,a0,a1,inn,st):
        n=max(1,ceil(max(abs(degrees(a1-a0))/2.,abs(a1-a0)*r/st)))
        for i in range(n+1):
            a=a0+(a1-a0)*i/n; dx,dz=sin(a),cos(a); q=(cx+dx*r,cz+dz*r,-inn*dx,-inn*dz)
            if not P or hypot(P[-1][0]-q[0],P[-1][1]-q[1])>1e-6: P.append(q)
    tA=atan2(FX,FZ-AZ); tB=atan2(FX,FZ-BZ)  # directions from A and B to the fillet's centre
    arc(AX,AZ,AR,0,tA,1,.215); arc(AX+FX,FZ,FR,tA-pi,-(pi-tB),-1,.09); arc(AX,BZ,BR,tB,2*pi-tB,1,.14); arc(AX-FX,FZ,FR,pi-tB,pi-tA,-1,.09); arc(AX,AZ,AR,2*pi-tA,2*pi,1,.215)
    s=[0]
    for i in range(1,len(P)): s.append(s[-1]+hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]))
    return P,s
LP,LS=lip(); NL=len(LP); LL=LS[-1]
def depth(x,z): t=min(1,max(0,((AZ-z)-3.6)/4.)); return DA+(DB-DA)*t*t*(3-2*t)
def prof(i,k):  # k 1 at the lip, 0 where the transition meets the floor
    x,z,nx,nz=LP[i]; D=depth(x,z)
    for _ in range(12): th=acos(1-D/TR); w=TR*sin(th); f=th*k; q=w-TR*sin(f); D=.5*D+.5*depth(x+nx*q,z+nz*q)
    th=acos(1-D/TR); f=th*k; q=TR*sin(th)-TR*sin(f); return x+nx*q,DK-D+TR*(1-cos(f)),z+nz*q,q
NR=44; BW=np.array([[prof(i,1-j/NR) for j in range(NR+1)] for i in range(NL)]); Pw=BW[...,:3].copy(); Pw[:,0,1]=DK-.012; Pw[-1]=Pw[0]
gi=np.gradient(np.concatenate([Pw[-2:-1],Pw,Pw[1:2]]),axis=0)[1:-1]; gj=np.gradient(Pw,axis=1); Nw=np.cross(gi,gj); Nw/=np.linalg.norm(Nw,axis=2,keepdims=True); Nw*=np.sign(Nw[...,1:2]+1e-9)
ar=np.concatenate([np.zeros((NL,1)),np.cumsum(np.linalg.norm(np.diff(Pw,axis=1),axis=2),1)],1); H0=float(ar.max())
row=0; i0=0; BS=[]  # the wall is unrolled in pieces 9.9 m long
while i0<NL-1:
    i1=i0
    while i1<NL-1 and LS[i1+1]-LS[i0]<=9.9: i1+=1
    w=strip(f'bol{row}',LS[i1]-LS[i0],H0); BS.append((i0,i1,row)); row+=1
    grid('beton',lambda i,j:Pw[i0+i,j],lambda i,j:Nw[i0+i,j],lambda i,j:(LS[i0+i]*.82,ar[i0+i,j]),i1-i0+1,NR+1,CO,lambda i,j:w(LS[i0+i]-LS[i0],H0-ar[i0+i,j])); i0=i1
FL=Pw[:-1,-1]; fp=Polygon(FL[:,[0,2]]); fi=fp.buffer(-.11); g=[(x,z) for x in np.arange(-15,-5,.24) for z in np.arange(20,37,.24) if fi.contains(Point(x,z))]; A2=np.r_[FL[:,[0,2]],np.array(g)]; tr=Delaunay(A2).simplices; mc=A2[tr].mean(1); tr=tr[[fp.contains(Point(*m)) for m in mc]]
fy=[p[1] for p in FL]+[DK-depth(x,z) for x,z in g]; fn=[(0,1,(depth(x,z+.01)-depth(x,z-.01))/.02) for x,z in A2]; add('beton',[(p[0],y,p[1]) for p,y in zip(A2,fy)],fn,A2,tr,[plan(*p) for p in A2],CO)
cop=[(x-nx*.02,DK-.02,z-nz*.02) for x,z,nx,nz in LP]; pipe('acier',cop,CP,14,'metal',10,closed=True)
border([(x,z,-nx,-nz) for x,z,nx,nz in LP],(.04,BL),DK)
h=NL//2; top=[(x,y+CP,z) for x,y,z in cop]; edge(1,top[:h+1]); edge(1,top[h:])
hole=Polygon([(x-nx*BL,z-nz*BL) for x,z,nx,nz in LP[:-1]])
# ---------- quarter pipes: arc of radius R up to height H, lip at x0, riding side sg, between z0 and z1
def quarter(nm,x0,sg,H,R,z0,z1,yf):
    th=acos(1-H/R); n=ceil(degrees(th)/1.9); w=R*sin(th); top=yf+H; pr=[(x0+sg*(w-R*sin(th*(1-j/n))),yf+R*(1-cos(th*(1-j/n))),sg*sin(th*(1-j/n)),cos(th*(1-j/n)),R*th*j/n) for j in range(n+1)]; pr[0]=(pr[0][0],top-.012,*pr[0][2:]); zz=lin(z0,z1,2.4); W_=strip(nm,z1-z0,R*th)
    grid('beton',lambda i,j:(pr[j][0],pr[j][1],zz[i]),lambda i,j:(pr[j][2],pr[j][3],0),lambda i,j:(zz[i],pr[j][4]),len(zz),n+1,CO,lambda i,j:W_(zz[i]-z0,R*th-pr[j][4]))
    P=[(x0-sg*.02,top-.02,z) for z in zz]; pipe('acier',P,CP,14,'metal',10); edge(1,[(x,y+CP,z) for x,y,z in P]); border([(x0,z,-sg,0) for z in zz],(.04,BL),top)
    return x0+sg*w,[(p[0],p[1]) for p in pr]
f16,p16=quarter('q16',XE,1,1.6,TR,ZP1,ZQ1,S); f12,p12=quarter('q12',25.6,-1,1.2,1.8,26.2,35.8,S)
# side cheeks, deck and back of the small quarter
for z,o in ((26.2,-1),(35.8,1)): 
    pg=Polygon([(f12,S-.02)]+[(x,y) for x,y in p12[::-1]]+[(XS,Q2),(XS,S-.02)]); 
    for t in shapely.constrained_delaunay_triangles(pg).geoms: q=np.array(t.exterior.coords)[:3]; add('banche',[(a,b,z) for a,b in q],[(0,0,o)]*3,q,[0,1,2],None,CO)
poly('beton',box(25.6+BL,26.2,XS-.3,35.8),Q2,CO); border([(XS,z,-1,0) for z in lin(26.2,35.8,2.4)],(0,.3),Q2); wall('banche',[(XS,Q2,z) for z in lin(26.2,35.8,1)],low,(1,0,0),CO)
# ---------- banks: a 25 degree slope swept along the platform's upper edge down to whatever ground is there
def bank(st):  # stations (x,z, outward x,z, top y, foot y, normal x,z)
    pf=[]
    for x,z,ox,oz,yt,yb,nx,nz in st:
        L=(yt-yb)/TB; pf.append([(x+ox*a,y,z+oz*a,nx*na,ny,nz*na,s) for (a,y,na,ny),s in zip(R_(yt,yb,L),range(99))])
    n=min(len(p) for p in pf); v=[];nn=[];u=[];w=[];t=[]
    for i,p in enumerate(pf):
        for j in range(n): q=p[j]; v.append(q[:3]); nn.append(q[3:6]); u.append((q[0],q[2])); w.append(plan(q[0],q[2]))
        if i:
            for j in range(n-1): a=(i-1)*n+j; t+=[[a,a+n,a+1],[a+1,a+n,a+n+1]]
    add('beton',v,nn,u,t,w,CO); return [p[-1][:3] for p in pf],pf
def R_(yt,yb,L): return rounded([(-T1-1e-3,yt),(0,yt),(L,yb),(L+T2+.001,yb)],[RT,RF],4.)
zt=lambda y:ZF+(y-S)/TB
kn=[(x,y,na,ny) for x,y,na,ny in rounded([(XE-.25,DK),(XE,DK),(XP0,M),(XP0+.45,M)],[1.2,1.4],2.)]  # deck to plateau
zW=28.5
gt=lambda x,z:max(gnd(x+a,z+b) for a in(-.4,-.2,0,.2,.4) for b in(-.4,-.2,0,.2,.4))+.002  # just clear of the paving round the foot
west=[(XW,z,-1,0,DK,gt(XW-3.75,z),-1,0) for z in lin(zW,zt(DK),.8)]
c1=(XW,zt(DK),-1,-1,DK,max(gt(XW-3.7,ZF-.2),gt(XW-3.4,ZF-.3))); front=[(x,zt(DK),0,-1,DK,gt(x,ZF-.27),0,-1) for x in lin(XW,kn[0][0],.8)[1:]]+[(x,zt(y),0,-1,y,gt(x,ZF-.27),0,-1) for x,y,_,_ in kn[1:]]+[(x,zt(M),0,-1,M,gt(x,ZF-.27),0,-1) for x in lin(kn[-1][0],XP1,.8)[1:-1]]
yc=gt(XP1+2.4,ZF-.27); c2=(XP1,zt(M),1,-1,M,yc); east=[(XP1,z,1,0,M,S if z>17 else yc+(S-yc)*(z-zt(M))/(17.2-zt(M)),1,0) for z in (17.2,18.,19.,20.2)]
fw,pw=bank(west[:-1]+[(*c1,-1,0)]); ff,_=bank([(*c1,0,-1)]+front+[(*c2,0,-1)]); fe,pe=bank([(*c2,1,0)]+east); fe2,pe2=bank([(XP1,z,1,0,M,S,1,0) for z in (25.,25.7,ZP1)])
def cheek(p,ax,s,yb,mat='banche',uv0=0):  # flat side under a slope; p points in space, ax the axis it runs along (0 x, 2 z)
    P=[(q[ax],q[1]) for q in p]; k=2-ax; f=p[0][k]; pg=Polygon(P+[(P[-1][0],yb(P[-1][0]) if callable(yb) else yb),(P[0][0],yb(P[0][0]) if callable(yb) else yb)]).buffer(0)
    for g_ in ([pg] if pg.geom_type=='Polygon' else pg.geoms):
        for t in shapely.constrained_delaunay_triangles(g_).geoms: q=np.array(t.exterior.coords)[:3]; add(mat,[((a,b,f) if ax==0 else (f,b,a)) for a,b in q],[((0,0,s) if ax==0 else (s,0,0))]*3,q,[0,1,2],None,CO)
cheek([q[:3] for q in pw[0]],0,1,lambda x:gnd(x,zW)-.1); cheek([q[:3] for q in pe[-1]],0,1,S-.02); cheek([q[:3] for q in pe2[0]],0,-1,S-.02); cheek([q[:3] for q in pe2[-1]],0,1,S-.02)
# ---------- decks
XR0,XR1=XE,8.; RP=rounded([(XR0-.35,DK),(XR0,DK),(XR1,S),(XR1+.3,S)],[3.,3.],1.)  # the long ramp at the back
yr=lambda x:float(np.interp(x,[p[0] for p in RP],[p[1] for p in RP]))
GB=.3
dk=unary_union([box(XW+T1,zt(DK)+T1,XE-.6,zW),box(XE-.7,zt(DK)+T1,kn[0][0],ZP1),box(XW+GB,zW-1,XE-.5,ZB-GB),box(XE-.6,ZP1,XE-BL,ZQ1),box(XE-.6,36,RP[0][0],ZB-GB)]).difference(hole).difference(box(XE-.6,ZQ1,XE+1,36))
dk=dk.difference(box(XW,zW,XW+GB,ZB)); dk=shapely.set_precision(dk,1e-6); poly('beton',dk,DK,CO)
border([(XW,z,1,0) for z in lin(zW,ZB,2.)],(0,GB),DK); border([(x,ZB,0,-1) for x in lin(XW+GB,RP[0][0],2.)],(0,GB),DK)
def slope(P,z0,z1):  # a floor that only falls along x; z0 may depend on y
    zz=lambda y,k:(z0(y) if callable(z0) else z0)*(1-k)+z1*k; grid('beton',lambda i,j:(P[i][0],P[i][1],zz(P[i][1],j/6)),lambda i,j:(P[i][2],P[i][3],0),lambda i,j:(P[i][0]*1.03,zz(P[i][1],j/6)),len(P),7,CO,lambda i,j:plan(P[i][0],zz(P[i][1],j/6)))
slope(kn,lambda y:zt(y)+T1,ZP1-.0); slope(RP,36.,ZB-GB)
v=[(x,z,0,-1) for x,z in [(p[0],ZB) for p in RP]]; border(v,(0,GB),lambda x,z:yr(x))
poly('beton',box(kn[-1][0],zt(M)+T1,XP1-T1,ZP1).difference(box(XP1-1.17,24.5,XP1+1,25.)).difference(box(XP1-.35,20.2,XP1+1,24.5)),M,CO)
# walls round the platform
ky=lambda x:float(np.interp(x,[p[0] for p in kn],[p[1] for p in kn])); wall('banche',[(XE,ky(XE),ZP1)]+[(x,y,ZP1) for x,y,_,_ in kn if x>XE+1e-3]+[(x,M,ZP1) for x in lin(kn[-1][0],XP1,1.5)[1:]],S-.02,(0,0,1),CO)
wall('banche',[(XW,DK,z) for z in lin(zW,ZB,1.)],low,(-1,0,0),CO); wall('banche',[(x,DK,ZB) for x in lin(XW,RP[0][0],1.)]+[(x,y,ZB) for x,y,_,_ in RP[1:]],low,(0,0,1),CO)
edge(0,[(x,y,ZP1) for x,y,_,_ in kn if x>XE+.0]+[(XP1,M,ZP1)])
# ---------- stairs, hubba, handrail
RI,TD=.17,.36; Z0,Z1=20.2,24.5
bx('granit',XP1-.35,XP1,S-.02,M,Z0,Z1,'granit',.006)
for i in range(1,6):
    for a in range(3): bx('granit',XP1+TD*(i-1)-.02,XP1+TD*i,S-.02,M-RI*i,Z0+(Z1-Z0)*a/3+.0015,Z0+(Z1-Z0)*(a+1)/3-.0015,None,.006)
    K.setdefault('granit',Bin()).add(*_box(XP1+TD*(i-1)-.02,XP1+TD*i,S-.02,M-RI*i,Z0,Z1))
xe=XP1+TD*6; ho=.38; ledge([(p[0],p[1]) for p in rounded([(XP1-1.2,M+ho),(XP1,M+ho),(xe,S+ho),(xe+.45,S+ho)],[.4,.4],6.)],24.5,25.,lambda x,z:S-.02,1.7)
hp=[(p[0],p[1]) for p in rounded([(XP1-1.2,M+ho),(XP1,M+ho),(xe,S+ho),(xe+.45,S+ho)],[.4,.4],6.)]; edge(0,[(x,y,24.5) for x,y in hp]); edge(0,[(x,y,25.) for x,y in hp])
zr=22.2; rr=.024; hr=.42; rp=[(p[0],p[1]) for p in rounded([(XP1-.55,M-.02),(XP1-.55,M+hr-rr),(XP1,M+hr-rr),(xe,S+hr-rr),(xe+.5,S+hr-rr),(xe+.5,S-.02)],[.09,.5,.5,.09],9.)]
pipe('acier',[(x,y,zr) for x,y in rp],rr,14,'metal',8,False); edge(1,[(x,y+rr,zr) for x,y in rp if x>XP1-.47 and x<xe+.42 and y>S+.3])
for x in (XP1+TD*3-.18,): yb_=M-RI*3; yt_=float(np.interp(x,[XP1,xe],[M+hr-2*rr,S+hr-2*rr])); pipe('acier',[(x,yb_-.01,zr),(x,yt_+.02,zr)],.021,12,'metal',6,False)
def foot(x,y,z): 
    if True: bx('acier',x-.06,x+.06,y,y+.008,z-.06,z+.06); [bx('acier',x+a*.043-.008,x+a*.043+.008,y+.008,y+.016,z+b*.043-.008,z+b*.043+.008) for a in(-1,1) for b in(-1,1)]
foot(XP1-.55,M,zr); foot(xe+.5,S,zr); foot(XP1+TD*3-.18,M-RI*3,zr)
# ---------- street pieces: two ledges, a flat rail, a manual pad
LA=(13.,18.,17.8,18.4,.35); LB=(10.5,18.5,38.35,39.,.45); PD=(20.4,24.2,17.3,19.7,.16); FRL=(14.5,20.,24.,.35)
for (x0,x1,z0,z1,hh),nb in ((LA,1.25),(LB,1.6)):
    ledge([(x0,S+hh),(x1,S+hh)],z0,z1,(lambda x,z:S-.02) if z0<30 else (lambda x,z:S-.02 if z<38.6 else low(x,z)),nb,steel=True); y=S+hh+.0015; edge(1,[(x0,y,z0),(x1,y,z0)]); edge(1,[(x0,y,z1),(x1,y,z1)])
x0,x1,z0,z1,hh=PD; y=S+hh; poly('beton',box(x0+.2,z0+.2,x1-.2,z1-.2),y,CO); xx=lin(x0,x1,1.); zz=lin(z0+.2,z1-.2,1.)
for P,a,b,nn in (([(x,z0,0,1) for x in xx],(x0,z0),(x1,z0),(0,0,-1)),([(x,z1,0,-1) for x in xx],(x0,z1),(x1,z1),(0,0,1)),([(x0,z,1,0) for z in zz],(x0,z0),(x0,z1),(-1,0,0)),([(x1,z,-1,0) for z in zz],(x1,z0),(x1,z1),(1,0,0))):
    border(P,(.006,.2),y); wall('granit',[(a[0],y-.006,a[1]),(b[0],y-.006,b[1])],S-.02,nn,'granit'); i=nn[0]*.006; j=nn[2]*.006; add('granit',[(a[0],y-.006,a[1]),(b[0],y-.006,b[1]),(b[0]-i,y,b[1]-j),(a[0]-i,y,a[1]-j)],[(nn[0],1,nn[2])]*4,[(0,0),(3,0),(3,.01),(0,.01)],[0,1,2,0,2,3],None,'granit'); edge(0,[(a[0],y,a[1]),(b[0],y,b[1])])
x0,x1,z,hh=FRL; y=S+hh; bx('acier',x0,x1,y-.05,y,z-.025,z+.025,'metal',.004); edge(1,[(x0,y,z),(x1,y,z)])
for x in (x0+.35,(x0+x1)/2,x1-.35): bx('acier',x-.025,x+.025,S-.01,y-.05,z-.025,z+.025,'metal'); foot(x,S,z)
# the wall beside the long ramp carries a ledge that falls with it
rl=[(p[0],p[1]) for p in rounded([(XR0-.6,DK+.32),(XR0,DK+.32),(XR1,S+.32),(XR1+.5,S+.32)],[2.,2.],2.)]; ly=lambda x:float(np.interp(x,[p[0] for p in rl],[p[1] for p in rl])); lb=lambda x:max(S-.02,ly(x)-.42); ledge(rl,ZQ1,36.,lambda x,z:lb(x),1.5); wall('banche',[(x,lb(x)+.001,ZQ1+.008) for x in lin(XE-.6,6.6,.5)],S-.02,(0,0,-1),CO); edge(0,[(x,y,ZQ1) for x,y in rl]); edge(0,[(x,y,36.) for x,y in rl])
# ---------- planters, exit bank, slab
def planter(x0,x1,z0,z1,hh,w=.32):
    y=S+hh
    for q in ((x0,x1,z0,z0+w),(x0,x1,z1-w,z1)): ledge([(q[0],y),(q[1],y)],q[2],q[3],lambda x,z:S-.02,1.4)
    for q in ((x0,x0+w),(x1-w,x1)):
        n=max(1,round((z1-z0-2*w)/1.4)); zz=lin(z0+w,z1-w,(z1-z0-2*w)/n+1e-6)
        for a,b in zip(zz,zz[1:]): bx('granit',q[0],q[1],S-.02,y,a+.0025,b-.0025,None,.008)
        K.setdefault('granit',Bin()).add(*_box(q[0],q[1],S-.02,y,z0+w,z1-w))
    rs=np.random.RandomState(5); nx,nz=8,max(8,int((z1-z0)*3)); hgt=rs.uniform(-.02,.03,(nx+1,nz+1)); X=lambda i:x0+w+(x1-x0-2*w)*i/nx; Z=lambda j:z0+w+(z1-z0-2*w)*j/nz; Y=lambda i,j:y-.09+.07*sin(pi*i/nx)*abs(sin(pi*j/nz))**.5+hgt[i,j]*(0<i<nx and 0<j<nz); grid('terre',lambda i,j:(X(i),Y(i,j),Z(j)),lambda i,j:(-(hgt[min(i+1,nx),j]-hgt[max(i-1,0),j])*2,1,-(hgt[i,min(j+1,nz)]-hgt[i,max(j-1,0)])*2),lambda i,j:(X(i),Z(j)),nx+1,nz+1,'terre')
    for a,b in (((x0,z0),(x1,z0)),((x1,z0),(x1,z1)),((x1,z1),(x0,z1)),((x0,z1),(x0,z0))): edge(0,[(a[0],y,a[1]),(b[0],y,b[1])])
PL=[(25.3,27.7,20.2,24.8,.45),(25.5,27.7,36.45,38.65,.45)]
for p in PL: planter(*p)
XB0,XB1=19.8,24.8; nb=9; xs=lin(XB0,XB1,.7); TX=tan(radians(12)); ex=[]
for x in xs:
    yb=gnd(x,42)+.004
    for _ in range(5): yb=gt(x,ZB+(S-yb)/TX+.15)
    ex.append([(x,y,ZB+a,0,ny,na) for a,y,na,ny in rounded([(-.15,S),(0,S),((S-yb)/TX,yb),((S-yb)/TX+.2,yb)],[1.2,1.6],3.)])
n=min(map(len,ex)); grid('beton',lambda i,j:ex[i][j][:3],lambda i,j:ex[i][j][3:],lambda i,j:(ex[i][j][0],ex[i][j][2]),len(ex),n,CO,lambda i,j:plan(ex[i][j][0],ex[i][j][2])); zx=ex[0][0][2]
cheek([q[:3] for q in ex[0]],2,-1,lambda z:gnd(XB0,z)-.1); cheek([q[:3] for q in ex[-1]],2,1,lambda z:gnd(XB1,z)-.1)
ZF=fe[0][2]; ZE=17.2; xf=lin(fe[0][0],XS,.9); sm=lambda k:k; FY=[gt(x,ZF) for x in xf]; FY[0]=fe[0][1]
zz=[ZF+(ZE-ZF)*j/6 for j in range(7)]; zz[-1]+=.003; fy_=lambda i,j:FY[i]+(S-FY[i])*sm(j/6); grid('beton',lambda i,j:(xf[i],fy_(i,j),zz[j]),lambda i,j:(0,1,-(S-FY[i])/(ZE-ZF)),lambda i,j:(xf[i],zz[j]),len(xf),7,CO,lambda i,j:plan(xf[i],zz[j])); wall('beton',[(x,y,ZF) for x,y in zip(xf,FY)],low,(0,0,-1))
xk=fe[0][0]; sl=box(XE,ZE,XS-GB,ZB-GB); gone=[box(-3,0,xk,20.2),box(-3,20.2,xk,ZP1),box(-3,ZP1,f16,ZQ1),box(-3,ZQ1,XR1+.5,36),box(-3,36,RP[-1][0],ZB),box(f12,26.2,30,35.8)]
sl=sl.union(box(XS-GB,ZE,XS,26.2)).difference(unary_union(gone))
sl=sl.union(box(xk-.8,20.2,xk+.001,25.)).difference(box(-3,24.5,xe+.45,25.)).difference(box(-3,20.2,XP1+TD*5-.0,24.5))  # up to the last riser
for p in (LA,PD): sl=sl.difference(box(p[0]+.03,p[2]+.03,p[1]-.03,p[3]-.03))
sl=sl.difference(box(LB[0]+.03,LB[2]+.03,LB[1]-.03,41))
for p in PL: sl=sl.difference(box(p[0]+.03,p[2]+.03,p[1]-.03,p[3]-.03))
sl=sl.difference(box(XS-GB,20.,XS,26.2)); sl=shapely.set_precision(sl,1e-6); poly('beton',sl,S,CO)
border([(XS,z,-1,0) for z in lin(20.,26.2,2.)],(0,GB),S); border([(XS,z,-1,0) for z in lin(35.8,ZB,2.)],(0,GB),S)
for a,b in ((RP[-1][0],LB[0]),(LB[1],XB0),(XB1,XS-GB)): border([(x,ZB,0,-1) for x in lin(a,b,2.)],(0,GB),S); wall('banche',[(x,S,ZB) for x in lin(a,b,1.)],low,(0,0,1),CO); edge(0,[(a,S,ZB),(b,S,ZB)])
poly('beton',box(XB0,ZB-GB,XB1,zx),S,CO)
for a,b in ((ZE,26.2),(35.8,ZB)): wall('banche',[(XS,S,z) for z in lin(a,b,1.)],low,(1,0,0),CO)
add('banche',[(XS,FY[-1],ZF),(XS,S,ZE),(XS,low(XS,ZE),ZE),(XS,low(XS,ZF),ZF)],[(1,0,0)]*4,[(ZF,0),(ZE,.2),(ZE,0),(ZF,-.1)],[0,1,2,0,2,3])
edge(0,[(XS,S,20.),(XS,S,26.2)])
# ---------- guard rails, light masts, sign
BXS=[]  # solid boxes that only stop things: centre, size, yaw (local)
def guard(P,hh=1.02):  # galvanised rail along P [(x,y,z)]
    P=[np.array(p,float) for p in P]; s=np.r_[0,np.cumsum([np.linalg.norm(P[i+1]-P[i]) for i in range(len(P)-1)])]; at=lambda q:np.array([np.interp(q,s,[p[k] for p in P]) for k in range(3)]); up=np.array([0,1.,0]); n=max(1,round(s[-1]/1.55))
    for h,r in ((hh,.0212),(.12,.0135)): pipe('galva',[p+up*h for p in P],r,10)
    for i in range(n+1): p=at(s[-1]*i/n); pipe('galva',[p-up*.005,p+up*(hh-.01)],.0212,10,caps=False); q=p; bx('galva',q[0]-.05,q[0]+.05,q[1],q[1]+.008,q[2]-.05,q[2]+.05)
    m=int(s[-1]/.118)
    for i in range(1,m): p=at(s[-1]*i/m); pipe('galva',[p+up*.12,p+up*(hh-.01)],.006,5,caps=False)
    for a,b in zip(P,P[1:]):
        if np.linalg.norm(b-a)<.02: continue
        d_=b-a; BXS.append(((a+b)/2+up*hh/2,(.06,hh+abs(d_[1]),hypot(d_[0],d_[2])),degrees(atan2(d_[0],d_[2]))))
gz=ZB-.13; xg=lambda a,b:[x for x in lin(a,b,20)]
guard([(XW+.13,DK,zW+.15),(XW+.13,DK,gz),(XR0+.1,DK,gz),(5.2,yr(5.2),gz)]); guard([(XS-.13,Q2,26.35),(XS-.13,Q2,35.65)])
def mast(x,z,y,h,yaw):
    for y0,y1,r0,r1 in ((0,h*.5,.057,.048),(h*.5,h,.042,.036)): 
        v=[];n=[];u=[];t=[]
        for i,(yy,r) in enumerate(((y0,r0),(y1,r1))):
            for j in range(15): a=2*pi*j/14; v.append((x+cos(a)*r,y+yy,z+sin(a)*r)); n.append((cos(a),0,sin(a))); u.append((j/14,yy))
        for j in range(14): t+=[[j,j+15,j+1],[j+1,j+15,j+16]]
        add('galva',v,n,u,t)
    bx('galva',x-.11,x+.11,y,y+.015,z-.11,z+.11); bx('galva',x-.05,x+.05,y+h*.5-.02,y+h*.5+.02,z-.05,z+.05,None,.004); BXS.append((np.array([x,y+h/2,z]),(.12,h,.12),0)); LT.append((x,y+h-.1,z,yaw))
    for k in (-1,1):  # two flat heads
        a=radians(yaw+k*38); f=np.array([sin(a),0,cos(a)]); r=np.array([cos(a),0,-sin(a)]); up=np.array([0,1.,0]); tl=(up-.22*f)/np.linalg.norm(up-.22*f); ff=np.cross(r,tl); o=np.array([x,y+h-.06+.03*k,z])+f*.09
        def q8(m,o,l,w_,th_):
            c=[o+ff*i*l+r*j*w_/2+tl*k2*th_ for i in(0,1) for j in(-1,1) for k2 in(0,1)]; F=[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)]; ce=sum(c)/8; v=[];n=[];t=[]
            for q in F: p=[c[i] for i in q]; nn=np.cross(p[1]-p[0],p[2]-p[0]); nn/=np.linalg.norm(nn); nn*=np.sign(nn@(p[0]-ce)); b_=len(v); v+=p; n+=[nn]*4; t+=[[b_,b_+1,b_+2],[b_,b_+2,b_+3]]
            add(m,v,n,[(0,0)]*len(v),t)
        q8('galva',o,.46,.24,.05); q8('lampe',o+ff*.05-tl*.004,.36,.18,.005)
LT=[]; mast(XW+.45,ZB-.45,DK,6.,135.); mast(27.55,38.85-.6,S,6.6,230.)
# ---------- flat pictures laid on the walls: posters, tags, stickers, rust and water. Atlas cells are set in park_tex.py
DC=[]  # cell, centre, right, up, width, height
def deca(cell,p,nrm,w,h_,roll=0.,off=.003):
    n=np.array(nrm,float); n/=np.linalg.norm(n); up=np.array([0,1.,0]) if abs(n[1])<.9 else np.array([0,0,1.]); r=np.cross(n,up); r/=np.linalg.norm(r); up=np.cross(n,r)*1.; up*=np.sign(up@np.array([0,1,.001])); a=radians(roll); r2=r*cos(a)+up*sin(a); u2=-r*sin(a)+up*cos(a); o=np.array(p,float)+n*off
    x0,y0,x1,y1=CELL[cell]; v=[o-r2*w/2-u2*h_/2,o+r2*w/2-u2*h_/2,o+r2*w/2+u2*h_/2,o-r2*w/2+u2*h_/2]; add('tags',v,[n]*4,[(x0,1-y1),(x1,1-y1),(x1,1-y0),(x0,1-y0)],[0,1,2,0,2,3])
g8=lambda x,y,w=1,h=1:(x/8,y/8,(x+w)/8,(y+h)/8)
CELL=dict(tag0=g8(0,0,3,1.5),tag1=g8(3,0,2.5,1.5),tag2=g8(5.5,0,2.5,1.5),tag3=g8(0,1.5,2,1.5),tag4=g8(2,1.5,2,1.5),piece=g8(4,1.5,4,1.75),post0=g8(0,3.25,1.25,1.75),post1=g8(1.25,3.25,1.25,1.75),post2=g8(2.5,3.25,1.25,1.75),regle=g8(3.75,3.25,1,2.25),drain=g8(5,3.5,1,1),st0=g8(6,3.5,.5,.5),st1=g8(6.5,3.5,.5,.5),st2=g8(7,3.5,.5,.5),st3=g8(7.5,3.5,.5,.5),st4=g8(6,4,.5,.5),st5=g8(6.5,4,.5,.5),st6=g8(7,4,1,.5),rust0=g8(0,5.75,.75,2),rust1=g8(.75,5.75,.75,2),rust2=g8(1.5,5.75,1,2),eau0=g8(2.5,5.75,1.5,2),eau1=g8(4,5.75,1.5,2),eau2=g8(5.5,5.75,1.5,2),ring=g8(7,5.75,1,1),moss=g8(7,6.75,1,1),cire=g8(5,4.62,3,.88))
rs=np.random.RandomState(11); w_n,w_s,w_e,w_w=(0,0,1),(0,0,-1),(1,0,0),(-1,0,0)
deca('drain',(AX,DK-DA,AZ),(0,1,0),.32,.32,0,.0025)
# west wall (towards the terrace), 28.5 to 39
deca('piece',(XW,1.0,33.9),w_w,3.6,1.55,1); deca('tag0',(XW,.55,30.1),w_w,1.5,.72,4); deca('tag3',(XW,1.35,31.),w_w,.62,.46,-3); deca('tag4',(XW,.2,36.9),w_w,.8,.6,3); deca('post0',(XW,1.0,37.6),w_w,.6,.84,.6); deca('post1',(XW,1.01,38.25),w_w,.6,.84,-.8)
# back wall
deca('tag1',(-15.4,.75,ZB),w_n,1.7,1.0,3); deca('tag2',(-11.2,.55,ZB),w_n,1.5,.9,-2); deca('tag0',(-7.5,.95,ZB),w_n,2.,.98,2); deca('post2',(-3.6,.75,ZB),w_n,.6,.84,.7); deca('post0',(-2.95,.76,ZB),w_n,.6,.84,-.5); deca('post1',(-2.3,.75,ZB),w_n,.6,.84,.4); deca('tag4',(.6,.45,ZB),w_n,.9,.68,4)
# behind the small quarter pipe
deca('tag2',(XS,.72,28.9),w_e,1.8,1.05,2); deca('tag1',(XS,.6,32.4),w_e,1.5,.9,-3); deca('post2',(XS,.68,34.6),w_e,.6,.84,.5); deca('post1',(XS,.69,35.25),w_e,.6,.84,-.6); deca('tag3',(26.9,.65,26.2),w_s,.7,.52,3); deca('tag4',(26.7,.6,35.8),w_n,.7,.52,-4)
deca('tag3',(.9,.75,ZP1),w_n,.75,.56,4); deca('tag1',(3.4,.62,ZP1),w_n,.8,.48,-4)
# rust under bolts and pipes, water under edges
for k in range(26): x=XW+.4+k*.78+rs.uniform(-.2,.2); y=yr(x) if x>XR0-.3 else DK; hh=min(1.7,y-gnd(x,ZB))*rs.uniform(.55,1); w=rs.uniform(.35,.9); (deca(f'eau{rs.randint(3)}',(x,y-hh/2-.005,ZB),w_n,w,hh,0,.002) if x<5.6 else 0)
for z in np.arange(29.,38.7,.85): hh=rs.uniform(.8,1.7); deca(f'eau{rs.randint(3)}',(XW,DK-hh/2-.005,z+rs.uniform(-.2,.2)),w_w,rs.uniform(.4,.9),hh,0,.002)
for z in np.arange(26.7,35.6,1.): hh=rs.uniform(.6,1.2); deca(f'eau{rs.randint(3)}',(XS,Q2-hh/2-.005,z+rs.uniform(-.2,.2)),w_e,rs.uniform(.4,.9),hh,0,.002)
for x in np.arange(-1.5,4.4,.9): hh=rs.uniform(.4,.9); y=ky(x); deca(f'eau{rs.randint(3)}',(x,y-hh/2-.005,ZP1),w_n,rs.uniform(.4,.7),hh,0,.002)
for x in np.arange(-1.6,5.4,.9): hh=min(.9,lb(x)-S)*rs.uniform(.6,1.); deca(f'eau{rs.randint(3)}',(x,lb(x)-hh/2-.01,ZQ1+.008),w_s,rs.uniform(.4,.8),max(.1,hh),0,.002)
for i in range(7): x=XW+.13+ (XR0+.1-XW-.13)*i/6.; deca(f'rust{i%2}',(x,DK-.42,ZB),w_n,.16,.8,0,.004)
for z in (28.65,31.9,35.2,38.6): deca(f'rust{rs.randint(2)}',(XW,DK-.4,z),w_w,.17,.75,0,.004)
for z in (26.4,29.4,32.6,35.6): deca(f'rust{rs.randint(2)}',(XS,Q2-.3,z),w_e,.14,.55,0,.004)
for p in ((x0+.35,S,FRL[2]),((x0+x1)/2,S,FRL[2]),(x1-.35,S,FRL[2]),(XP1-.55,M,zr),(xe+.5,S,zr)): deca('ring',p,(0,1,0),.34,.34,rs.uniform(0,360),.0022)
for z,hh in ((LA[2],LA[4]),): 
    for x in (13.7,15.4,16.6): deca('st%d'%rs.randint(6),(x,S+.17,z-.0015),w_s,.09,.09,rs.uniform(-20,20))
deca('st6',(LB[0]+2.2,S+.2,LB[2]-.0015),w_s,.2,.1,4); deca('st2',(LB[0]+5.6,S+.24,LB[2]-.0015),w_s,.1,.1,-9)
# wax and rubber rubbed along the ledges, on top and down the face
def waxed(xa,xb,z,y,s,up_=.13,dn=.10,k0=.052):
    x=xa
    while x<xb-.3: l=min(xb-x,rs.uniform(1.3,2.4)); deca('cire',(x+l/2,y,z+s*(k0+up_/2)),(0,1,0),l,up_*rs.uniform(.8,1.3),180 if s>0 else 0,.0021); deca('cire',(x+l/2,y-k0-dn/2,z),(0,0,-s),l,dn*rs.uniform(.8,1.4),180,.0021); x+=l*rs.uniform(.92,1.05)
waxed(LA[0]+.15,LA[1]-.15,LA[2],S+LA[4],1); waxed(LA[0]+.4,LA[1]-.4,LA[3],S+LA[4],-1); waxed(LB[0]+.4,LB[1]-.5,LB[2],S+LB[4],1); waxed(XP1-1.1,XP1-.05,24.5,M+ho,1,k0=.01); waxed(PD[0]+.3,PD[1]-.3,PD[2],S+PD[4],1,.10,.05,.008); waxed(PD[0]+.3,PD[1]-.3,PD[3],S+PD[4],-1,.10,.05,.008)
# the sign at the way in
px,pz=27.45,15.7; yb_=S-.02; pipe('galva',[(px,yb_,pz-.24),(px,yb_+2.05,pz-.24)],.024,10); pipe('galva',[(px,yb_,pz+.24),(px,yb_+2.05,pz+.24)],.024,10); bx('noir_mat',px-.012,px+.004,yb_+.75,yb_+2.,pz-.31,pz+.31,None,.002); deca('regle',(px-.012,yb_+1.375,pz),w_w,.55,1.2375,0,.002); BXS.append((np.array([px,yb_+1.,pz]),(.08,2.1,.62),0))
for i,(q,h_) in enumerate((((XW+.45,DK+1.3,ZB-.45),0),((27.55,S+1.45,38.25),0))): 
    for k in range(4): a=rs.uniform(0,360); v=np.array([sin(radians(a)),0,cos(radians(a))]); deca('st%d'%rs.randint(6),np.array(q)+v*.053+np.array([0,rs.uniform(-.35,.45),0]),v,.07,.07,rs.uniform(-15,15),.003)
# ---------- weeds in the joints at the foot, grasses in the planters: small crossed cards
def tuft(cell,x,y,z,w,h_,k,tilt=.0,yaw=None):
    x0,x1=cell/4,(cell+1)/4
    for i in range(k):
        a=(rs.uniform(0,pi) if yaw is None else yaw)+pi*i/k; r=np.array([cos(a),0,sin(a)]); l=np.array([-sin(a),0,cos(a)])*tilt*h_*(1 if i%2 else -1); o=np.array([x,y-.012,z]); v=[o-r*w/2,o+r*w/2,o+r*w/2+l+np.array([0,h_,0]),o-r*w/2+l+np.array([0,h_,0])]; add('herbe',v,[(r[2]*.3,1,-r[0]*.3)]*4,[(x0+.004,.004),(x1-.004,.004),(x1-.004,.996),(x0+.004,.996)],[0,1,2,0,2,3])
def weeds(a,b,n,out,yb=gnd,big=1.):
    for _ in range(n):
        k=rs.rand(); k=k+.12*sin(k*19); x=a[0]+(b[0]-a[0])*k+out[0]*rs.uniform(.0,.05); z=a[1]+(b[1]-a[1])*k+out[1]*rs.uniform(0,.05); c=rs.choice(3,p=[.45,.3,.25]); s=rs.uniform(.5,1.)*big; tuft(c,x,yb(x,z),z,(.26,.2,.24)[c]*s,(.15,.24,.12)[c]*s,3 if c!=2 else 2,.25)
weeds((XW,zW),(XW,ZB),62,(-1,0)); weeds((XW,ZB),(LB[0],ZB),110,(0,1)); weeds((LB[0],ZB),(XB0,ZB),40,(0,1)); weeds((XB1,ZB),(XS,ZB),14,(0,1)); weeds((XS,20),(XS,ZB),66,(1,0)); weeds((XE+3,ZP1),(XP1,ZP1),7,(0,1),lambda x,z:S,.7); weeds((XB0,ZB),(XB0,41.5),8,(-1,0)); weeds((XB1,ZB),(XB1,41.5),8,(1,0)); weeds((26.,35.8),(XS,35.8),6,(0,1),lambda x,z:S,.8); weeds((26.,26.2),(XS,26.2),6,(0,-1),lambda x,z:S,.8)
for p in PL:
    for _ in range(int((p[1]-p[0])*(p[3]-p[2])*9)): x,z=rs.uniform(p[0]+.42,p[1]-.42),rs.uniform(p[2]+.42,p[3]-.42); s=rs.uniform(.6,1.1); tuft(3,x,S+p[4]-.06,z,.62*s,.72*s,3,.12)
    for _ in range(14): x,z=rs.uniform(p[0]+.36,p[1]-.36),rs.uniform(p[2]+.36,p[3]-.36); tuft(rs.randint(3),x,S+p[4]-.07,z,.24,.17,2,.2)
# ---------- things taken from the city's kit: name, place, yaw, size, foot above the ground at y
PT=[('jeune2',26.5,S+.36,21.5,40.,.72),('jeune0',26.4,S+.36,23.7,200.,.64),('jeune1',26.6,S+.36,37.55,90.,.7),('banc',XW+1.25,DK,37.75,45.,1.),('banc',27.25,S,19.05,-90.,1.),('corbeille',27.45,S,17.35,-90.,1.),('corbeille',-20.9,None,31.,90.,1.)]
PT=[(n,x,gnd(x,z) if y is None else y,z,a,k) for n,x,y,z,a,k in PT]
SP=[('Skatepark',9.6,17.2,-58.),('Flat',9.,31.,-90.),('Deck drop-in',AX,37.75,180.),('Bowl',AX,AZ,180.),('Stairs run-up',-5.2,22.3,90.),('Ledge line',7.9,17.25,90.)]
# ---------- write
wv=lambda P:np.array([W(*p) for p in P],float).reshape(-1,3)
yw=np.array(BW)[...,:3]
def out():
    b=bytearray(); I=lambda v:b.extend(struct.pack('<i',v)); St=lambda s:(I(len(s.encode())),b.extend(s.encode())); A=lambda a,t:b.extend(np.asarray(a,t).tobytes()); tot=0
    I(len(G))
    for m,g_ in G.items():
        St(m); v=wv(g_.v); n=wv(g_.n); I(len(v)); I(3*len(g_.t)); A(v,'<f4'); A(n,'<f4'); A(g_.u,'<f4'); I(1 if m=='beton' else 0); 
        if m=='beton': A(g_.w,'<f4')
        A(np.array(g_.t).ravel(),'<i4'); tot+=len(g_.t); print(f'{m:9s} {len(v):6d} points {len(g_.t):6d} triangles')
    I(len(K))
    for m,k in K.items():
        v=wv(k.v); q,ix=np.unique(np.round(v,5),axis=0,return_inverse=True); t=ix.ravel()[np.array(k.t)]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; St(m); I(len(q)); I(3*len(t)); A(q,'<f4'); A(t.ravel(),'<i4'); print('collider',m,len(q),len(t))
    I(len(EG))
    for k,P in EG: I(k); I(len(P)); A(wv(P),'<f4')
    I(len(BXS))
    for c,z,a in BXS: A(W(*c),'<f4'); A(z,'<f4'); A([a+YAW],'<f4')
    I(len(PT))
    for n,x,y,z,a,k in PT: St(n); A(W(x,y,z),'<f4'); A([a+YAW,k],'<f4')
    I(len(SP))
    for n,x,z,a in SP: St(n); y=DK if n in('Deck drop-in','Stairs run-up') else DK-DA if n=='Bowl' else S; A(W(x,y,z),'<f4'); A([(a+YAW)%360],'<f4')
    I(len(LT))
    for x,y,z,a in LT: A(W(x,y,z),'<f4'); A([a+YAW],'<f4')
    open(OUT,'wb').write(b); print('triangles',tot,'file KB',len(b)>>10,'edges',len(EG),'lip',round(LL,2),'wall height',round(H0,3),'neck half',round(FX-FR,2),'foot of quarters',f16,f12)
out()
np.savez(NPZ,PX=PX,A=(AW,AH),P0=(PX0,PZ0),SX=SX,strips=np.array([(s[1],s[2],s[3]) for s in strips]),names=np.array([s[0] for s in strips]),LP=np.array(LP),LS=np.array(LS),BS=np.array(BS),H0=H0,S=(S,DK,M,Q2),AB=(AX,AZ,AR,BZ,BR),W=(XW,XE,ZB,XP0,XP1,ZP1,ZQ1,XS,xk,ZF,ZE,zx),feet=(f16,f12),LA=LA,LB=LB,PD=PD,FRL=FRL,PL=np.array(PL),XB=(XB0,XB1),stair=(Z0,Z1,xe),slab=np.array([np.array(q.exterior.coords)[:3] for g_ in ([sl] if sl.geom_type=='Polygon' else sl.geoms) for q in shapely.constrained_delaunay_triangles(g_).geoms]))
