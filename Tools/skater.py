# Dresses the skater: loose tee, straight trousers, beanie and low suede shoes over the "Adventure Character" body.
import bpy,bmesh,math,sys,os,numpy as np,mathutils
from mathutils.bvhtree import BVHTree
from numpy import interp
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G=os.path.expanduser('~/vibecoding/Gloamreach/Assets/ThirdParty/Adventure_Character/')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=G+'Mesh/Man_Mesh.FBX'); O=bpy.data.objects; arm=O['Armature']
keep={'Man_Head_Mesh':'tete','Man_Eyes_Mesh':'yeux','Man_Jaw_Mesh':'bouche','Man_Body_Mesh':'corps','Man_Pants_Mesh':'pantalon','Man_Arms_Mesh':'bras','Man_Shoes_Mesh':'old'}
for o in list(O):
    if o.type=='MESH':
        if o.name not in keep: O.remove(o)
        else: o.name=keep[o.name]
for m in list(bpy.data.materials): pass
def mat(n):
    return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def setm(o,*n):
    o.data.materials.clear(); [o.data.materials.append(mat(x)) for x in n]
def arr(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def put(o,a): o.data.vertices.foreach_set('co',a.ravel()); o.data.update()
def nor(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('normal',a); return a.reshape(-1,3)
def mw(o): return o.matrix_world
for o in O:
    if o.type=='MESH': 
        mtx=np.array(o.matrix_world); a=arr(o); 
def smooth(o,f,it,sel=None):
    """Laplacian smoothing over edges, optionally weighted per vertex."""
    e=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); a=arr(o); n=len(a); w=np.ones(n) if sel is None else sel
    # weld split vertices so seams do not open
    k=np.round(a,5); _,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel(); m=inv.max()+1; e=inv[e]; e=np.unique(np.sort(e,1),axis=0); b=np.zeros((m,3)); b[inv]=a; ww=np.zeros(m); ww[inv]=w; dg=np.bincount(e.ravel(),minlength=m)
    for _ in range(it):
        s=np.zeros((m,3)); np.add.at(s,e[:,0],b[e[:,1]]); np.add.at(s,e[:,1],b[e[:,0]]); b+=(s/np.maximum(dg,1)[:,None]-b)*(f*ww)[:,None]
    put(o,b[inv]); return inv,b
def wnor(o,inv):
    n=nor(o); m=inv.max()+1; s=np.zeros((m,3)); np.add.at(s,inv,n); s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-9; return s[inv]
def hang(Q):
    Q=Q.copy()
    for a_ in range(48):
        g=Q[a_]>0; Q[a_]=np.interp(np.arange(40),np.arange(40)[g],Q[a_][g]) if g.any() else .15
    P=np.maximum(Q,Q.mean(1,keepdims=True))
    for j in range(38,-1,-1): P[:,j]=np.maximum(P[:,j],P[:,j+1]-.004)      # going down it never tucks back in
    for _ in range(14): P[:,1:-1]=(P[:,:-2]+2*P[:,1:-1]+P[:,2:])/4; P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
    return np.maximum(P,Q-.006)
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
S=float(np.array(O['tete'].matrix_world)[0,0]); print('scale',S,[ (o.name,tuple(o.matrix_world.translation),tuple(o.scale)) for o in O if o.type=='MESH'][:2])
rz=lambda a:a@np.array(O['tete'].matrix_world)[:3,:3].T; irz=lambda a:a@np.linalg.inv(np.array(O['tete'].matrix_world)[:3,:3]).T
# --- trousers: straighter from the knee, long enough to break on the shoe
o=O['pantalon']; setm(o,'pantalon'); z=rz(arr(o))[:,2]; inv,_=smooth(o,.6,60,.12+.88*sm(.62,.34,z)); a=rz(arr(o)); n=rz(wnor(o,inv)); n/=np.linalg.norm(n,axis=1,keepdims=True); z=a[:,2]; lo=z.min(); q=np.where(a[:,0]>0,1,-1); leg=z<.62; r=a.copy()
for s_ in(-1,1):
    m_=leg&(q==s_); zz=z[m_]; bins=np.linspace(lo,.62,14); cx=np.array([[a[m_][np.abs(zz-b_)<.04][:,0].mean(),(a[m_][np.abs(zz-b_)<.04][:,1].min()+a[m_][np.abs(zz-b_)<.04][:,1].max())/2] for b_ in bins]); cc=np.stack([interp(zz,bins,cx[:,0]),interp(zz,bins,cx[:,1])],1); dv=a[m_][:,:2]-cc; rr=np.linalg.norm(dv,axis=1); th=np.arctan2(dv[:,1],dv[:,0]); target=.078+.012*sm(.45,.12,zz)+.016*np.cos(th*2+np.pi)*0; f_=sm(.60,.36,zz); outer=np.maximum(rr,.045); nr=outer*(1-f_)+f_*(target*(1+.10*np.abs(np.sin(th)))-(rr<.05)*.006); fold=np.sin(zz*62+np.sin(th*2+s_)*1.7)*.0055*sm(.34,.12,zz)*(.4+.6*np.sin(th+.6)**2); a[m_,:2]=cc+dv/np.maximum(rr,1e-4)[:,None]*(nr+fold)[:,None]
up_=~leg; a[up_]+=n[up_]*(.006+.004*sm(1.0,.8,z[up_]))[:,None]; a[:,2]-=.052*sm(.34,.08,z); put(o,irz(a)); smooth(o,.4,3)
# --- tee: a clean boxy pattern (torso and two sleeves), draped over the body by a cloth simulation
src=O['corps']; hv=arr(O['tete'])@np.array(O['tete'].matrix_world)[:3,:3].T; nk=hv[(hv[:,2]>1.545)&(hv[:,2]<1.575)&(np.abs(hv[:,0])<.09)]; nc=np.array([0,(nk[:,1].min()+nk[:,1].max())/2]); rx,ry=np.ptp(nk[:,0])/2+.014,np.ptp(nk[:,1])/2+.014; print('neck',nc,rx,ry)
ARMO=np.array([.177,.097,1.495]); ARMD=np.array([.196,.022,-.231]); ARMD/=np.linalg.norm(ARMD)
bm=bmesh.new(); ZK=[.78,.88,1.0,1.12,1.24,1.34,1.42,1.48,1.525,1.56,1.60,1.64]; W_=[.238,.236,.232,.226,.226,.226,.224,.214,.180,.128,.092,.085]; Dp=[.170,.168,.165,.158,.163,.172,.170,.155,.128,.104,.086,.080]; Cy=[.004,.010,.022,.022,.022,.026,.034,.046,.056,.06,.06,.06]; NR=72; zz=np.linspace(.78,1.64,60); rows=[]
for z_ in zz:
    w,d_,c_=interp(z_,ZK,W_),interp(z_,ZK,Dp),interp(z_,ZK,Cy); r=[]
    for i in range(NR):
        q=2*math.pi*i/NR; cs,sn=math.cos(q),math.sin(q); r.append(bm.verts.new((w*np.sign(cs)*abs(cs)**.80,c_+d_*np.sign(sn)*abs(sn)**.86,z_)))
    rows.append(r)
for j in range(len(rows)-1):
    for i in range(NR): bm.faces.new((rows[j][i],rows[j][(i+1)%NR],rows[j+1][(i+1)%NR],rows[j+1][i]))
bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
for sx in(-1,1):
    ax_=ARMD*np.array([sx,1,1]); o_=ARMO*np.array([sx,1,1]); u_=np.cross(ax_,[0,1,0]); u_/=np.linalg.norm(u_); v_=np.cross(ax_,u_); rr=[]
    for s_ in np.linspace(-.07,.31,20):
        rad_=interp(s_,[-.07,0,.08,.31],[.080,.099,.098,.102]); rr.append([bm.verts.new(tuple(o_+ax_*s_+(u_*math.cos(q)*rad_*1.04+v_*math.sin(q)*rad_*.95))) for q in np.linspace(0,2*math.pi,33)[:-1]])
    for j in range(19):
        for i in range(32): bm.faces.new((rr[j][i],rr[j][(i+1)%32],rr[j+1][(i+1)%32],rr[j+1][i]))
    bm.faces.new(rr[0][::-1]); bm.faces.new(rr[-1])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); m_=bpy.data.meshes.new('tee'); bm.to_mesh(m_); bm.free(); o=bpy.data.objects.new('tee',m_); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=o; o.select_set(True)
