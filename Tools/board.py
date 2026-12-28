# The skateboard, modelled to size: 81.3 x 20.3 cm popsicle, seven plies, 149 trucks on an 18 degree kingpin, 54 mm wheels. Metres; z = nose, y = up, origin on the ground under the middle.
# Parts: deck (wood, grip, bolts, baseplates, kingpins, bushings), truck (hanger and axle, origin on the axle, +z towards the middle of the board), roue (wheel, axis x). Run: board.py [mesh] [tex]
import numpy as np,struct,os,sys,math
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
D=os.path.dirname(os.path.abspath(__file__)); D=D if os.path.exists(D+'/../Assets/Pave') else '/Users/hostin/vibecoding/Pave/Tools'; ART=D+'/../Assets/Pave/Art/Tex/'; OUT=os.environ.get('BOARD_OUT',D+'/../Assets/StreamingAssets/City/board.bin')
sst=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
HL,HW,YB,TH=.4077,.1021,.0797,.0110; AX,BC=.181,.190; WR=.026; H=YB-WR   # H: axle to the top of the baseplate
# ---------- shapes of the deck
def halfw(z):
    a=np.abs(z); p=np.where(z>0,2.55,2.40); t=np.clip((a-.258)/(HL-.258),0,1); return HW*np.clip(1-t**p,0,1)**(1/2.08)-.0012*(1-sst(.03,.20,a))
def ys(x,z):
    a=np.abs(z); con=.0118*np.clip(np.abs(x)/HW,0,1.05)**2.25*(1-.72*sst(.205,.31,a)); s=np.clip(a-.212,0,None); R=.092; am=np.radians(np.where(z>0,20.5,20.0)); L=R*np.sin(am)
    return YB+con+np.where(s<L,R-np.sqrt(np.clip(R*R-np.minimum(s,L)**2,0,None)),R*(1-np.cos(am))+(s-L)*np.tan(am))
def nrm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def upn(x,z,e=4e-4): return nrm(np.stack([-(ys(x+e,z)-ys(x-e,z))/(2*e),np.ones_like(x),-(ys(x,z+e)-ys(x,z-e))/(2*e)],-1))
# ---------- mesh store
class P:
    def __init__(s): s.d={}
    def add(s,mat,V,N,U,T):
        V=np.asarray(V,np.float32); N=np.asarray(N,np.float32); U=np.asarray(U,np.float32); T=np.asarray(T,np.int32).reshape(-1,3); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T=T[np.linalg.norm(f,axis=1)>1e-13]; f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); b=np.einsum('ij,ij->i',f,N[T].sum(1))<0; T[b]=T[b][:,[0,2,1]]
        L=s.d.setdefault(mat,[[],[],[],[],0]); L[0].append(V); L[1].append(N); L[2].append(U); L[3].append(T+L[4]); L[4]+=len(V)
    # a surface of revolution about an axis; corners under 38 degrees are smooth. uvf(angle01,run,r,t) names the texture point
    def rev(s,mat,o,ax,prof,n=24,uvf=None,ph=0):
        o=np.asarray(o,float); ax=nrm(np.asarray(ax,float)); a=nrm(np.cross(ax,[0,0,1.] if abs(ax[2])<.8 else [1.,0,0])); b=np.cross(ax,a); P_=np.array(prof,float); d=np.diff(P_,axis=0); l=np.linalg.norm(d,axis=1); sn=np.stack([d[:,1],-d[:,0]],1)/(l[:,None]+1e-12); run=np.r_[0,np.cumsum(l)]; th=np.linspace(0,2*np.pi,n+1)+ph; C,S=np.cos(th),np.sin(th); uvf=uvf or (lambda q,r_,r,t:(q*np.pi*2*.01,r_)); sg=1
        # outward: the side away from the axis, or along it on a flat face, judged by the profile's own direction
        for i in range(len(P_)-1):
            if l[i]<1e-7: continue
            nn=[]
            for e,j in((i,i-1),(i+1,i+1)): m=sn[i].copy(); m=m+sn[j] if 0<=j<len(sn) and l[j]>1e-7 and sn[i]@sn[j]>.788 else m; nn.append(m/np.linalg.norm(m))
            V=[];N=[];U=[]
            for e,m in((i,nn[0]),(i+1,nn[1])):
                r,t=P_[e]
                for k in range(n+1): dr=a*C[k]+b*S[k]; V.append(o+ax*t+dr*r); N.append(dr*m[0]+ax*m[1]); U.append(uvf(k/n,run[e],r,t))
            k=n+1; T=[q for j in range(n) for q in([j,j+k,j+1],[j+1,j+k,j+k+1])]; s.add(mat,V,N,U,T)
