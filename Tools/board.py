# The skateboard: 8.1 x 31.7 in deck with concave and kicks, 53 mm trucks, 52 mm wheels. z = nose, y = up, origin on the ground.
from geo_kit import *
def smst(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
HL,HW,YB,TH=.402,.103,.0795,.0112
def halfw(z):
    a=abs(z)
    if a<.262: return HW-.0015*(1-smst(.05,.22,a))
    t=(a-.262)/(HL-.262); return HW*max(0,1-t**2.45)**(1/2.1)
def ys(x,z):
    a=abs(z); w=max(halfw(z),.02); con=.0088*(min(1,abs(x)/HW))**2.3*(1-smst(.19,.30,a)*.75); s=a-.196; k=0
    if s>0: R_=.10; am=math.radians(20.5 if z>0 else 21.5); L_=R_*math.sin(am); k=R_-math.sqrt(max(0,R_*R_-min(s,L_)**2)) if s<L_ else R_*(1-math.cos(am))+(s-L_)*math.tan(am)
    return YB+con+k
o=new('deck'); nz,nx=96,16; Z_=np.concatenate([-HL+(HL-.2)*np.sin(np.linspace(0,np.pi/2,34))[:-1]*1.0-0,np.linspace(-.2,.2,29),(HL-(HL-.2)*np.sin(np.linspace(np.pi/2,0,34)))[1:]]); Z_=np.clip(Z_,-HL+.0004,HL-.0004)
top=np.array([[(u*halfw(z)*.988,ys(u*halfw(z),z)+TH,z) for u in np.linspace(-1,1,nx+1)] for z in Z_]); bot=np.array([[(u*halfw(z)*.988,ys(u*halfw(z),z),z) for u in np.linspace(-1,1,nx+1)] for z in Z_])
def sheet(mat,P,up,uvf):
    J_,I_=P.shape[:2]; V=P.reshape(-1,3); du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); nn=np.cross(dv,du).reshape(-1,3); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12; nn*=np.sign(nn[:,1:2])*up+(nn[:,1:2]==0); T=[]
    for j in range(J_-1):
        for i in range(I_-1): k=j*I_+i; T+=[[k,k+I_,k+1],[k+1,k+I_,k+I_+1]]
    T=np.array(T); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); 
    if f[:,1].sum()*up<0: T=T[:,[0,2,1]]
    o.add(mat,V,nn,[uvf(p) for p in V],T,K0)
sheet('grip',top,1,lambda p:(p[0]/(2*HW)+.5,p[2]/(2*HL)+.5)); sheet('deck_dessin',bot,-1,lambda p:(p[0]/(2*HW)+.5,p[2]/(2*HL)+.5))
for sd in(0,-1):
    s_=1 if sd else -1; T0,B0=top[:,sd],bot[:,sd]; M_=(T0+B0)/2; w=np.array([halfw(z) for z in Z_]); tg=np.gradient(T0,axis=0); out=np.stack([tg[:,2]*s_,0*w,-tg[:,0]*s_],1); out/=np.linalg.norm(out,axis=1,keepdims=True)+1e-9; mid=M_+out*.0016; L_=np.cumsum(np.r_[0,np.linalg.norm(np.diff(T0,axis=0),axis=1)])
    for A,Bb,v0,v1,ny in((B0,mid,0,.5,-.5),(mid,T0,.5,1,.5)):
        k=len(A); V=np.concatenate([A,Bb]); n1=out+np.array([0,ny*(v0==0),0]); n2=out+np.array([0,ny*(v0==.5),0]); Nn=np.concatenate([n1,n2]); Nn/=np.linalg.norm(Nn,axis=1,keepdims=True); T=np.array([q for i in range(k-1) for q in([i,i+1,i+k],[i+1,i+k+1,i+k])]); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
        if np.einsum('ij,ij->i',f,Nn[T[:,0]]).sum()<0: T=T[:,[0,2,1]]
        o.add('plis',V,Nn,np.concatenate([np.stack([L_*6,0*L_+v0],1),np.stack([L_*6,0*L_+v1],1)]),T,K0)
WBh=.181
for s_ in(-1,1):
    for dx in(-.0206,.0206):
        for dz in(-.0267,.0267): x,z=dx,s_*(WBh+.012)+dz; o.lathe('vis',[(.0042,ys(x,z)+TH+.0005),(.0036,ys(x,z)+TH+.0011),(0,ys(x,z)+TH+.0008)],10,(x,z)); o.lathe('vis',[(0,YB-.0095),(.0045,YB-.0095),(.0045,YB-.004)],6,(x,z))
def rotx(o_,fn):
    for L in o_.d.values(): L[0]=[fn(v) for v in L[0]]; L[1]=[fn(n) for n in L[1]]