VX=.0155; m_.remesh_voxel_size=VX; bpy.ops.object.voxel_remesh(); smooth(o,.6,10)
def sarm(p): return float(np.dot(np.array([abs(p[0]),p[1],p[2]])-ARMO,ARMD))
def dax(p): q=np.array([abs(p[0]),p[1],p[2]])-ARMO; return float(np.linalg.norm(q-ARMD*np.dot(q,ARMD)))
bm=bmesh.new(); bm.from_mesh(o.data)
def cut(co,no,sel):
    vs=[v for v in bm.verts if sel(v.co)]; S_=set(vs); fs=[f for f in bm.faces if all(v in S_ for v in f.verts)]; es=[e for e in bm.edges if e.verts[0] in S_ and e.verts[1] in S_]; bmesh.ops.bisect_plane(bm,geom=vs+es+fs,plane_co=co,plane_no=no,clear_outer=True,clear_inner=False,dist=.0008)
cut((0,0,.862),(0,0,-1),lambda c:c.z<1.1)
for sx in(-1,1): d3=ARMD*np.array([sx,1,1]); cut(tuple(ARMO*np.array([sx,1,1])+d3*.255),tuple(d3),lambda c:c.x*sx>.22 and sarm(c)>.12 and dax(c)<.16)
cut((0,nc[1],1.588),(0,-.30,1),lambda c:c.z>1.40 and abs(c.x)<.17)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0035); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS'); bm.to_mesh(o.data); bm.free()
# unfold: front and back halves by arc length with the seam under the arm, sleeves on their own patch. 1 unit = 1.6 m
uvl=o.data.uv_layers.new(name='UVMap'); a=arr(o); SA=np.array([sarm(p) for p in a]); arc=np.zeros(len(a)); phi=np.arctan2(np.abs(a[:,0])/.226,np.abs(a[:,1]-.02)/.165); arc=np.sign(a[:,0])*phi*.215
for pl in o.data.polygons:
    pl.use_smooth=True; vi=list(pl.vertices); c_=a[vi].mean(0); sl=SA[vi].mean()>.035 and abs(c_[0])>.19; bk=c_[1]>.02
    for li in pl.loop_indices:
        k_=o.data.loops[li].vertex_index; p=a[k_]
        if sl:
            sx=np.sign(c_[0]); d3=ARMD*np.array([sx,1,1]); u_=np.cross(d3,[0,1,0]); u_/=np.linalg.norm(u_); v_=np.cross(d3,u_); r_=p-ARMO*np.array([sx,1,1]); th_=math.atan2(r_@v_,r_@u_); rc=c_-ARMO*np.array([sx,1,1]); tc=math.atan2(rc@v_,rc@u_); th_=tc+(th_-tc+math.pi)%(2*math.pi)-math.pi; uvl.data[li].uv=(.94+SA[k_]*.217,.25+th_*.095/1.6+(0 if sx>0 else .4))
        else: uvl.data[li].uv=((.72 if bk else .24)+(-arc[k_] if bk else arc[k_])/1.6,(p[2]-.78)/1.6+.02)