M={k:P() for k in('deck','truck','roue')}
# ---------- signed distances
ln=lambda v:np.sqrt((v*v).sum(-1))
def cone(p,a,b,r0,r1): a,b=np.asarray(a,float),np.asarray(b,float); ba=b-a; t=np.clip(((p-a)@ba)/(ba@ba),0,1); return ln(p-a-t[:,None]*ba)-(r0+(r1-r0)*t)
def box(p,c,h,r): q=np.abs(p-np.asarray(c))-np.asarray(h)+r; return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def cyl(p,a,b,r,rd): a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); u=(b-a)/L; t=(p-a)@u; q=ln(p-a-t[:,None]*u); d=np.stack([q-r+rd,np.abs(t-L/2)-L/2+rd],-1); return ln(np.maximum(d,0))+np.minimum(d.max(-1),0)-rd
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ss(a,b,k): return -su(-a,b,k)   # a without b
KD=np.array([0,-math.cos(math.radians(18)),math.sin(math.radians(18))]); K0=np.array([0,.0462,.0095]); kp=lambda t:K0+KD*t/1000; RC=kp(22.5); PV=np.array([0,.0405,-.0300])
def hanger(p):
    q=p.copy(); q[:,0]=np.abs(q[:,0])
    d=cyl(q,(-.02,0,0),(.0645,0,0),.0088,.0012); d=su(d,cone(q,(.0,.0005,0),(.050,0,0),.0118,.0094),.004)
    d=su(d,cone(q,(.041,.001,.0005),(.006,.0170,.0110),.0082,.0095),.0075); d=su(d,cone(q,(.030,.001,-.0005),(0,.0165,-.0070),.0080,.0085),.007)
    d=su(d,cyl(p,RC-KD*.0042,RC+KD*.0042,.0158,.0016),.0045); d=su(d,cone(p,(0,.0150,-.0060),PV,.0105,.0062),.006)
    d=ss(d,cone(q,(.0245,.0135,-.013),(.012,.0185,-.0165),.0055,.0045),.003)          # hollows cast behind the arms
    d=ss(d,cyl(p,RC+KD*.0020,RC+KD*.02,.0122,.001),.001); d=ss(d,cyl(p,RC-KD*.02,RC-KD*.0020,.0128,.001),.001); d=ss(d,cyl(p,RC-KD*.03,RC+KD*.03,.0068,.0005),.0008)
    c=np.stack([p[:,0],p[:,1]+.0098+.1580],-1); d=ss(d,ln(c)-.1595,.0012); return d       # ground away by curbs under the middle
def base(p):
    q=p.copy(); q[:,0]=np.abs(q[:,0]); zc=-(BC-AX); r=.0085
    e=np.stack([q[:,0]-.0285+r,np.abs(p[:,2]-zc)-.0405+r],-1); pl=ln(np.maximum(e,0))+np.minimum(e.max(-1),0)-r; w=np.stack([pl+.0012,np.abs(p[:,1]-(H-.0026))-.0026+.0012],-1); d=ln(np.maximum(w,0))+np.minimum(w.max(-1),0)-.0012
    d=su(d,cyl(p,K0-KD*.010,K0+KD*.0028,.0150,.002),.006); d=su(d,cone(p,(0,.0500,-.0275),PV+np.array([0,.0015,-.0005]),.0130,.0098),.005); d=su(d,box(p,(0,H-.007,-.010),(.0085,.0045,.018),.003),.005)
    d=su(d,cone(q,(.020,H-.004,.022),(.004,H-.007,.012),.0035,.0045),.004); d=su(d,cone(q,(.020,H-.004,-.040),(.004,H-.007,-.030),.0035,.0045),.004)
    d=ss(d,ln(p-PV)-.0070,.0012); d=np.maximum(d,p[:,1]-H)
    for z in(-.027,.027): d=ss(d,cyl(q,(.0206,H-.02,zc+z),(.0206,H-.0052,zc+z),.0070,.0006),.0008)
    return d
