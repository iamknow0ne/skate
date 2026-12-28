# Textures of the skatepark: poured concrete, formed concrete, stone copings, worn steel, tags and posters, weeds, and one map of wear for the whole park.
import numpy as np,os,sys,math,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf
Image.MAX_IMAGE_PIXELS=None
R0=os.environ.get('PAVE') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); A=R0+'/Assets/Pave/Art/'; O=sys.argv[1]+'/' if len(sys.argv)>1 else A+'Park/'; NPZ=sys.argv[2] if len(sys.argv)>2 else R0+'/Geo/park.npz'; ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else None; os.makedirs(O,exist_ok=True)
do=lambda n:ONLY is None or n in ONLY
def noise(h,w,s,seed=0):
    r=np.random.RandomState(seed); o=np.zeros((h,w),np.float32); a=1.
    for k in s:
        f=max(1,int(k/3)); q=gf(r.normal(size=(max(4,h//f),max(4,w//f))).astype(np.float32),k/f,mode='wrap'); q=cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC); o+=q/q.std()*a; a*=.6
    return o/o.std()
def nrm(h,k): dx=(np.roll(h,1,1)-np.roll(h,-1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(dx*dx+dy*dy+1); return dx/l,dy/l,1/l
im8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
def save(n,rgb,h=None,k=1.,sm=None,metal=0.,ao=1.,alpha=None,nn=None):
    Image.fromarray(im8(rgb if alpha is None else np.dstack([rgb,alpha]))).save(O+n+'_d.png'); H,W=rgb.shape[:2]; f=lambda v:np.broadcast_to(np.asarray(v,np.float32),(H,W))
    if nn is not None: Image.fromarray(nn).save(O+n+'_n.png')
    elif h is not None: Image.fromarray(im8(np.dstack(nrm(h,k))*.5+.5)).save(O+n+'_n.png')
    if sm is not None: Image.fromarray(im8(np.dstack([f(metal),f(ao),f(1),f(sm)]))).save(O+n+'_m.png')
def rd(p,s): return np.asarray(Image.open(p).convert('RGB').resize((s,s),Image.LANCZOS)).astype(np.float32)/255
def scan(p,s,big):  # a scanned surface without its large blotches: value around 0, and its normal map
    a=rd(p+'_d.jpg',s); g=a.mean(2); return g-gf(g,big,mode='wrap'),a,np.asarray(Image.open(p+'_n.jpg').convert('RGB').resize((s,s),Image.LANCZOS))
n=2048
if do('beton'):
    g,a,nm=scan(A+'Tex/brushed_concrete',n,150); g/=g.std(); k=rd(A+'Tex/brushed_concrete_m.jpg',n); sand=np.random.RandomState(1).normal(size=(n,n)).astype(np.float32); sand=gf(sand,.8,mode='wrap'); sand/=sand.std(); lo=noise(n,n,[260,90],3)
    v=.605+g*.028+sand*.010+lo*.007; spots=noise(n,n,[2.2],8); v-=np.clip(spots-3.1,0,1)*.13; v+=np.clip(noise(n,n,[1.6],9)-3.2,0,1)*.07; t=noise(n,n,[180,40],5)*.0025; rgb=np.dstack([v*1.012+t,v*1.0,v*.968-t]); r=k[...,1]; r=(r-r.mean())/r.std(); save('beton',rgb,sm=.40-r*.05-sand*.012+g*.02,ao=np.clip(1-np.clip(-g-1.5,0,3)*.06,0,1),nn=nm)
if do('banche'):  # formed concrete: panels 1.2 m wide, tie holes, air bubbles, the pattern of the plywood
    m=2.4; Y,X=np.mgrid[0:n,0:n].astype(np.float32)/n*m; Y=m-Y; g,a,nm=scan(A+'Tex/white_plaster_02',n,120); g/=g.std(); rs=np.random.RandomState(6); v=.60+noise(n,n,[220,70,20],2)*.017; st=gf(rs.normal(size=(n,n)).astype(np.float32),(130,5),mode='wrap'); v+=st/st.std()*.011; pn=np.floor(X/1.2).astype(int)%2; v+=np.where(pn==0,.016,-.013); h=noise(n,n,[90,30],3)*1.2+g*.25; h+=np.where(pn==0,.9,0)
    jx=X%1.2; jx=np.minimum(jx,1.2-jx); v-=np.exp(-(jx/.004)**2)*.13+np.exp(-(jx/.03)**2)*.03; h-=np.exp(-(jx/.004)**2)*6; jy=np.abs(Y-1.15); v-=np.exp(-(jy/.003)**2)*.05; h+=np.exp(-(jy/.004)**2)*2.5
    for x in (.3,.9,1.5,2.1):
        for y in (.35,1.5): d=np.hypot(X-x,Y-y); c=np.clip((.0135-d)/.002,0,1); v=v*(1-c*.72)-np.exp(-((d-.018)/.006)**2)*.03; h-=c*16; dr=np.exp(-((X-x)/.008)**2)*np.clip((y-Y)/.02,0,1)*np.exp(-np.clip(y-Y,0,9)/.16)*.10; v-=dr
    bub=np.zeros((n,n),np.float32)
    for _ in range(1500): x,y=rs.randint(0,n,2); r=abs(rs.normal(0,1.5))+.7; cv2.circle(bub,(int(x*16),int(y*16)),int(r*16),1.,-1,cv2.LINE_AA,4)
    v-=bub*.17; h-=bub*5; v+=g*.012; save('banche',np.dstack([v*1.01,v,v*.972]),h,.35,sm=.36+st/st.std()*.03-bub*.2,ao=1-bub*.5)
if do('margelle'):  # stone strip along every lip: blocks of half a metre, rounded at the joints. 2 m by .32
    w,hh=2048,512; g=np.asarray(Image.open(A+'Gen/granit_d.png').convert('RGB')).astype(np.float32)/255; g=np.tile(g,(1,2,1)); q=int(2048/2*1.1); f=cv2.resize(g,(q*2,q),interpolation=cv2.INTER_AREA)[:int(hh*.32/.5),:w]; f=cv2.resize(f,(w,hh),interpolation=cv2.INTER_CUBIC); g1=f.mean(2); g1-=g1.mean(); X=(np.arange(w)/w*2)[None].repeat(hh,0); Y=(np.arange(hh)/hh*.32)[:,None].repeat(w,1); b=np.floor(X/.5).astype(int)%4; j=np.minimum(X%.5,.5-X%.5); ton=np.array([.025,-.02,.005,-.012])[b]; v=.61+g1*1.05+ton+noise(hh,w,[40,12],4)*.01; dj=np.exp(-(j/.0035)**2); v=v*(1-dj*.62)-np.exp(-(j/.02)**2)*.03; e=np.minimum(Y,.32-Y); v=v*(1-np.exp(-(e/.003)**2)*.5); h=-np.clip(1-j/.006,0,1)**2*9-np.clip(1-e/.004,0,1)**2*6+g1*14
    save('margelle',np.dstack([v*1.0,v*.99,v*.965]),h,.35,sm=.42+g1*.6-dj*.2+noise(hh,w,[60,9],7)*.03,ao=1-dj*.6)
if do('acier'):  # pipe: 2 m long, once round; the top (middle of the picture) is ground bright, rust and paint are left at the sides
    w,hh=2048,256; V=np.abs(np.arange(hh)/hh-.5)[:,None].repeat(w,1)*2; L=lambda s,sd:(lambda q:q/q.std())(gf(np.random.RandomState(sd).normal(size=(hh,w)).astype(np.float32),s,mode='wrap')); wear=np.clip(1.15-V*2.1+L((5,60),1)*.10+L((2,8),2)*.07,0,1); wear=wear*wear*(3-2*wear); rust=np.clip((L((7,16),3)*.45+L((1.6,2.2),4)*.4+V*1.25-1.0)*1.5,0,1)*(1-wear*.92); scr=L((.7,45),5); scr2=L((.6,14),6); st=.56+scr*.035*wear+scr2*.022*wear+L((14,50),7)*.02; steel=np.dstack([st,st*.985,st*.96]); mill=np.dstack([.30+L((6,9),8)*.02]*3)*np.array([1.,.96,.92]); rc=np.dstack([.36+L((2,3),9)*.05,.205+L((2,3),9)*.035,.12+L((2,3),9)*.02]); c=mill*(1-wear[...,None])+steel*wear[...,None]; c=c*(1-rust[...,None])+rc*rust[...,None]
    save('acier',c,L((2,3),9)*rust*1.4+scr*.25*wear,.5,sm=.34+wear*.38+scr*.03*wear-rust*.22,metal=np.clip(1-rust*1.05,0,1)*(.75+.25*wear))
if do('granit'):  # flamed grey granite for ledges and stairs, a metre to the tile
    g=np.asarray(Image.open(A+'Gen/granit_d.png').convert('RGB')).astype(np.float32)/255; g1=g.mean(2); g1-=gf(g1,120,mode='wrap'); q=g1.shape[0]; v=.575+g1*1.0+noise(q,q,[200,60],4)*.012; save('granit',np.dstack([v*1.0,v*.992,v*.972]),g1*14,.35,sm=.40+g1*.6+noise(q,q,[80,9],7)*.03)
# ---------- the map of wear: how much darker or lighter, how much smoother, and the grooves, for every spot of the park (7.5 mm a dot)
if do('usure'):
    D=np.load(NPZ); PX=float(D['PX']); AW,AH=D['A']; PX0,PZ0=D['P0']; SX=float(D['SX']); S,DK,M,Q2=D['S']; AX,AZ,AR,BZ,BR=D['AB']; XW,XE,ZB,XP0,XP1,ZP1,ZQ1,XS,xk,ZF,ZE,zx=D['W']; f16,f12=D['feet']; LP=D['LP']; LS=D['LS']; H0=float(D['H0']); LA,LB,PD,FRL,PL=D['LA'],D['LB'],D['PD'],D['FRL'],D['PL']; XB0,XB1=D['XB']; Z0,Z1,xe=D['stair']; rs=np.random.RandomState(21)
    class Cv:  # a sheet in metres, a to the right, h upwards
        def __init__(s,L,H,a0=0.,h0=0.,seed=0): s.L,s.H,s.a0,s.h0=L,H,a0,h0; s.w,s.h=int(math.ceil(L/PX)),int(math.ceil(H/PX)); s.m=np.ones((s.h,s.w),np.float32); s.s=np.zeros_like(s.m); s.g=np.zeros_like(s.m); s.nz=noise(s.h,s.w,[60,14],seed); s.fine=noise(s.h,s.w,[4,1.5],seed+1)
        def p(s,a,h): return ((np.asarray(a)-s.a0)/PX,(np.asarray(h)-s.h0)/PX)
        def line(s,P,w,k,dep=0.,sm=0.,brk=0.,soft=0.):  # P in metres, w wide, k how dark
            P=np.array(P,float); x,y=s.p(P[:,0],P[:,1]); pad=int((w+soft*3)/PX)+4; x0,x1,y0,y1=int(max(0,x.min()-pad)),int(min(s.w,x.max()+pad)),int(max(0,y.min()-pad)),int(min(s.h,y.max()+pad))
            if x1-x0<2 or y1-y0<2: return
            t=np.zeros((y1-y0,x1-x0),np.float32); q=np.round(np.stack([x-x0,y-y0],1)*16).astype(np.int32); wp=w/PX; cv2.polylines(t,[q.reshape(-1,1,2)],False,min(1.,wp),max(1,int(round(wp))),cv2.LINE_AA,4)
            if soft>0: t=cv2.GaussianBlur(t,(0,0),soft/PX)
            if brk: t=t*np.clip(1+brk*(s.nz[y0:y1,x0:x1]*.7+s.fine[y0:y1,x0:x1]*.6)-brk*.35,0,1.25)
            s.m[y0:y1,x0:x1]*=1-np.clip(t*k,-.6,.95); s.s[y0:y1,x0:x1]+=t*sm; s.g[y0:y1,x0:x1]-=t*dep
        def joint(s,P): s.line(P,.0075,.62,1.,-.1); s.line(P,.03,.12,0,0,.8,.012)
        def blot(s,a,h,r,k,sm=0.,wob=.35,ring=0.):
            x,y=s.p(a,h); q=int(r*1.8/PX)+2; x0,x1,y0,y1=int(max(0,x-q)),int(min(s.w,x+q)),int(max(0,y-q)),int(min(s.h,y+q))
            if x1-x0<2 or y1-y0<2: return
            Y,X=np.mgrid[y0:y1,x0:x1]; d=np.hypot(X-x,Y-y)*PX/r+s.nz[y0:y1,x0:x1]*wob*.5; t=np.clip((1-d)/.12,0,1); s.m[y0:y1,x0:x1]*=1-t*k-np.exp(-((d-1)/.05)**2)*ring; s.s[y0:y1,x0:x1]+=t*sm
        def crack(s,a,h,ang,L,k=.5):
            P=[(a,h)]; n=int(L/.03); an=ang
            for i in range(n):
                an+=rs.normal(0,.28)-(an-ang)*.1; a+=math.cos(an)*.03; h+=math.sin(an)*.03; P.append((a,h))
                if rs.rand()<.012: s.crack(a,h,an+rs.choice([-1,1])*rs.uniform(.5,1.1),L*.35,k*.8)
            s.line(P,.004,k*1.6,.5,0,.6); s.line(P,.03,.06,0,0,1,.015)
        def scuff(s,a,h,ang,L,k,bend=0.,w=.035):  # rubber left by one wheel
            P=[];
            for i in range(17): t=i/16; P.append((a,h)); a+=math.cos(ang)*L/16; h+=math.sin(ang)*L/16; ang+=bend/16
            s.line(P,w,k,0,.10,.4,.010)
    # ----- the bowl's walls, unrolled in one piece
    L=float(LS[-1]); B=Cv(L,H0,seed=31); a=(np.arange(B.w)+.5)*PX; h=((np.arange(B.h)+.5)*PX)[:,None]; np_=18; e=np.linspace(0,L,np_+1); ton=rs.uniform(-.065,.055,np_); B.m*=1+ton[np.clip(np.searchsorted(e,a)-1,0,np_-1)][None]; B.m*=1+.030*B.nz+.03*(1-np.abs(h/H0*2-1))
    for x in e[1:-1]: B.joint([(x+rs.uniform(-.004,.004),y) for y in np.linspace(0,H0,24)])
    up=np.clip((h-(H0-.55))/.55,0,1); B.m*=1-.20*up**2*(1+.35*B.nz+.3*B.fine); B.m*=1-.10*np.exp(-(h/.10)**2)*(1+.4*B.nz)
    for _ in range(330):  # carving lines: up the wall, along it, down again
        c=rs.uniform(-2,L+2); wd=rs.uniform(1.2,4.6); top=min(H0-.02,rs.beta(3.2,1.7)*H0*1.05); k=rs.uniform(.05,.21)*(1.25 if rs.rand()<.2 else 1); t=np.linspace(-1,1,40); u=1-np.abs(t)**rs.uniform(1.7,2.6); P=np.stack([c+t*wd/2*(1+.12*np.sin(t*3)),u*top-.02],1); 
        for q in (0,rs.uniform(.10,.19)): B.line(P+np.array([q*.55,-q]),rs.uniform(.022,.038),k,0,.07,.45,.008)
    for _ in range(170): B.scuff(rs.uniform(0,L),H0-rs.uniform(.03,.9)**1.2,rs.choice([math.pi/2,-math.pi/2,.3,2.8,1.1,2.0])+rs.normal(0,.25),rs.uniform(.08,.5),rs.uniform(.12,.42),rs.normal(0,.7),rs.uniform(.02,.045))
    for _ in range(210):  # runs of rust water and wax from the coping
        x=rs.uniform(0,L); l=rs.gamma(2.2,.16); w=rs.uniform(.008,.035); P=[(x+rs.normal(0,.002),H0-y) for y in np.linspace(0,l,14)]; B.line(P,w,rs.uniform(.08,.30),0,0,.8,.004)
    for _ in range(9): B.crack(rs.uniform(0,L),rs.uniform(.1,1.6),rs.uniform(0,6.28),rs.uniform(.6,2.),.45)
    # ----- quarter pipes: along the lip, and from the lip downwards
    R=dict(zip([str(q) for q in D['names']],D['strips'])); Q={}
    for i,nm in enumerate(('q16','q12')):
        y,l,H=R[nm]; q=Q[nm]=Cv(l,H,seed=41+i*7); h=((np.arange(q.h)+.5)*PX)[:,None]; a=(np.arange(q.w)+.5)*PX; e=np.linspace(0,l,5); ton=rs.uniform(-.05,.05,4); q.m*=1+ton[np.clip(np.searchsorted(e,a)-1,0,3)][None]; q.m*=1+.03*q.nz; [q.joint([(x,0),(x,H)]) for x in e[1:-1]]; q.m*=1-.17*np.clip((h-(H-.5))/.5,0,1)**2*(1+.4*q.nz); q.m*=1-.09*np.exp(-(h/.12)**2)
        for _ in range(95): x=l/2+rs.normal(0,l*.24); tp=rs.beta(3.5,1.4)*H; k=rs.uniform(.05,.2); sl=rs.normal(0,.16); P=[(x+sl*t,t*tp) for t in np.linspace(0,1,14)]; [q.line(np.array(P)+np.array([d_,0]),rs.uniform(.02,.036),k,0,.07,.45,.008) for d_ in (0,.2)]
        for _ in range(70): q.scuff(l/2+rs.normal(0,l*.26),H-rs.uniform(.02,.7),rs.choice([1.57,-1.57,.4,2.7])+rs.normal(0,.25),rs.uniform(.08,.4),rs.uniform(.12,.42),rs.normal(0,.6),rs.uniform(.02,.045))
        for _ in range(55): x=rs.uniform(0,l); d_=rs.gamma(2.2,.13); q.line([(x,H-t) for t in np.linspace(0,d_,10)],rs.uniform(.008,.03),rs.uniform(.08,.28),0,0,.8,.004)
    # ----- the plan
    PW=SX-.1; P=Cv(PW,AH*PX,PX0,PZ0,seed=61); X=(PX0+(np.arange(P.w)+.5)*PX)[None].astype(np.float32); Z=(PZ0+(np.arange(P.h)+.5)*PX)[:,None].astype(np.float32); P.m*=1+.030*P.nz+.016*noise(P.h,P.w,[230,90],63); mk=lambda x0,x1,z0,z1:(slice(max(0,int((z0-PZ0)/PX)),max(0,int((z1-PZ0)/PX))),slice(max(0,int((x0-PX0)/PX)),max(0,int((x1-PX0)/PX))))
    lip=Image.new('L',(P.w,P.h),0); dl=ImageDraw.Draw(lip); dl.polygon([tuple(q) for q in np.stack(P.p(LP[:,0],LP[:,1]),1)],fill=255); lip=np.asarray(lip)>0; d_out=cv2.distanceTransform((~lip).astype(np.uint8),cv2.DIST_L2,5)*PX
    def panels(xs,zs,amp=.05):
        for i in range(len(xs)-1):
            for j in range(len(zs)-1): P.m[mk(xs[i],xs[i+1],zs[j],zs[j+1])]*=1+rs.uniform(-amp,amp)
        for x in xs[1:-1]: P.joint([(x,zs[0]),(x,zs[-1])])
        for z in zs[1:-1]: P.joint([(xs[0],z),(xs[-1],z)])
    panels([xk-.8,10.1,13.2,16.3,19.4,22.5,25.6,XS],[ZF-.1,17.2,20.35,23.4,ZP1],.055); panels([-.2,3.1,6.2,9.3,12.4,15.5,18.6,21.7,f12+.2],[ZP1,29.5,32.6,ZQ1],.055); panels([8.3,11.4,14.5,17.6,XB0,22.3,XB1,XS],[ZQ1,38.7],.05); P.joint([(8.3,ZQ1),(XS,ZQ1)]); P.joint([(xk,ZP1),(f12,ZP1)]); P.joint([(xk,ZE),(XS,ZE)]); P.joint([(XB0,ZB-.12),(XB1,ZB-.12)]); P.joint([((XB0+XB1)/2,ZB-.12),((XB0+XB1)/2,42.5)])
    panels([XW+.3,-14.3,AX,-6.3,XE-.35],[21.0,24.6,28.2,AZ,34.6,38.7],.045); panels([XW-4,XW,-15.7,-13.1,-10.5,-7.9,-5.3,-2.7,-.2,2.2,XP1,xk],[14.0,18.4],.05); panels([XE,-.0,XP1],[18.5,22.3,ZP1],.03); P.joint([(XE-.2,18.4),(XE-.2,ZP1)]); P.joint([(XP0+.2,17.2),(XP0+.2,ZP1)])
    for z in (20.6,23.2,25.8): P.joint([(XW-4,z),(XW,z)])
    for x in (.5,3.,5.5): P.joint([(x,36),(x,38.7)])
    bf=np.array(LP)[:,:2]+np.array(LP)[:,2:4]*0; rr=np.hypot(X-AX,Z-AZ)  # the bowl's floor: its own pour, a joint where the walls start
    t_=np.clip(((AZ-LP[:,1])-3.6)/4,0,1); dep=1.8-.6*t_*t_*(3-2*t_); wd=2.1*np.sin(np.arccos(1-dep/2.1)); fl=np.stack([LP[:,0]+LP[:,2]*wd,LP[:,1]+LP[:,3]*wd],1); im=Image.new('L',(P.w,P.h),0); ImageDraw.Draw(im).polygon([tuple(q) for q in np.stack(P.p(fl[:,0],fl[:,1]),1)],fill=255); inf=np.asarray(im)>0; P.m[lip]=1+.030*P.nz[lip]-.035; P.g[lip]=0; P.s[lip]=0; P.joint(np.r_[fl,fl[:1]]); P.joint([(AX-3.,AZ-3.9),(AX+3.,AZ-3.9)]); di=cv2.distanceTransform(inf.astype(np.uint8),cv2.DIST_L2,5)*PX; P.m*=1-inf*.09*np.exp(-(di/.12)**2); P.m*=1-inf*(.13*np.exp(-(rr/1.1)**2)*(1+.6*P.nz)+.10*np.exp(-(rr/.35)**2)); ln=np.clip(1-np.abs(np.arctan2(Z-AZ,X-AX)*7/3.1416%1-.5)*2,0,1)*inf*np.exp(-(rr/2.2)**2)*np.clip(P.nz,0,2)*.05; P.m*=1-ln
    deck=(X>XW)&(X<XE)&(Z>18.4)&(Z<ZB); P.m*=1-deck*(~lip)*.10*np.exp(-np.clip(d_out-.36,0,9)/.16)*(1+.5*P.nz)
    dirt=np.zeros((P.h,P.w),np.float32)  # dust and rain gather at the foot of what stands on the slab
    for q in ((LA[0],LA[1],LA[2],LA[3]),(LB[0],LB[1],LB[2],ZB),(PD[0],PD[1],PD[2],PD[3]),*[(p[0],p[1],p[2],p[3]) for p in PL],(XE-.6,8.5,ZQ1,36.),(XE,XP1,ZP1-.02,ZP1),(XP1,xe+.45,24.5,25.),(XP1,6.4,Z0,Z1),(f12+1.,XS,26.18,26.2),(f12+1.,XS,35.8,35.82)): dirt[mk(q[0],q[1],q[2],max(q[3],q[2]+.03))]=1
    dirt[mk(PD[0]+.03,PD[1]-.03,PD[2]+.03,PD[3]-.03)]=0
    dd=cv2.distanceTransform((dirt<.5).astype(np.uint8),cv2.DIST_L2,5)*PX; P.m*=1-np.clip(.24*np.exp(-dd/.07)*(1+.5*P.nz)+.10*np.exp(-dd/.35)*(1+.8*P.nz),0,.6)
    P.m*=1-.12*np.exp(-np.abs(X-f16)/.12)*((Z>ZP1)&(Z<ZQ1)); P.m*=1-.12*np.exp(-np.abs(X-f12)/.12)*((Z>26.2)&(Z<35.8))
    wet=noise(P.h,P.w,[170,60],71); onS=((X>f16)&(X<XS)&(Z>17.2)&(Z<38.7)|(deck&~lip)).astype(np.float32); w1=np.clip((wet-1.05)/.10,0,1); P.m*=1-onS*(w1*.055+np.exp(-((wet-1.05)/.035)**2)*.075+np.exp(-((wet-1.32)/.03)**2)*.05); P.s+=onS*w1*.05
    lane=lambda x0,x1,z0,z1,n,k,sp=.05:[P.scuff(rs.uniform(x0,x1),rs.normal((z0+z1)/2,(z1-z0)/4),rs.choice([0,math.pi])+rs.normal(0,sp),rs.uniform(.4,2.8),k*rs.uniform(.4,1.4),rs.normal(0,.12),rs.uniform(.02,.04)) for _ in range(n)]
    lane(0,24,27,35.4,240,.10,.09); lane(6.5,13,20.6,24.2,110,.15,.07); lane(10,20,16.9,17.8,90,.13); lane(10,20,18.4,19.3,60,.10); lane(12,22,23.3,24.7,70,.11); lane(8,20,37.2,38.3,90,.12); lane(17,26,17.3,19.7,60,.10); lane(-2,8,36.4,38.5,60,.09); lane(-6,5,21,23.6,80,.11); lane(-17,7,15.3,17.8,60,.07,1.5)
    for _ in range(46):  # powerslides: four wheels sideways
        x,z=(rs.uniform(1.5,23),rs.uniform(27.2,35)) if rs.rand()<.6 else (rs.uniform(7.5,24),rs.uniform(17.5,26)); an=rs.choice([0,math.pi])+rs.normal(0,.25); b=rs.normal(0,.5); l=rs.uniform(.5,1.9); k=rs.uniform(.12,.38)
        for q in ((0,0),(.04,.20),(.36,.02),(.40,.21)): c,s=math.cos(an+1.35),math.sin(an+1.35); P.scuff(x+q[0]*c-q[1]*s,z+q[0]*s+q[1]*c,an,l*rs.uniform(.8,1.05),k*rs.uniform(.7,1.1),b,rs.uniform(.026,.046))
    for _ in range(85): x_,z_,l_,k_=xe+.2+abs(rs.normal(0,1.1)),(Z0+Z1)/2+rs.normal(0,.75),rs.uniform(.15,1.1),rs.uniform(.06,.24); [P.scuff(x_,z_+o_,rs.normal(0,.12),l_,k_,rs.normal(0,.15),rs.uniform(.026,.04)) for o_ in (0,.2)]
    for _ in range(240): x,z=rs.uniform(0,XS),rs.uniform(17,38.6); P.blot(x,z,rs.uniform(.008,.016),rs.uniform(.25,.6),.05,.5)  # chewing gum
    for _ in range(16): P.blot(rs.uniform(1,26),rs.uniform(18,38),rs.uniform(.05,.22),rs.uniform(.06,.16),.08,.9,.05)
    for x,z,an,l in ((13.2,20.35,.9,2.2),(19.4,29.5,2.4,2.6),(9.3,32.6,-.8,2.4),(16.3,23.4,.5,1.8),(22.5,20.35,2.2,1.6),(3.1,29.5,1.1,2.),(-14.3,28.2,2.5,1.8),(-6.3,34.6,.6,2.),(-6.0,24.6,-.4,1.6),(11.4,35.7,1.2,1.5),(1.0,22.3,.7,1.9),(-11.,29.5,1.,2.4),(-9.4,33.,-.4,1.9),(24.2,38.,2.8,1.4)): P.crack(x,z,an,l,.5)
    # ----- into one sheet
    m=np.ones((AH,AW),np.float32); s=np.zeros_like(m); g=np.zeros_like(m)
    def put(c,x,y,a0=0,l=None): i0=int(round(a0/PX)); w=c.w-i0 if l is None else min(c.w-i0,int(l/PX)); x,y=int(round(x/PX)),int(round(y/PX)); hh=min(c.h,AH-y); w=min(w,AW-x); [np.copyto(d[y:y+hh,x:x+w],q[:hh,i0:i0+w]) for d,q in ((m,c.m),(s,c.s),(g,c.g))]
    put(P,0,0); 
    for i0,i1,r in D['BS']: put(B,SX,R[f'bol{r}'][0],LS[i0],LS[i1]-LS[i0]+.15 if i1<len(LS)-1 else None)
    put(Q['q16'],SX,R['q16'][0]); put(Q['q12'],SX,R['q12'][0])
    m=np.clip(m,.1,1.6); c=.36; dn=np.sqrt(np.clip(1-np.sqrt(np.minimum(m,1)),0,1)); upv=np.sqrt(np.clip((np.sqrt(np.maximum(m,1)*c)-math.sqrt(c))/(1-math.sqrt(c)),0,1)); al=.5-.5*dn+.5*upv; gx,gy,_=nrm(g,1.1); al,s,gx,gy=[q[::-1] for q in (al,s,gx,gy)]  # pictures start at the top
    Image.fromarray(im8(np.dstack([al,(-gy)*.5+.5,.5+s*.5*1.6,gx*.5+.5]))).save(O+'usure_det_m.png'); Image.fromarray(im8(np.clip(m[::-1]*.6,0,1))).resize((2048,1024),Image.LANCZOS).save(O+'../wear_view.png') if ONLY else None
# ---------- flat pictures: tags, posters, stickers, rust, water. 4096 square, the cells are those of park_geo.py
if do('tags'):
    N=4096; U=N//8; col=np.zeros((N,N,3),np.float32); al=np.zeros((N,N),np.float32); sm=np.full((N,N),.35,np.float32); met=np.zeros((N,N),np.float32); rs=np.random.RandomState(5)
    # letters are skeletons, so that every name is written by hand and not by a font: strokes in a box 1 high
    K={'M':[[(0,0),(.12,1.05),(.36,.35),(.62,1.08),(.72,0)]],'O':[[(.38,1),(.05,.75),(.08,.2),(.4,0),(.68,.3),(.62,.8),(.3,1.02)]],'K':[[(.08,1.05),(.05,0)],[(.62,1.),(.08,.42),(.3,.5),(.72,-.05)]],'A':[[(0,0),(.32,1.08),(.6,-.05)],[(.02,.38),(.62,.44)]],'N':[[(.02,-.02),(.1,1.05),(.52,.02),(.62,1.1)]],'U':[[(.02,1.),(.05,.2),(.32,0),(.56,.25),(.58,1.05)]],'I':[[(.1,1.05),(.07,0)]],'T':[[(-.05,.98),(.62,1.05)],[(.3,1.),(.24,-.05)]],'Z':[[(0,.95),(.6,1.03),(.02,.02),(.66,.05)]],'L':[[(.1,1.08),(.02,.05),(.5,0)]],'S':[[(.58,.92),(.25,1.04),(.05,.75),(.5,.42),(.4,.05),(-.02,.1)]],'E':[[(.55,1.),(.1,.95),(.04,.05),(.55,0)],[(.08,.5),(.46,.54)]],'R':[[(.05,0),(.08,1.02),(.5,.95),(.48,.58),(.1,.48),(.6,-.06)]],'V':[[(0,1.05),(.28,-.02),(.62,1.08)]],'B':[[(.06,0),(.08,1.03),(.48,.9),(.12,.54),(.56,.3),(.35,0),(.02,.02)]],'P':[[(.05,-.05),(.08,1.02),(.52,.9),(.45,.52),(.08,.46)]],'3':[[(.05,.95),(.45,.95),(.2,.55),(.52,.28),(.25,0),(0,.1)]],'!':[[(.1,1.1),(.06,.35)],[(.05,.05),(.06,.0)]],'D':[[(.05,0),(.08,1.02),(.55,.75),(.5,.2),(.02,0)]],'G':[[(.58,.88),(.28,1.04),(.02,.5),(.3,0),(.6,.2),(.58,.48),(.36,.46)]]}
    def spl(P,n=14):  # a smooth line through the points
        P=[P[0]]+list(P)+[P[-1]]; o=[]
        for i in range(1,len(P)-2):
            a,b,c,d=[np.array(q,float) for q in P[i-1:i+3]]
            for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)*(1-.35)+.35*(b+(c-b)*t))
        return np.array(o+[np.array(P[-1],float)])
    def word(s,x,y,h,gap=.16,lean=.18,jit=.05,seed=0):
        r=np.random.RandomState(seed); o=[]
        for ch in s:
            if ch==' ': x+=h*.45; continue
            k=1+r.uniform(-.12,.12); dy=r.uniform(-jit,jit)*h; g=[]
            for P in K[ch]: q=spl([(a+r.normal(0,.02),b+r.normal(0,.02)) for a,b in P]); g.append(np.stack([x+(q[:,0]+q[:,1]*lean)*h*k,y+dy+q[:,1]*h*k],1))
            o.append(g); x+=(max(p[0] for P in K[ch] for p in P)+gap)*h*k
        return o,x
    def mask(st,w,W_,H_,vary=0.,seed=0):  # strokes as wide as w; y counts upwards
        t=np.zeros((H_,W_),np.float32); r=np.random.RandomState(seed)
        for g in st:
            for q in g:
                if vary: 
                    L=len(q); ww=w*(1+vary*np.sin(np.linspace(0,7,L)+r.uniform(0,6)))*np.clip(np.minimum(np.arange(L),np.arange(L)[::-1])/3+.45,0,1)
                    for i in range(L-1): cv2.line(t,(int(q[i][0]*16),int((H_-q[i][1])*16)),(int(q[i+1][0]*16),int((H_-q[i+1][1])*16)),1.,max(1,int(ww[i])),cv2.LINE_AA,4)
                else: cv2.polylines(t,[np.round(np.stack([q[:,0],H_-q[:,1]],1)*16).astype(np.int32).reshape(-1,1,2)],False,1.,max(1,int(w)),cv2.LINE_AA,4)
        return t
    def drips(t,n,L,w,seed=0):
        r=np.random.RandomState(seed); H_,W_=t.shape; ys,xs=np.where(t>.9)
        for i in r.randint(0,len(ys),n): l=int(r.gamma(2,L/2)); cv2.line(t,(int(xs[i]),int(ys[i])),(int(xs[i]),min(H_-3,int(ys[i])+l)),1.,w,cv2.LINE_AA); cv2.circle(t,(int(xs[i]),min(H_-4,int(ys[i])+l)),w,1.,-1,cv2.LINE_AA)
        return t
    def put(cx,cy,rgb,a,s=None,m=None):
        y,x=int(cy*U),int(cx*U); h_,w_=a.shape; col[y:y+h_,x:x+w_]=rgb; al[y:y+h_,x:x+w_]=a
        if s is not None: sm[y:y+h_,x:x+w_]=s
        if m is not None: met[y:y+h_,x:x+w_]=m
    fl=lambda c,h_,w_:np.broadcast_to(np.array(c,np.float32),(h_,w_,3))
    def tag(cx,cy,w,h,s,c,sz,wd,drip=6,extra='',lean=.2,seed=1,vary=.3,spray=True):
        W_,H_=int(w*U),int(h*U); st,x=word(s,0,0,sz*H_,lean=lean,seed=seed); sx=min(1.,(W_*.9)/x); st=[[q*np.array([sx,1])+np.array([W_*.04,H_*.30]) for q in g] for g in st]; x=x*sx+W_*.04
        if 'c' in extra: st.append([spl([(W_*.10+a*W_*.13,H_*(.30+sz*1.12)+b*H_*.13) for a,b in ((0,0),(.05,1),(.3,.35),(.5,1.15),(.72,.35),(.98,1),(1,0),(0,0))],6)])
        if 'u' in extra: st.append([spl([(W_*.06,H_*.18),(W_*.5,H_*.13),(x*.98,H_*.2),(x*.9,H_*.12)])])
        if 'a' in extra: st.append([spl([(x*.9,H_*.16),(W_*.93,H_*.24)]),np.array([(W_*.88,H_*.28),(W_*.94,H_*.24),(W_*.885,H_*.17)])])
        if 'h' in extra: st.append([spl([(W_*.14,H_*.9),(W_*.4,H_*.96),(W_*.62,H_*.88)])])
        t=mask(st,wd,W_,H_,vary,seed); drips(t,drip,H_*.10,max(2,int(wd*.22)),seed) if drip else 0
        if spray: b=cv2.GaussianBlur(t,(0,0),wd*.55); nz=np.random.RandomState(seed).uniform(size=t.shape); t=np.maximum(cv2.GaussianBlur(t,(0,0),wd*.07),(nz<np.clip(b-.05,0,1)*.30).astype(np.float32)*.55)
        t=np.clip(t*(1+.10*noise(H_,W_,[24,3],seed)),0,1)*.94; put(cx,cy,fl(c,H_,W_),t)
    tag(0,0,3,1.5,'MOKA',(.035,.035,.04),.50,30,9,'cu',seed=3); tag(3,0,2.5,1.5,'NUIT',(.05,.06,.16),.50,24,5,'ua',.28,seed=5); tag(5.5,0,2.5,1.5,'ZOLA 3',(.30,.045,.05),.42,20,6,'h',.1,seed=8); tag(0,1.5,2,1.5,'SEV',(.78,.78,.76),.5,26,7,'u',.2,seed=9); tag(2,1.5,2,1.5,'BRIO',(.03,.035,.035),.42,15,0,'a',.25,seed=12,vary=.45,spray=False)
    # the big piece: chrome letters, black outline, thin white halo
    W_,H_=4*U,int(1.75*U); st,x=word('PAVES',0,0,.60*H_,gap=.30,lean=.06,jit=.04,seed=4); sx=W_*.84/x; st=[[q*np.array([sx,1])+np.array([W_*.065,H_*.19]) for q in g] for g in st]; body=mask(st,H_*.17,W_,H_); body=cv2.GaussianBlur(body,(0,0),7); body=np.clip((body-.5)*6+.5,0,1); D_=lambda r:cv2.dilate(body,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))); out=D_(12); sh=np.maximum.reduce([np.roll(out,(i,-i),(0,1)) for i in range(0,34,3)]); halo=cv2.dilate(np.maximum(sh,out),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))
    yy=np.linspace(0,1,H_)[:,None]; nz=noise(H_,W_,[40,8,2],14); chrome=np.dstack([.60+.05*nz+.10*(yy<.5)]*3)*np.array([1.,1.01,1.03]); c=fl((.80,.80,.78),H_,W_)*1.; 
    for a_,cc in ((np.maximum(sh,out),(.028,.028,.032)),): c=c*(1-a_[...,None])+np.array(cc)*a_[...,None]
    c=c*(1-body[...,None])+chrome*body[...,None]; hl=mask([[q+np.array([-H_*.035,H_*.035]) for q in g] for g in st],5,W_,H_)*body; c=c*(1-hl[...,None]*.7)+.93*hl[...,None]*.7; a_=drips(np.clip(cv2.GaussianBlur(halo,(0,0),1.5),0,1),10,H_*.05,5,3); put(4,1.5,c,np.clip(a_*(.95+.03*nz),0,1),.35+body*.2,body*.55)
    F=lambda names,s:next((ImageFont.truetype(p,s) for p in names if os.path.exists(p)),None) or ImageFont.load_default(s)
    CB=['/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf','/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf']; SB=['/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf']; SR=['/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf','/System/Library/Fonts/Supplemental/Arial.ttf']
    pw,ph=int(1.25*U),int(1.75*U)
    def fit(d,s,f,x0,x1,y,fill,mx=400): 
        z=mx
        while z>8 and d.textlength(s,font=F(f,z))>x1-x0: z-=4
        q=F(f,z); b=d.textbbox((0,0),s,font=q); d.text((x0-b[0],y-b[1]),s,font=q,fill=fill); return y+b[3]-b[1]
    def poster(i,draw,bg):
        im=Image.new('RGB',(pw,ph),bg); d=ImageDraw.Draw(im); draw(im,d); a=np.asarray(im).astype(np.float32)/255; r=np.random.RandomState(i+70); nz=noise(ph,pw,[90,20,5],i+7); fold=np.clip(1-np.abs(np.linspace(0,1,ph)[:,None]-.5)/.004,0,1)*.10+np.clip(1-np.abs(np.linspace(0,1,pw)[None]-.5)/.005,0,1)*.08; wr=gf(r.normal(size=(ph,pw)),(26,9)); wr/=wr.std(); a=a*(.90+.035*nz-fold+.022*wr)[...,None]; a=a*.88+.06; Y,X=np.mgrid[0:ph,0:pw]; e=np.minimum(np.minimum(X,pw-X),np.minimum(Y,ph-Y)).astype(np.float32); t=noise(ph,pw,[34,9,3],i+20); m_=np.clip((e-3+np.minimum(0,t+1.55)*34)/2,0,1); cn=np.hypot(X-pw*(i%2),Y-ph*.02)/pw; m_*=np.clip((cn-.16-.05*t)/.012,0,1); lift=np.exp(-np.clip(e,0,99)/9)*.10; a=a*(1-lift[...,None])+.75*lift[...,None]; put(i*1.25,3.25,a,m_,.28)
    def p0(im,d):
        d.rectangle([0,0,pw,ph],fill=(222,214,196)); 
        for k in range(7): r=pw*(.40-.050*k); d.ellipse([pw*.5-r,ph*.45-r,pw*.5+r,ph*.45+r],fill=(26,38,64) if k%2==0 else (222,214,196))
        y=fit(d,'BÉTON DOUX',CB,40,pw-40,46,(26,38,64)); y=fit(d,'EXPOSITION',CB,40,pw-40,int(ph*.755),(196,62,40)); y=fit(d,'architectures courbes, 1962 - 1989',SR,40,pw-40,y+18,(26,38,64)); fit(d,'galerie du quai creux   12.05 > 30.08',SB,40,pw-40,y+16,(26,38,64))
    def p1(im,d):
        d.rectangle([0,0,pw,ph],fill=(196,58,36)); d.polygon([(0,int(ph*.62)),(pw,int(ph*.38)),(pw,int(ph*.60)),(0,int(ph*.84))],fill=(18,18,20)); y=fit(d,'COUPE',CB,36,pw-36,40,(240,232,214)); y=fit(d,'DU BOWL',CB,36,pw-36,y+20,(240,232,214)); fit(d,'douze mètres, zéro frein',SB,60,pw-60,int(ph*.60),(240,232,214)); y=fit(d,'SAM. 21 JUIN  14 H',CB,36,pw-36,int(ph*.86),(18,18,20))
    def p2(im,d):
        d.rectangle([0,0,pw,ph],fill=(18,20,22)); r=np.random.RandomState(4)
        for k in range(26): h_=abs(math.sin(k*.55)*.9+.25*r.normal())*ph*.26; x=40+k*(pw-80)/26; d.rectangle([x,ph*.42-h_/2,x+(pw-80)/26*.55,ph*.42+h_/2],fill=(224,190,70))
        fit(d,'LES RESSORTS',CB,36,pw-36,44,(236,232,222)); y=fit(d,'EN CONCERT',CB,36,int(pw*.72),int(ph*.62),(224,190,70)); y=fit(d,'jeudi 26 juin, 20 h 30',SB,36,pw-36,y+26,(236,232,222)); fit(d,'La Cave aux Moineaux',SR,36,pw-36,y+22,(236,232,222))
    poster(0,p0,'white'); poster(1,p1,'white'); poster(2,p2,'white')
    w_,h_=U,int(2.25*U); im=Image.new('RGB',(w_,h_),(24,58,50)); d=ImageDraw.Draw(im); d.rectangle([14,14,w_-15,h_-15],outline=(222,222,214),width=4); y=fit(d,'SKATEPARK',CB,40,w_-40,60,(236,236,228)); y=fit(d,'PLACE DE LA RÉPUBLIQUE',CB,40,w_-40,y+16,(236,236,228)); d.line([(40,y+26),(w_-40,y+26)],fill=(222,222,214),width=3); y+=52
    for s in ('Bowl 12 m, profondeur 1,80 m','Quarters 1,20 m et 1,60 m','Banks, marches, curbs, rail'): y=fit(d,s,SR,40,w_-40,y,(236,236,228),32)+16
    y+=18; d.line([(40,y),(w_-40,y)],fill=(222,222,214),width=3); y+=26
    for s in ('Casque conseillé.','Un seul rider dans le bowl.','On regarde avant de partir.','Pas de verre, pas de vélo.','La cire, avec modération.'): y=fit(d,s,SB,40,w_-40,y,(236,236,228),32)+18
    d.ellipse([w_*.36,h_*.80,w_*.64,h_*.80+w_*.28],outline=(236,236,228),width=6); d.arc([w_*.40,h_*.80+w_*.02,w_*.60,h_*.80+w_*.22],20,160,fill=(236,236,228),width=9); a=np.asarray(im).astype(np.float32)/255; a=a*(.95+.03*noise(h_,w_,[70,12],3))[...,None]; put(3.75,3.25,a,np.ones((h_,w_),np.float32),.55)
    g=U; Y,X=np.mgrid[0:g,0:g]; r=np.hypot(X-g/2,Y-g/2)/(g/2); disc=np.clip((.97-r)*90,0,1); hole=np.zeros((g,g),np.float32)  # floor drain: cast disc with slots
    for k in range(3):
        q=(.28,.52,.76)[k]; n_=(6,10,14)[k]; an=np.arctan2(Y-g/2,X-g/2)*n_/(2*np.pi)%1; hole=np.maximum(hole,np.clip((.075-np.abs(r-q))*60,0,1)*np.clip((.36-np.abs(an-.5))*30,0,1))
    ring=np.exp(-((r-.90)/.02)**2); v=.17+.02*noise(g,g,[9,3],2)+.05*(1-hole)*(r<.88); v=v*(1-hole*.93)*(1-ring*.6); c=np.dstack([v*1.12,v,v*.9]); put(5,3.5,c,disc,.45*(1-hole),.0)
    def stick(cx,cy,w,f): W_=int(w*U); H_=U//2; im=Image.new('RGBA',(W_*2,H_*2),(0,0,0,0)); d=ImageDraw.Draw(im); f(d,W_*2,H_*2); a=np.asarray(im.resize((W_,H_),Image.LANCZOS)).astype(np.float32)/255; t=noise(H_,W_,[14,3],int(cx*9+cy*5)); put(cx,cy,a[...,:3]*(.93+.03*t)[...,None],a[...,3]*np.clip((t+2.4)*3,0,1),.6)
    def s0(d,w,h): d.ellipse([20,20,w-20,h-20],fill=(236,232,222,255)); d.ellipse([50,50,w-50,h-50],fill=(196,58,36,255)); fit(d,'moineau',SB,80,w-80,h*.42,(236,232,222,255))
    def s1(d,w,h): d.rounded_rectangle([20,130,w-20,h-130],36,fill=(20,20,22,255)); fit(d,'BRUT',CB,60,w-60,170,(236,232,222,255),230)
    def s2(d,w,h): d.polygon([(w/2,18),(w-18,h-40),(18,h-40)],fill=(224,190,70,255)); d.polygon([(w/2,120),(w-110,h-96),(110,h-96)],fill=(20,20,22,255)); fit(d,'BAS',CB,w*.36,w*.64,h*.56,(224,190,70,255))
    def s3(d,w,h): d.rounded_rectangle([60,20,w-60,h-20],30,fill=(38,74,120,255)); d.ellipse([w*.28,h*.16,w*.72,h*.58],fill=(236,232,222,255)); fit(d,'QUAI 9',CB,96,w-96,h*.66,(236,232,222,255))
    def s4(d,w,h): d.rounded_rectangle([20,100,w-20,h-100],20,fill=(236,232,222,255)); fit(d,'roulements',SB,50,w-50,140,(20,20,22,255)); fit(d,'TOUPIE',CB,50,w-50,230,(196,58,36,255),150)
    def s5(d,w,h): d.ellipse([20,20,w-20,h-20],fill=(24,58,50,255)); [d.arc([70+k*34,70+k*34,w-70-k*34,h-70-k*34],200+k*20,20+k*20,fill=(236,232,222,255),width=14) for k in range(5)]
    def s6(d,w,h): d.rounded_rectangle([20,60,w-20,h-60],20,fill=(22,22,24,255)); fit(d,'PAVÉ',CB,70,w*.62,120,(236,232,222,255),330); fit(d,'planches de Paris',SR,int(w*.63),w-50,h*.45,(236,232,222,255))
    for f,(cx,cy,w) in zip((s0,s1,s2,s3,s4,s5,s6),((6,3.5,.5),(6.5,3.5,.5),(7,3.5,.5),(7.5,3.5,.5),(6,4,.5),(6.5,4,.5),(7,4,1))): stick(cx,cy,w,f)
    def run(cx,w,c,k,n_,seed,wd):  # runs down a wall: many thin streaks that fade
        W_,H_=int(w*U),2*U; r=np.random.RandomState(seed); t=np.zeros((H_,W_),np.float32); y=np.arange(H_)/H_
        for _ in range(n_): x=W_/2+r.normal(0,W_*.17); l=r.uniform(.25,.98); s_=r.uniform(*wd); pr=np.exp(-((np.arange(W_)[None]-x-3*np.sin(y*9+x)[:,None])/s_)**2)*(np.clip(1-y/l,0,1)**.8*np.clip(y/.012,0,1))[:,None]*r.uniform(.25,1); t=np.maximum(t,pr)*.6+.4*(1-(1-t)*(1-pr))
        t*=np.clip(1+.22*noise(H_,W_,[30,6],seed),0,1.5); X_=np.abs(np.arange(W_)/W_*2-1)[None]; t*=np.clip((1-X_)/.18,0,1); put(cx,5.75,fl(c,H_,W_),np.clip(t*k,0,.92),.3)
    run(0,.75,(.30,.145,.062),.62,16,1,(3,14)); run(.75,.75,(.27,.13,.06),.55,11,2,(3,11)); run(1.5,1,(.25,.125,.06),.5,18,3,(4,16)); run(2.5,1.5,(.085,.082,.075),.42,26,4,(5,34)); run(4,1.5,(.10,.096,.085),.38,18,5,(6,44)); run(5.5,1.5,(.075,.08,.068),.45,34,6,(4,24))
    r=np.hypot(X-g/2,Y-g/2)/(g/2); nz=noise(g,g,[34,9,3],15); t=np.clip(np.exp(-np.clip(r-.28,0,9)/.20)*(1+.5*nz),0,1)*np.clip((1-r)/.25,0,1); put(7,5.75,fl((.25,.12,.055),g,g),t*.60,.3); t=np.clip((nz-.6)*1.3,0,1)*np.clip((1-r)/.3,0,1); put(7,6.75,np.dstack([.10+.03*nz,.13+.03*nz,.05+.01*nz]),t,.15)
    W_,H_=3*U,int(.88*U); r=np.random.RandomState(33); y=np.linspace(0,1,H_)[:,None]; x=np.linspace(0,1,W_)[None]; q=lambda s,sd:(lambda v:v/v.std())(gf(np.random.RandomState(sd).normal(size=(H_,W_)).astype(np.float32),s)); t=np.clip(y**1.3*1.15+.16*q((5,120),1)+.10*q((2,40),2)-.18,0,1)*np.clip(np.minimum(x,1-x)/.10,0,1)*np.clip(1+.25*q((30,30),3),0,1.4)*np.clip(y/.15,0,1); put(5,4.62,fl((.028,.027,.026),H_,W_),np.clip(t*.80,0,.85),.55)
    wp=cv2.GaussianBlur(al,(0,0),6)[...,None]; pre=cv2.GaussianBlur(col*al[...,None],(0,0),6)/np.maximum(wp,1e-3); col=np.where((al>.02)[...,None],col,np.where(wp>.01,pre,.2)); Image.fromarray(im8(np.dstack([col,al]))).save(O+'tags_d.png'); Image.fromarray(im8(np.dstack([met,np.ones_like(met),np.ones_like(met),sm]))).resize((2048,2048),Image.LANCZOS).save(O+'tags_m.png')
# ---------- weeds: four cards of 512, a joint grass, a rosette, low clover, a tall planter grass
if do('herbe'):
    W_,H_,q=2048,1024,2; im=Image.new('RGBA',(W_*q,H_*q),(70,86,42,0)); d=ImageDraw.Draw(im); rs=np.random.RandomState(8); C=512*q
    def blade(x,y,an,l,w,bend,c,c2,cell):
        P=[]; n_=16
        for i in range(n_+1): t=i/n_; P.append((x,y,w*(1-t)**.75*(.55+.45*min(1,t*5)))); x+=math.sin(an)*l/n_; y-=math.cos(an)*l/n_; an+=bend/n_
        lo,hi=cell*C+6,(cell+1)*C-6; far=next((i for i,p in enumerate(P) if not lo+10<p[0]<hi-10),99); P=P[:max(2,far)]; n_=len(P)-1
        if far<99: P=[(x_,y_,w_*(1-(j/n_)**3)) for j,(x_,y_,w_) in enumerate(P)]
        for i in range(n_): 
            t=i/n_; k=tuple(int(255*(a*(1-t)+b*t)) for a,b in zip(c,c2)); (x0,y0,w0),(x1,y1,w1)=P[i],P[i+1]; dx,dy=x1-x0,y1-y0; l_=math.hypot(dx,dy)+1e-6; nx,ny=-dy/l_,dx/l_; f=lambda v:min(hi,max(lo,v)); d.polygon([(f(x0-nx*w0),y0-ny*w0),(f(x1-nx*w1),y1-ny*w1),(f(x1),y1)  ,(f(x0),y0)],fill=(*k,255)); k2=tuple(int(v*.82) for v in k); d.polygon([(f(x0),y0),(f(x1),y1),(f(x1+nx*w1),y1+ny*w1),(f(x0+nx*w0),y0+ny*w0)],fill=(*k2,255))
    HB=H_*q
    for _ in range(120): g_=rs.uniform(.8,1.15); dry=rs.rand()<.28; c=(.17*g_,.22*g_,.08*g_) if not dry else (.40*g_,.35*g_,.19*g_); c2=(.30*g_,.38*g_,.14*g_) if not dry else (.62*g_,.55*g_,.33*g_); blade(C*.5+rs.normal(0,C*.085),HB,rs.normal(0,.30),HB*rs.uniform(.35,.93),rs.uniform(3.,6.5),rs.normal(0,.75),c,c2,0)
    for i in range(34):  # dandelion leaves, toothed
        an=rs.uniform(-1.2,1.2); l=HB*rs.uniform(.22,.44); g_=rs.uniform(.8,1.15); blade(C*1.5+rs.normal(0,14),HB,an,l,rs.uniform(24,44),an*.8,(.15*g_,.21*g_,.07*g_),(.25*g_,.35*g_,.11*g_),1)
    for x,h_ in ((1.42,.80),(1.57,.9)): X_,Y_=C*x+rs.normal(0,20),HB*(1-h_*.62); d.line([(C*1.5,HB),((C*1.5+X_)/2+12,(HB+Y_)/2),(X_,Y_)],fill=(96,104,52,255),width=9); [d.line([(X_,Y_),(X_+math.cos(a)*34,Y_+math.sin(a)*34)],fill=(222,178,34,255),width=9) for a in np.linspace(0,6.28,22)]
    for _ in range(210): x=C*2.5+min(max(rs.normal(0,C*.19),-C*.4),C*.4); y=HB*(1-rs.beta(1.3,2.6)*.62*max(0,1-(abs(x-C*2.5)/C/.48)**2)); r=rs.uniform(16,34); g_=rs.uniform(.7,1.2); d.line([(x,y),(x+rs.normal(0,8),min(HB,y+90))],fill=(60,72,34,255),width=4); [d.ellipse([x+math.cos(a)*r*.6-r*.55,y+math.sin(a)*r*.5-r*.5,x+math.cos(a)*r*.6+r*.55,y+math.sin(a)*r*.5+r*.5],fill=(int(52*g_),int(82*g_),int(30*g_),255)) for a in (.5,2.6,4.7)]
    for _ in range(190): g_=rs.uniform(.8,1.2); blade(C*3.5+rs.normal(0,C*.05),HB,rs.normal(0,.20),HB*rs.uniform(.55,.99),rs.uniform(2.4,4.4),rs.normal(0,1.15),(.24*g_,.27*g_,.12*g_),(.58*g_,.54*g_,.31*g_),3)
    for _ in range(26): x=C*3.5+rs.normal(0,C*.16); y=HB*rs.uniform(.02,.25); [d.line([(x+rs.normal(0,9),y+k*7),(x+rs.normal(0,9),y+k*7+16)],fill=(178,160,112,255),width=3) for k in range(16)]
    a=np.asarray(im.resize((W_,H_),Image.LANCZOS)).astype(np.float32)/255; al=a[...,3]; pre=a[...,:3]*al[...,None]; b=pre.copy(); w=al.copy()
    for s_ in (3,9,30): b2=cv2.GaussianBlur(pre,(0,0),s_); w2=cv2.GaussianBlur(al,(0,0),s_); k=(w<.05); b[k]=(b2/np.maximum(w2,1e-4)[...,None])[k]*(w2[k][...,None]>1e-3); w=np.where(k,np.minimum(1,w2*1e3),w)
    rgb=np.where((al>.05)[...,None],pre/np.maximum(al,.05)[...,None],b); Image.fromarray(im8(np.dstack([rgb,al]))).save(O+'herbe_d.png')