# the body it hangs on
col=src.copy(); col.data=src.data.copy(); bpy.context.collection.objects.link(col); col.modifiers.clear(); col.parent=None; col.data.transform(O['tete'].matrix_world); col.matrix_world=mathutils.Matrix.Identity(4); bm=bmesh.new(); bm.from_mesh(col.data); pm=O['pantalon'].data.copy(); pm.transform(O['pantalon'].matrix_world); bm.from_mesh(pm); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<.72 or v.co.z>1.70],context='VERTS'); bm.to_mesh(col.data); bm.free(); col.name='col_'; bpy.context.view_layer.objects.active=col; bpy.ops.object.select_all(action='DESELECT'); col.select_set(True)
def fit(ob,body,gap,it=14):
    """Moves cloth off the body; the push is spread over neighbours so it stays smooth."""
    bv=BVHTree.FromPolygons([v.co[:] for v in body.data.vertices],[q.vertices[:] for q in body.data.polygons]); e=np.empty(len(ob.data.edges)*2,int); ob.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); dg=np.bincount(e.ravel(),minlength=len(ob.data.vertices))[:,None]
    for k in range(it):
        a=arr(ob); D=np.zeros_like(a); c=0
        for i,p in enumerate(a):
            h=bv.find_nearest(mathutils.Vector(p),.08)
            if h[0] is None: continue
            nn=np.array(h[1]); d=float(np.dot(p-np.array(h[0]),nn)); 
            if d<gap: D[i]=nn*(gap-d+.001); c+=1
        if c==0: break
        S_=D.copy()
        for _ in range(4): q=np.zeros_like(D); np.add.at(q,e[:,0],S_[e[:,1]]); np.add.at(q,e[:,1],S_[e[:,0]]); q/=np.maximum(dg,1); S_=np.where(np.linalg.norm(D,axis=1,keepdims=True)>np.linalg.norm(q,axis=1,keepdims=True),D,q*.9)
        put(ob,a+S_)
    print('fit: still inside',c)