def grad(f,p,e=1.5e-4): return nrm(np.stack([f(p+np.eye(3)[i]*e)-f(p-np.eye(3)[i]*e) for i in range(3)],-1))
def nets(f,lo,hi,h):
    ax=[np.arange(lo[i]-h[i],hi[i]+2*h[i],h[i]) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); n=G.shape[:3]; F=f(G.reshape(-1,3)).reshape(n); I=F<0; c=[k-1 for k in n]; S=np.zeros(c+[3]); W=np.zeros(c)
    for a in range(3):
        o=[slice(None)]*3; o1=list(o); o[a]=slice(0,-1); o1[a]=slice(1,None); A,B=F[tuple(o)],F[tuple(o1)]; X=(A<0)!=(B<0); t=np.where(X,A/(A-B+1e-30),0); b,g=[k for k in range(3) if k!=a]; Pp=G[tuple(o)]+0; Pp[...,a]+=t*h[a]; Pp*=X[...,None]
        for i in(0,1):
            for j in(0,1): s=[slice(None)]*3; s[b]=slice(i,n[b]-1+i); s[g]=slice(j,n[g]-1+j); S+=Pp[tuple(s)]; W+=X[tuple(s)]
    act=W>0; V=S[act]/W[act][:,None]; id=-np.ones(c,int); id[act]=np.arange(len(V)); Q=[]
    for a in range(3):
        b,g=[k for k in range(3) if k!=a]; o=[slice(1,-1)]*3; o[a]=slice(0,-1); o1=list(o); o1[a]=slice(1,None); X=np.argwhere(I[tuple(o)]!=I[tuple(o1)]); X[:,b]+=1; X[:,g]+=1; e=[]
        for i,j in((1,1),(0,1),(0,0),(1,0)): Y=X.copy(); Y[:,b]-=i; Y[:,g]-=j; e.append(id[Y[:,0],Y[:,1],Y[:,2]])
        Q.append(np.stack(e,1))
    Q=np.concatenate(Q); Q=Q[(Q>=0).all(1)]
    for _ in range(3): V=V-grad(f,V)*np.clip(f(V),-.001,.001)[:,None]
    return V,np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
# ---------- one sheet for all the cast metal: every face looks at it along the axis it faces most. millimetres on a 276 x 276 sheet
AT=276.; zb=-(BC-AX); CH={ # name:(function, axis, sign, u axis, v axis, u0,v0 (mm on the sheet), lo corner u,v (mm), size u,v)
 'h+y':(hanger,1,1,0,2,1,1,-67,-38,134,75),'h-y':(hanger,1,-1,0,2,140,1,-67,-38,134,75),'h+z':(hanger,2,1,0,1,1,80,-67,-15,134,58),'h-z':(hanger,2,-1,0,1,140,80,-67,-15,134,58),'h+x':(hanger,0,1,2,1,1,142,-38,-15,75,58),'h-x':(hanger,0,-1,2,1,79,142,-38,-15,75,58),
 'b-y':(base,1,-1,2,0,158,142,-52,-30,86,60),'b+y':(base,1,1,2,0,158,142,-52,-30,86,60),'b+x':(base,0,1,2,1,1,206,-52,30,86,25),'b-x':(base,0,-1,2,1,90,206,-52,30,86,25),'b+z':(base,2,1,0,1,1,235,-30,30,60,25),'b-z':(base,2,-1,0,1,64,235,-30,30,60,25)}
