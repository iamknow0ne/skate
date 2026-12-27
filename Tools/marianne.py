# The Republic on her pedestal: a robed standing figure, olive branch raised, tablet at her side, liberty cap.
import bpy,bmesh,math,os,numpy as np,mathutils
from mathutils.bvhtree import BVHTree
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.expanduser('~/vibecoding/Gloamreach/Assets/ThirdParty/Adventure_Character/Mesh/Man_Mesh.FBX')); O=bpy.data.objects
arm=[o for o in O if o.type=='ARMATURE'][0]; ms=[o for o in O if o.name=='Man_Body_Mesh']; print('M',[(o.name,len(o.data.vertices),tuple(round(x,2) for x in o.dimensions)) for o in ms]); print('B',[b.name for b in arm.data.bones if any(k in b.name for k in('Arm','Hand','Head','Spine','Shoulder','Neck'))])
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE')
def turn(n,ax,deg):
    b=arm.pose.bones.get(n)
    if not b: print('nobone',n); return
    M=(arm.matrix_world@b.matrix); h=M.translation.copy(); R=mathutils.Matrix.Translation(h)@mathutils.Matrix.Rotation(math.radians(deg),4,ax)@mathutils.Matrix.Translation(-h); b.matrix=arm.matrix_world.inverted()@R@M; bpy.context.view_layer.update()
sg=lambda n:1 if (arm.matrix_world@arm.pose.bones[n].head).x>0 else -1
for side,up,fo in (('Right',62,14),('Left',-58,-10)):
    n='upperarm_'+side[0].lower()
    if n in arm.pose.bones: s=sg(n); turn(n,'Y',-s*up); turn('lowerarm_'+side[0].lower(),'Y',-s*fo); 
    if side=='Left' and n in arm.pose.bones: turn('lowerarm_l','X',-48)
turn('head','Z',8); bpy.ops.object.mode_set(mode='OBJECT'); dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[]
for o in ms:
    if any(k in o.name.lower() for k in('lash','brow','mouth','tongue')): continue
    e=o.evaluated_get(dg); m=e.to_mesh(); k=len(V); V+=[tuple(o.matrix_world@v.co) for v in m.vertices]; F+=[[i+k for i in p.vertices] for p in m.polygons]
A=np.array(V); H=1.835; print('H',H,A.min(0),A.max(0)); hand=[arm.matrix_world@arm.pose.bones[n].head for n in('hand_r','hand_l') if n in arm.pose.bones]; print('hands',hand)
bv=BVHTree.FromPolygons([mathutils.Vector(v) for v in V],F); cy=A[(np.abs(A[:,0])<.15)&(A[:,2]>.8*H/1.75)&(A[:,2]<1.1*H/1.75)][:,1].mean(); k=H/1.75
def ring(z,ang):
    d=mathutils.Vector((math.cos(ang),math.sin(ang),0)); h=bv.ray_cast(mathutils.Vector((0,cy,z))+d*.55*k,-d,.55*k); return (.55*k-h[3]) if h[0] is not None else .05
nz,na=90,180; zs=np.linspace(0,1.43*k,nz); R=np.zeros((nz,na))
for j,z in enumerate(zs):
    for i in range(na): R[j,i]=min(ring(z,2*math.pi*i/na),(.27 if z>1.1*k else .30)*k)
for j in range(nz-2,-1,-1): R[j]=np.maximum(R[j],R[j+1]-.0015*k) if zs[j]<1.02*k else R[j]
for _ in range(6): R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4; R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4
th=np.arange(na)*2*math.pi/na; low=np.clip((1.02*k-zs)/(1.02*k),0,1)[:,None]; tt=zs[:,None]/k
fold=(np.abs(np.sin(th*8.5+np.sin(tt*2.1)*1.0+.5*np.sin(th*2)))**.7-.5)*.055*low**.55+(np.abs(np.sin(th*15+tt*3))-.5)*.016*low**.4+np.sin(tt*34+np.cos(th-1.2)*7)*.010*(1-low); R=R+(.022+.075*low**1.5+fold)*k; belt=np.exp(-((zs/k-1.06)/.022)**2)[:,None]; R-=belt*.016*k
bm=bmesh.new(); vs=[[bm.verts.new((math.cos(th[i])*R[j,i],cy+math.sin(th[i])*R[j,i],zs[j])) for i in range(na)] for j in range(nz)]
for j in range(nz-1):
    for i in range(na): bm.faces.new((vs[j][i],vs[j][(i+1)%na],vs[j+1][(i+1)%na],vs[j+1][i]))
bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
# mantle over one shoulder falling behind
b2=[bm.verts.new(v) for v in V]
for f_ in F:
    try: bm.faces.new([b2[i] for i in f_])
    except ValueError: pass
def blob(c,r,sc=(1,1,1),seg=20):
    g=bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r); [setattr(v,'co',mathutils.Vector((v.co.x*sc[0]+c[0],v.co.y*sc[1]+c[1],v.co.z*sc[2]+c[2]))) for v in g['verts']]
def boxx(c,s,rx=0,rz=0):
    g=bmesh.ops.create_cube(bm,size=1); M=mathutils.Matrix.Translation(c)@mathutils.Matrix.Rotation(rz,4,'Z')@mathutils.Matrix.Rotation(rx,4,'X'); [setattr(v,'co',M@mathutils.Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))) for v in g['verts']]
hd=A[A[:,2]>H-.24*k]; hc=hd.mean(0); blob((0,hc[1]+.015*k,H-.055*k),.112*k,(.95,1.1,1.0)); blob((0,hc[1]-.035*k,H+.045*k),.06*k,(1,1.1,1)); blob((0,hc[1]+.075*k,H-.16*k),.075*k,(1.1,.8,1.3))
if len(hand)==2:
    rh,lh=hand; tip=rh+(rh-(arm.matrix_world@arm.pose.bones['lowerarm_r'].head)).normalized()*.1*k; r=np.random.RandomState(1)
    for t in np.linspace(0,1,7): blob((tip.x+.02*t,tip.y,tip.z-.05*k+.36*k*t),.011*k,(1,1,3.2),8)
    for t in np.linspace(.15,1,9):
        for s in(-1,1): blob((tip.x+s*.05*k,tip.y+r.uniform(-.03,.03)*k,tip.z+.34*k*t),.028*k,(1.7,.35,.8),8)
    boxx((lh.x+.03*k*np.sign(lh.x),lh.y-.03*k,lh.z-.17*k),(.25*k,.045*k,.44*k),.08,.35*np.sign(lh.x)); 
me=bpy.data.meshes.new('marianne'); bm.to_mesh(me); o=bpy.data.objects.new('marianne',me); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; me.remesh_voxel_size=.0105*k; bpy.ops.object.voxel_remesh(); m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=2; bpy.ops.object.modifier_apply(modifier='s'); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,26000/max(1,len(me.polygons)*2)); bpy.ops.object.modifier_apply(modifier='d'); [setattr(p,'use_smooth',True) for p in o.data.polygons]
a=np.array([v.co for v in o.data.vertices]); s=1/H; hd=None; 
for v in o.data.vertices: v.co=((v.co.x)*s,(v.co.y-cy)*s,(v.co.z-a[:,2].min())*s)
for x in list(O):
    if x!=o: O.remove(x)
os.makedirs(P+'/Assets/Pave/Art/Statue',exist_ok=True); bpy.ops.export_scene.fbx(filepath=P+'/Assets/Pave/Art/Statue/marianne.fbx',add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE'); print('tris',len(o.data.polygons))
w=bpy.data.worlds.new('w'); s=bpy.context.scene; s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1); l=bpy.data.lights.new('s','SUN'); l.energy=3.5; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.9,.2,.7); bpy.context.collection.objects.link(lo); s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=700; s.render.resolution_y=900; c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(co); s.camera=co; co.location=(.6,-3.2,.5); co.rotation_euler=(mathutils.Vector((0,0,.62))-co.location).to_track_quat('-Z','Y').to_euler(); c.lens=58; s.render.filepath='/tmp/mar.png'; bpy.ops.render.render(write_still=True)