dm=col.modifiers.new('d','DECIMATE'); dm.ratio=.35; bpy.ops.object.modifier_apply(modifier='d'); fit(o,col,.011); smooth(o,.4,2)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
cm=col.modifiers.new('c','COLLISION'); col.collision.thickness_outer=.004; col.collision.cloth_friction=12
cl=o.modifiers.new('cloth','CLOTH'); cs_=cl.settings; cs_.quality=5; cs_.mass=.18; cs_.air_damping=1.2; cs_.tension_stiffness=22; cs_.compression_stiffness=22; cs_.shear_stiffness=10; cs_.bending_stiffness=.35; cs_.tension_damping=8; cl.collision_settings.collision_quality=2; cl.collision_settings.distance_min=.004; cl.collision_settings.use_self_collision=False; cl.collision_settings.self_distance_min=.004; sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=70; cl.point_cache.frame_end=70
import time; t0_=time.time()
for f_ in range(1,46):
    sc.frame_set(f_); f_%5==0 and print("cloth frame",f_,round(time.time()-t0_,1),flush=True)
dg_=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg_); me_=bpy.data.meshes.new_from_object(ev); o.modifiers.clear(); o.data=me_; O.remove(col); smooth(o,.35,2); a=arr(o); print('tee verts',len(a),'z',a[:,2].min().round(3),a[:,2].max().round(3))
# even out the cut edges along their own loops
bm=bmesh.new(); bm.from_mesh(o.data); bd_=[v for v in bm.verts if v.is_boundary]; nb_={v:[e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in bd_}
for _ in range(10):
    q_={v:v.co*.4+sum((x.co for x in nb_[v]),mathutils.Vector())*(.6/max(len(nb_[v]),1)) for v in bd_}
    for v,c in q_.items(): v.co=c
bm.to_mesh(o.data); bm.free()
# collar band from the neck opening
bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); lp=np.array([v.co[:] for v in bm.verts if v.is_boundary and v.co.z>1.45 and abs(v.co.x)<.16]); cc=lp.mean(0); an=np.arctan2(lp[:,1]-cc[1],lp[:,0]-cc[0]); od=np.argsort(an); an=an[od]; lp=lp[od]; NA=64; tg=np.linspace(-np.pi,np.pi,NA,endpoint=False); LP=np.stack([np.interp(tg,np.r_[an-2*np.pi,an,an+2*np.pi],np.tile(lp[:,k],3)) for k in range(3)],1)
for _ in range(4): LP=(LP*2+np.roll(LP,1,0)+np.roll(LP,-1,0))/4
out=np.stack([np.cos(tg),np.sin(tg),np.zeros(NA)],1); CR=[[tuple(LP[i]+out[i]*e+np.array([0,0,f])) for i in range(NA)] for e,f in((.0125,-.0085),(.0125,-.0055),(.0065,.0045),(.0005,.0100),(-.004,.0095),(-.0035,.003),(.002,-.008))]
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
h=O['tete']; mx=np.array(h.matrix_world)[:3,:3]; bm=bmesh.new(); bm.from_mesh(h.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if (lambda w:w[2]<1.44 or (w[2]<1.55 and math.hypot(w[0]/rx,(w[1]-nc[1])/ry)>1.0))(np.array(v.co)@mx.T)],context='VERTS'); bm.to_mesh(h.data); bm.free()
# --- beanie
h=O['tete']; setm(h,'peau'); a=rz(arr(h)); top=a[:,2].max(); c=np.array([0,a[a[:,2]>top-.10][:,1].mean(),top-.105]); me=h.data; bv=BVHTree.FromPolygons([mathutils.Vector(v) for v in a],[p.vertices[:] for p in me.polygons]); nu,nv=56,22; V=[];U=[]
def rad(az,el):
    d_=mathutils.Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))); r=bv.ray_cast(mathutils.Vector(c)+d_*.4,-d_,.4); return (.4-r[3]) if r[0] is not None else .1