def cast(o,V,T,key,xf):
    f=hanger if key=='h' else base; N=grad(f,V); fn=N[T].mean(1); ax=np.abs(fn).argmax(1); sg=np.sign(fn[np.arange(len(T)),ax])
    for a in range(3):
        for s in(1,-1):
            t=T[(ax==a)&(sg==s)]
            if not len(t): continue
            id,inv=np.unique(t,return_inverse=True); _,_,_,ua,va,u0,v0,lu,lv,_,_=CH[key+('+' if s>0 else '-')+'xyz'[a]]; v=V[id]*1000; U=np.stack([(u0+v[:,ua]-lu)/AT,(v0+v[:,va]-lv)/AT],1); o.add('board_alu',xf(V[id]),xf(N[id],True),U,inv.reshape(-1,3))
def build():
    o=M['deck']; k=132; s_=np.linspace(0,1,k+1); z=[]; # outline, the same number of points on both sides, denser where it turns
    q=np.concatenate([np.linspace(0,.258,30)[:-1],.258+(HL-.258)*np.sin(np.linspace(0,np.pi/2,38))]); zz=np.concatenate([-q[::-1],q[1:]]); R=np.stack([halfw(zz),zz],1); Lf=np.stack([-halfw(zz),zz],1); O=np.concatenate([R,Lf[::-1][1:-1]]); n=len(O); wob=gf(np.random.RandomState(4).normal(size=n),1.2,mode='wrap'); tg=nrm(np.roll(O,-1,0)-np.roll(O,1,0)); on=np.stack([tg[:,1],-tg[:,0]],1); on*=np.sign((on*(O-np.stack([0*O[:,0],np.clip(O[:,1],-.3,.3)],1))).sum(1))[:,None]
    O=O-on*(np.clip(wob*.9,-.2,2)*.0011*sst(-.372,-.398,O[:,1])+np.clip(-wob,0,2)*.0005*sst(.385,.400,O[:,1]))[:,None]; C=np.stack([0*O[:,0],np.clip(O[:,1],-.318,.318)],1); arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[O,O[:1]],axis=0),axis=1))]
    # the tail and nose are filed flat by the ground, on the plane through the back wheels and the tip
    ztip=lambda s:s*HL; sl=[((ys(np.zeros(1),np.array([s*HL]))[0]+c)/(HL-AX),s,c) for s,c in((-1,.0030),(1,.0010))]
    def shave(p,h): 
        if h>.004: return p
        for m,s,c in sl: y=(p[:,2]*s-AX)*m; w=p[:,2]*s>AX+.1; p[:,1]=np.where(w,np.maximum(p[:,1],np.minimum(y,p[:,1]+.0042)),p[:,1])
        return p
    def ring(i,d,h): # inset d, height h above the underside, along the board's own up
        b=(O-on*d) if d<.004 else C+(O-on*.004-C)*i; x,z_=b[:,0],b[:,1]; p=np.stack([x,ys(x,z_),z_],1)+upn(x,z_)*h; return shave(p,h) if h<.0045 else p
    def band(mat,rings,nn,uvf):
        rr=[np.r_[r,r[:1]] for r in rings]; V=np.concatenate(rr); N=np.concatenate([np.r_[a,a[:1]] for a in nn]); m=n+1; T=[t for j in range(len(rr)-1) for i in range(n) for t in([j*m+i,j*m+i+1,(j+1)*m+i],[j*m+i+1,(j+1)*m+i+1,(j+1)*m+i])]; o.add(mat,V,N,uvf(V,len(rr)),T)
    F=[1,.95,.86,.74,.60,.45,.30,.15,.0]; plan=lambda fl:lambda V,m:np.stack([.5+fl*V[:,0]/(2*HW),V[:,2]/(2*HL)+.5],1); od=np.stack([on[:,0],0*on[:,0],on[:,1]],1); eu=upn(O[:,0],O[:,1]); eo=nrm(od-eu*(od*eu).sum(1,keepdims=True)); mix=lambda a:nrm(eo*math.cos(math.radians(a))+eu*math.sin(math.radians(a)))
    gt=TH; top=[ring(1,.0011,gt)]+[ring(f,9,gt) for f in F]; un=lambda r:upn(r[:,0],r[:,2]); band('board_grip',top,[un(r) for r in top],plan(1)); band('board_grip',[ring(1,.0009,gt-.0009),ring(1,.0011,gt)],[mix(10),mix(35)],plan(1))
    bot=[ring(1,.0036,0)]+[ring(f,9,0) for f in F]; band('board_deck',bot,[-un(r) for r in bot],plan(-1))
    pr=[(.0036,0,-90),(.0021,.0004,-66),(.0010,.0012,-42),(.0003,.0024,-18),(0,.0038,-4),(0,.0070,2),(.0002,.0085,14),(.0006,.0097,34),(.0009,.0101,50)]; e=[ring(1,d,h) for d,h,_ in pr]; A=np.r_[arc]; band('board_plis',e,[mix(a) for *_,a in pr],lambda V,m:np.stack([np.tile(A/.0813,m),np.repeat([h/.0101 for _,h,_ in pr],n+1)],1))
    # bolts: flat hex heads in the grip, locknuts under the baseplate. One is red, front left, so he knows his nose
    for s in(-1,1):
        for x in(-.0206,.0206):
            for z in(-.027,.027):
                zc=s*(BC)+z; a=np.array([x]),np.array([zc]); u=upn(*a)[0]*np.array([1,1,1]); c=np.array([x,ys(*a)[0],zc])+u*TH; m='board_vis_or' if s>0 and x<0 and z>0 else 'board_vis'
                o.rev(m,c,u,[(.0047,-.0002),(.0045,.00030),(.0040,.00060),(.0024,.00085)],20); o.rev('board_vis',c,u,[(.0024,.00084),(.0019,.00030),(0,.00022)],6)
                b=np.array([x,H+WR-.0052,zc]); dn=np.array([0,-1.,0]); o.rev('board_acier',b,dn,[(.0062,0),(.0062,.0006),(.0,.0006)],20); o.rev('board_vis',b,dn,[(.0054,.0006),(.0055,.0010),(.0055,.0040),(.0050,.0046),(.0036,.0046)],6); o.rev('board_vis',b,dn,[(.0036,.0046),(.0034,.0058),(.0024,.0061)],16); o.rev('board_acier',b,dn,[(.0024,.0045),(.0024,.0072),(.0019,.0076),(0,.0076)],12)
        R_=(lambda v,n_=False,s=s:(np.asarray(v,float)*np.array([-s,1,-s]))+(0 if n_ else np.array([0,WR,s*AX]))); W=lambda t:R_(kp(t)); dr=R_(KD,True)
        V,T=nets(base,(-.030,.026,zb-.042),(.030,H,zb+.042),(.0021,.0017,.0021)); keep=(np.abs(V[T][:,:,1]-H)<2e-4).all(1); cast(o,V,T[~keep],'b',R_)
        b0=3.0; w=[(.0,0),(.0112,0),(.0117,.0004),(.0117,.0012),(.0112,.0015),(.0,.0015)]; o.rev('board_acier',W(b0),dr,w,28)
        o.rev('board_gomme',W(b0+1.5),dr,[(.0088,0),(.0102,.0006),(.0113,.0025),(.0117,.0055),(.0118,.0085),(.0116,.0120),(.0110,.0150),(.0100,.0160)],32); o.rev('board_gomme',W(24.2),dr,[(.0100,0),(.0113,.0008),(.0117,.0025),(.0112,.0060),(.0101,.0102),(.0092,.0118),(.0082,.0122)],32)
        o.rev('board_acier',W(36.4),dr,[(.0050,0),(.0092,0),(.0097,.0004),(.0097,.0011),(.0092,.0015),(.0050,.0015)],28); o.rev('board_acier',W(37.9),dr,[(.0078,0),(.0081,.0006),(.0081,.0058),(.0074,.0068),(.0055,.0068)],6); o.rev('board_vis',W(44.5),dr,[(.0055,.0),(.0052,.0014),(.0046,.0016)],16); th=[(.0047,.0)]+[(.0047-.0004*(i%2),.0004*(i+1)) for i in range(8)]+[(.0040,.0036),(0,.0036)]; o.rev('board_acier',W(44.5),dr,th,16)
        o.rev('board_gomme',R_(PV+np.array([0,.004,-.0010])),R_(nrm(np.array([0,-.62,.78])),True),[(.0089,.0),(.0089,.0062),(.0082,.0070),(.0066,.0072)],24)
    o=M['truck']; V,T=nets(hanger,(-.066,-.013,-.037),(.066,.045,.034),(.0026,.0018,.0018)); cast(o,V,T,'h',lambda v,n_=False:v)
    for s in(-1,1):
        x=np.array([s,0,0.]); o.rev('board_acier',(0,0,0),x,[(.0,.0640),(.0040,.0640),(.0040,.0975)]+[(.0040-.00035*(i%2),.0975+.0004*(i+1)) for i in range(8)]+[(.0034,.1012),(.0027,.1015),(0,.1015)],16); o.rev('board_acier',(0,0,0),x,[(.0042,.0646),(.0066,.0646),(.0066,.0654),(.0042,.0654)],20); o.rev('board_acier',(0,0,0),x,[(.0042,.0913),(.0066,.0913),(.0068,.0917),(.0066,.0921),(.0042,.0921)],20)
        o.rev('board_acier',(0,0,0),x,[(.0066,.0921),(.0072,.0926),(.0072,.0963),(.0066,.0970),(.0055,.0970)],6,ph=.3); o.rev('board_vis',(0,0,0),x,[(.0055,.0970),(.0053,.0981),(.0044,.0983)],16)
    # wheel: 54 mm, 32 wide, 19 of it touching. Sheet: the printed face on the left half, the tread on the right
    o=M['roue']; R=.027; w=.016; half=[(.0110,.0092),(.0110,.0112),(.0116,.0130),(.0135,.0146),(.0160,.0156),(.0190,.0160),(.0212,.0157),(.0234,.0143),(.0252,.0122),(.0263,.0107),(.0268,.0098),(.0270,.0088)]
    for s in(-1,1):
        x=np.array([s,0,0.]); a0=nrm(np.cross(x,[0,0,1.])); fc=lambda q,r_,r,t:(.25+.243*r/R*math.cos(2*np.pi*q),.5-.486*r/R*math.sin(2*np.pi*q)); o.rev('board_roue',(0,0,0),x,half[::-1],48,fc)
        o.rev('board_roulement',(0,0,0),x,[(.0060,.0100),(.0058,.0100),(.0056,.0104),(.0040,.0104)],24,lambda q,r_,r,t:(.25+.2*r/.011*math.cos(6.2832*q),.5+.4*r/.011*math.sin(6.2832*q))); o.rev('board_roulement',(0,0,0),x,[(.0110,.0101),(.0107,.0104),(.0091,.0104),(.0089,.0100),(.0060,.0100)],36,lambda q,r_,r,t:(.25+.2*r/.011*math.cos(6.2832*q),.5+.4*r/.011*math.sin(6.2832*q)))
    o.rev('board_roue',(0,0,0),(1.,0,0),[(R,-.0088),(R,-.004),(R,.004),(R,.0088)],48,lambda q,r_,r,t:(.625+t/.0088*.115,q))
    with open(OUT,'wb') as f:
        f.write(struct.pack('<i',3)); tot=0
        for nme in('deck','truck','roue'):
            o=M[nme]; b=nme.encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<i',len(o.d)))
            for k_,L in sorted(o.d.items()): V,N,U,T=map(np.concatenate,L[:4]); b=k_.encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<ii',len(V),len(T)*3)+V.astype('<f4').tobytes()+N.astype('<f4').tobytes()+U.astype('<f4').tobytes()+T.astype('<i4').tobytes()); print(nme,k_,len(V),len(T),V.min(0).round(4),V.max(0).round(4)); tot+=len(T)*(1 if nme=='deck' else 2 if nme=='truck' else 4)
        print('triangles on the whole board',tot)
if __name__=='__main__':
    a=sys.argv[1:] or ['mesh','tex']
    if 'mesh' in a: build()
    if 'tex' in a: import board_tex; board_tex.go(a[1:] if a[0]=='tex' and len(a)>1 else None)