# truck, axle at origin, kingpin side towards +z
o=new('truck'); b=YB-.026; o.box('camion',(0,b-.006,.012),(1,0),.055,.0055,.081,K0); o.box('camion',(0,b-.017,.034),(1,0),.026,.012,.024,K0); o.box('camion',(0,b-.020,-.012),(1,0),.024,.015,.026,K0)
o.tube('camion',[(-.066,0,0),(-.060,0,0),(-.045,.002,0),(-.02,.006,.002),(0,.008,.003),(.02,.006,.002),(.045,.002,0),(.060,0,0),(.066,0,0)],[.0085,.0098,.0112,.0135,.0155,.0135,.0112,.0098,.0085],14)
o.tube('camion',[(0,.006,.0),(0,.016,.012),(0,b-.016,.034)],[.012,.0105,.007],10); o.tube('roulement',[(-.0985,0,0),(.0985,0,0)],.004,10)
kp=lambda t:np.array([0,.002,-.006])+np.array([0,.032,-.012])*t; ax=np.array([0,.032,-.012]); 
o.tube('gomme',[kp(-.12),kp(-.05),kp(.18),kp(.25)],[.010,.0125,.0125,.010],14); o.tube('gomme',[kp(.45),kp(.52),kp(.86),kp(.94)],[.0105,.0135,.0135,.0115],14); o.tube('vis',[kp(-.32),kp(-.13)],[.0065,.0065],6); o.tube('camion',[kp(-.13),kp(-.115)],[.0125,.0125],14); o.tube('camion',[kp(.26),kp(.44)],[.0125,.0125],14)
for sg in(-1,1): o.tube('vis',[(sg*.0945,0,0),(sg*.1003,0,0)],[.0064,.0064],6)
# wheel, axis x
o=new('roue'); w=.0162; pr=[(.0112,-w+.004),(.0135,-w+.0015),(.0190,-w),(.0212,-w+.0006),(.0246,-w+.0042),(.0258,-w+.0068),(.026,-.0078),(.026,.0078),(.0258,w-.0068),(.0246,w-.0042),(.0212,w-.0006),(.0190,w),(.0135,w-.0015),(.0112,w-.004)]; o.lathe('urethane',pr,36); 
for s_ in(-1,1): q=[(.0112,s_*(w-.004)),(.0108,s_*(w-.0052)),(.0085,s_*(w-.0050)),(.0082,s_*(w-.0062))]; o.lathe('roulement',q if s_>0 else q[::-1],24); q=[(.0083,s_*(w-.0060)),(.0044,s_*(w-.0060)),(.0042,s_*(w-.0048)),(.003,s_*(w-.0048))]; o.lathe('vis' if s_>0 else 'gomme',q if s_>0 else q[::-1],24)
rotx(o,lambda v:np.asarray(v)[...,[1,0,2]]*np.array([1,1,1],np.float32))
for L in o.d.values(): L[3]=[t[:,[0,2,1]] for t in L[3]]
# deck graphic: Paris fan paving in enamel blue, cream and vermilion
from PIL import Image,ImageDraw,ImageFont
if __name__=='__main__':
    W,H=512,1996; im=Image.new('RGB',(W*2,H*2),(232,222,198)); d=ImageDraw.Draw(im); R_=256; r=np.random.RandomState(3); cs=[(24,46,112),(232,222,198),(196,58,38),(24,46,112),(222,176,72)]
    rows=int(H*2/(R_/2))+4
    for j in range(rows,-2,-1):
        for i in range(-1,W*2//(R_*2)+2):
            cx=i*R_*2+(j%2)*R_; cy=H*2-j*R_*.62+R_; k0=(i*3+j*2)%5
            for k in range(6): q=R_*(1-k/6); d.ellipse([cx-q,cy-q,cx+q,cy+q],fill=cs[(k0+k)%5] if k%2==0 else (232,222,198))
    d.rectangle([0,H-250,W*2,H+250],fill=(24,46,112)); d.rectangle([0,H-226,W*2,H-214],fill=(232,222,198)); d.rectangle([0,H+214,W*2,H+226],fill=(232,222,198)); t=Image.new('L',(1500,420),0); td=ImageDraw.Draw(t); td.text((750,210),'PAVÉ',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Futura.ttc',330,index=2),fill=255,anchor='mm'); t=t.rotate(90,expand=True); im.paste((232,222,198),(W-t.width//2,H-t.height//2),t)
    im=im.resize((W,H),Image.LANCZOS); a=np.asarray(im).astype(float)/255; a*=(1-.06*r.rand(H,1,1)); G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/Pave/Art/Gen/'); Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(G+'deck_dessin_d.png')
    n=256; b_=np.zeros((n,n,3)); cc=[(.72,.52,.32),(.80,.62,.42),(.55,.12,.10),(.80,.62,.42),(.72,.52,.32),(.16,.22,.42),(.80,.62,.42)]
    for y in range(n): b_[y]=cc[min(6,y*7//n)]
    b_*=1+r.normal(0,.05,(1,n,1)); Image.fromarray((np.clip(b_,0,1)*255).astype(np.uint8)).save(G+'plis_d.png')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/StreamingAssets/City/board.bin'),'wb') as f:
        L3=['deck','truck','roue']; f.write(struct.pack('<i',3))
        for nme in L3:
            o=M[nme]; b=nme.encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<i',len(o.d)))
            for k,L in sorted(o.d.items()): V,Nn,U,T=map(np.concatenate,L[:4]); b=k[2].encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<ii',len(V),len(T)*3)+V.astype('<f4').tobytes()+Nn.astype('<f4').tobytes()+U.astype('<f4').tobytes()+T.astype('<i4').tobytes()); print(nme,k[2],len(T))