rows=[]
for j in range(nv+1):
    t=j/nv; row=[]
    for i in range(nu):
        az=2*math.pi*i/nu; front=-math.sin(az); base=.13-.30*max(0,-front)-.02*abs(math.cos(az)); el=base+(math.pi/2-base)*t; r=rad(az,el); ex=.0105+.012*t*(1-t)*4*(.5+.5*max(0,-front)); r+=ex; p=c+np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)])*r; p[2]+=.018*sm(.55,1.,t); p[1]+=.014*sm(.5,1.,t); row.append(p)
    rows.append(row)
R=np.array(rows); 
for _ in range(3): R[1:-1]=R[1:-1]*.5+(R[:-2]+R[2:])*.25; R=R*.6+(np.roll(R,1,1)+np.roll(R,-1,1))*.2
ct=R.mean(1,keepdims=True); cuff=[]
for t,ofs in ((.34,.001),(.34,.0085),(.25,.0105),(.12,.0105),(.02,.0105),(-.03,.006),(-.03,-.004),(.05,-.006)):
    k=t*nv; k0=int(max(0,min(nv-1,math.floor(k)))); f=k-k0; r=R[k0]*(1-f)+R[k0+1]*f; dd=r-c; dd[:,2]*=.25; dd/=np.linalg.norm(dd,axis=1,keepdims=True); cuff.append(r+dd*ofs)
def grid(name,rows,mt,bone,uvs,close=True):
    rows=np.array(rows); J,I=rows.shape[:2]; bm=bmesh.new(); vs=[[bm.verts.new(p) for p in r] for r in rows]; uv=bm.loops.layers.uv.new('UVMap')
    for j in range(J-1):
        for i in range(I if close else I-1):
            i2=(i+1)%I; f=bm.faces.new((vs[j][i],vs[j][i2],vs[j+1][i2],vs[j+1][i])); f.smooth=True
            for l,(jj,ii) in zip(f.loops,((j,i),(j,i+1),(j+1,i+1),(j+1,i))): l[uv].uv=(ii/I*uvs[0],jj/(J-1)*uvs[1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); m=bpy.data.meshes.new(name); bm.to_mesh(m); o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o); setm(o,mt); g=o.vertex_groups.new(name=bone); g.add(range(len(m.vertices)),1,'REPLACE'); return o
coll=grid('col',CR,'cote','spine_03',(40,.2))
beanie=grid('bonnet',R,'maille','head',(7,3)); cuffo=grid('revers',cuff,'maille','head',(7,1.4))
# --- shoes
old=O['old']; a=rz(arr(old)); objs=[]
for side in ('l','r'):
    q=a[(a[:,0]>0)==(side=='l')]; q=q[q[:,2]<.09]; x0=(q[:,0].min()+q[:,0].max())/2; y0,y1=q[:,1].max(),q[:,1].min(); L=(y0-y1)*.985; yh=y0-.004; sg=1 if side=='l' else -1; nt,na=44,26; up=[];so=[]
    toeang=math.atan2(q[q[:,1]<y1+.06][:,0].mean()-q[q[:,1]>y0-.06][:,0].mean(),L)
    def hw(t): # half widths: outer, inner
        e=min(1,(t/.14))**.5 if t<.14 else 1; f=math.sqrt(max(0,1-((t-.74)/.26)**2)) if t>.74 else 1; mid=.0335+.0165*sm(.25,.72,np.array(t)); return float(mid*e*f)+.0005,float((mid-.006*sm(.3,.5,np.array(t))*(1-sm(.55,.75,np.array(t))))*e*f)+.0005
    def hh(t): # upper height above the sole
        return float(.074+.012*sm(.25,.0,np.array(t))-(.074-.036)*sm(.40,.80,np.array(t)))*(math.sqrt(max(0.02,1-max(0,(t-.86)/.14)**2)))
    def pos(t,x,z):
        yy=yh-L*t; xx=x0+(x*sg)+math.tan(toeang)*(t-.5)*L*.9; return (xx,yy,z)
    for i in range(nt+1):
        t=1-(1-i/nt)**1.0; wo,wi=hw(t); H=hh(t); toe=.010*sm(.8,1.,np.array(t)); r=[]
        for k in range(na+1):
            b=math.pi*k/na; cs,sn=math.cos(b),math.sin(b); w=(wo if cs>0 else wi)*.965; x=w*np.sign(cs)*abs(cs)**.62*(1-.26*max(0,sn-.45)*(1.6 if t<.45 else .5)); r.append(pos(t,x,.022+float(toe)+H*max(0,sn)**.72))
        up.append(r); rs=[]
        for (ox,z) in ((-.004,0),(.0015,.002),(.003,.012),(.0028,.024),(-.0005,.027)):
            rs.append((ox,z))
        so.append((t,wo,wi,float(toe)))
    # sole: ring loft around the outline
    ring=[(t,1,w,x,tt) for t,w,x,tt in so]+[(t,-1,x,w,tt) for t,w,x,tt in so[::-1]]; rows=[]
    for ox,z in ((-.012,.0005),(-.002,0),(.0018,.003),(.003,.012),(.0028,.024),(-.001,.0275),(-.012,.0275)): rows.append([pos(min(1,max(0,t))+(ox/L*(1 if t>.5 else -1) if w<.012 else 0),(w+ox)*s if w+ox>0 else 0,z+tt*(1 if z<.01 else .7)) for t,s,w,x,tt in ring])
    u=grid('dessus_'+side,up,'daim','foot_'+side,(1,1),False); s=grid('semelle_'+side,rows,'gomme_blanche','foot_'+side,(12,1)); bot=s.data
    bm=bmesh.new(); bm.from_mesh(bot); be=[e for e in bm.edges if e.is_boundary]; bmesh.ops.holes_fill(bm,edges=be,sides=0); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(bot); bm.free()
    lac=[]
    for k,sd_ in [(k,s2) for k in range(5) for s2 in(-1,1)]+[(5,0)]:
        t=.42+k*.052+(.026 if sd_ else 0); wo,wi=hw(t); H=hh(t); rr=[]; 
        for i in range(13):
            b=math.pi*(.27+.46*i/12); w=(wo if math.cos(b)>0 else wi)*.965; ctr=np.array(pos(t+.052*(i/12-.5)*sd_,w*np.sign(math.cos(b))*abs(math.cos(b))**.62*(1-.26*max(0,math.sin(b)-.45)*.7),.0238+(.0011 if sd_>0 else 0)+H*max(0,math.sin(b))**.72)); rr.append(ctr)
        rr=np.array(rr); tube=[]
        for i in range(len(rr)):
            tn=rr[min(i+1,12)]-rr[max(i-1,0)]; tn/=np.linalg.norm(tn); up_=np.array([0,0,1.]); s1=np.cross(tn,up_); s1/=np.linalg.norm(s1)+1e-9; s2=np.cross(s1,tn); tube.append([rr[i]+s1*math.cos(q_)*.0033+s2*math.sin(q_)*.0011 for q_ in np.linspace(0,2*math.pi,7)[:-1]])
        lac.append(grid(f'lacet_{side}{k}{sd_}',tube,'lacet','foot_'+side,(1,2)))
    for ob in [u,s]+lac:
        g=ob.vertex_groups.new(name='ball_'+side); f=ob.vertex_groups['foot_'+side]
        for v in ob.data.vertices:
            t=(yh-v.co[1])/L; w=float(sm(.62,.80,np.array(t))); f.add([v.index],1-w,'REPLACE'); w>0 and g.add([v.index],w,'REPLACE')
    objs+=[u,s]+lac
O.remove(old)
new=[beanie,cuffo,coll,O['tee']]+objs; M=O['tete'].matrix_world.copy()
for ob in new:
    ob.data.transform(M.inverted()); ob.matrix_world=M; ob.parent=arm; ob.matrix_parent_inverse=arm.matrix_world.inverted() if False else O['tete'].matrix_parent_inverse.copy(); ob.matrix_world=M; md=ob.modifiers.new('Armature','ARMATURE'); md.object=arm
setm(O['tee'],'tee')
for t_ in('tee','col'):
    ob=O[t_]; ob.vertex_groups.clear(); [ob.vertex_groups.new(name=g.name) for g in src.vertex_groups]; dt=ob.modifiers.new('dt','DATA_TRANSFER'); dt.object=src; dt.use_vert_data=True; dt.data_types_verts={'VGROUP_WEIGHTS'}; dt.vert_mapping='POLYINTERP_NEAREST'; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_move_to_index(modifier='dt',index=0); bpy.ops.object.modifier_apply(modifier='dt')
def softw(ob,it,hem):
    n=len(ob.data.vertices); G=[g.name for g in ob.vertex_groups]; W=np.zeros((n,len(G)))
    for v in ob.data.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    if hem:
        z=rz(arr(ob))[:,2]; k=sm(1.0,.86,z)*.25; ip=G.index('pelvis')
        for q in('thigh_l','thigh_r'): i=G.index(q); W[:,ip]+=W[:,i]*k; W[:,i]*=1-k
    for q in('thigh','calf','head','lowerarm','hand'):
        for i,g in enumerate(G):
            if g.startswith(q) and not(hem and q=='thigh') and not(hem and q=='lowerarm'): W[:,i]=0
    e=np.empty(len(ob.data.edges)*2,int); ob.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); dg=np.bincount(e.ravel(),minlength=n)[:,None]
    for _ in range(it): q=np.zeros_like(W); np.add.at(q,e[:,0],W[e[:,1]]); np.add.at(q,e[:,1],W[e[:,0]]); W=W*.45+q/np.maximum(dg,1)*.55
    o4=np.argsort(-W,1)[:,:4]; ob.vertex_groups.clear(); vg=[ob.vertex_groups.new(name=g) for g in G]
    for v in range(n):
        w=W[v,o4[v]]; w=w/max(w.sum(),1e-6)
        for i,x in zip(o4[v],w):
            if x>.004: vg[i].add([v],float(x),'REPLACE')
softw(O['tee'],22,True); softw(O['col'],8,False)
O.remove(src); setm(O['yeux'],'yeux'); setm(O['bouche'],'peau'); setm(O['bras'],'peau')
def join(n,L):
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); L[0].name=n
join('bonnet',[beanie,cuffo]); join('chaussures',objs)
d=P+'/Assets/Pave/Art/Rigged'; os.makedirs(d,exist_ok=True); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=d+'/skater.fbx',add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',use_tspace=False,object_types={'ARMATURE','MESH'})
# contact sheet
if '--look' in sys.argv:
    cols={'tee':(.75,.74,.70),'cote':(.7,.69,.66),'pantalon':(.10,.10,.11),'maille':(.22,.05,.04),'daim':(.05,.05,.055),'gomme_blanche':(.8,.78,.72),'lacet':(.8,.8,.78),'peau':(.5,.33,.25),'yeux':(.8,.8,.8)}
    for k,v in cols.items(): m=mat(k); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*v,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.75
    w=bpy.data.worlds.new('w'); s=bpy.context.scene; s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1); l=bpy.data.lights.new('s','SUN'); l.energy=3; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.8,.3,.4); bpy.context.collection.objects.link(lo); s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=800; s.render.resolution_y=900; c_=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c_); bpy.context.collection.objects.link(co); s.camera=co
    for i,(p,t,f) in enumerate((((.9,-3.4,1.1),(0,0,.93),46),((-.5,-.85,1.76),(0,0,1.70),52),((-.55,-.75,.35),(0,-.05,.06),50))): co.location=p; co.rotation_euler=(mathutils.Vector(t)-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler(); c_.lens=f; s.render.filepath=f'/tmp/sk{i}.png'; bpy.ops.render.render(write_still=True)
