# Paints the skater's clothes, shoes and grip tape. Maps follow HDRP: _d colour, _n normal, _m (metal, AO, detail mask, smoothness).
import numpy as np,os,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/Pave/Art/'); S=R+'Skater/'; G=R+'Gen/'
def noise(h,w,ks,seed=0):
    r=np.random.RandomState(seed); o=np.zeros((h,w),np.float32); a=1.
    for k in ks: q=gf(r.normal(size=(h,w)).astype(np.float32),k,mode='wrap'); o+=q/q.std()*a; a*=.6
    return o/o.std()
def rgb(p,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(p)
def normal(p,h,k):
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(dx*dx+dy*dy+1); rgb(p,np.dstack([dx/l,dy/l,1/l])*.5+.5)
def mask(p,ao,sm,metal=0.,det=1.):
    H,W=sm.shape; f=lambda v:np.broadcast_to(np.asarray(v,np.float32),(H,W)); rgb(p,np.dstack([f(metal),f(ao),f(det),f(sm)]))
def detail(p,h,k,alb=0.,sm=0.):  # HDRP detail map: albedo, normal y, smoothness, normal x
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(dx*dx+dy*dy+1); hh=(h-h.mean())/h.std(); rgb(p,np.dstack([.5+hh*alb,dy/l*.5+.5,.5+hh*sm,dx/l*.5+.5]))
F=lambda n,s,i=0:ImageFont.truetype(next(q+n for q in('/System/Library/Fonts/Supplemental/','/System/Library/Fonts/') if os.path.exists(q+n)),s,index=i)
sst=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
# --- weaves
n=512; Y,X=np.mgrid[0:n,0:n]/n
tw=np.sin(2*np.pi*(X*20+Y*20))*.7+np.sin(2*np.pi*X*40)*.25+noise(n,n,[1.2,4],1)*.35; detail(S+'serge_det_m.png',tw,.55,.10,.03)
kn=np.abs(np.sin(2*np.pi*X*16))**.6*(.75+.25*np.cos(2*np.pi*(Y*22+np.abs(((X*32)%2)-1)*.5)))+noise(n,n,[1.4,5],2)*.10; detail(S+'maille_det_m.png',kn,1.5,.055,.02)
# --- denim, washed black. Only the large folds of the scan stay (its dense creases read as zebra stripes in the shade); the cloth itself folds in RiderPants.cs
nm=np.asarray(Image.open(S+'skater_denim_n.png' if not os.path.exists(S+'src_denim_n.png') else S+'src_denim_n.png').convert('RGB'),np.float32)/255*2-1
if not os.path.exists(S+'src_denim_n.png'): Image.open(S+'skater_denim_n.png').save(S+'src_denim_n.png'); Image.open(S+'skater_denim_d.png').save(S+'src_denim_d.png')
big=np.dstack([gf(nm[...,k],(6.5,10)) for k in range(2)]); mag=np.hypot(big[...,0],big[...,1]); keep=np.clip((gf(mag,12)-.11)/.12,0,1)**1.5; bad=np.clip(gf((np.hypot(gf(nm[...,0],2.2),gf(nm[...,1],2.2))>.62).astype(np.float32),12)*5-.25,0,1); keep=gf(keep,7)*(1-bad); fold=np.dstack([big[...,k]*keep*1.35+gf(nm[...,k]*(1-bad),(20,30))*2.2*(1-bad) for k in range(2)]); fine=np.dstack([gf(nm[...,k],2.2)-gf(nm[...,k],7) for k in range(2)]); hi=np.hypot(fine[...,0],fine[...,1]); fine*=(.10+.25*gf(np.clip(hi/.35-.6,0,1),4))[...,None]
ns=np.dstack([fold+fine,np.ones(nm.shape[:2],np.float32)]); ns/=np.linalg.norm(ns,axis=2,keepdims=True); rgb(S+'skater_denim_n.png',ns*.5+.5)
div=(np.roll(fold[...,0],-5,1)-np.roll(fold[...,0],5,1))-(np.roll(fold[...,1],-5,0)-np.roll(fold[...,1],5,0)); cav=gf(div,6); cav=np.clip(cav/np.percentile(np.abs(cav),97),-1.2,1.2)
old=np.asarray(Image.open(S+'src_denim_d.png').convert('L'),np.float32)/255; fade=np.clip(gf(old,26)*7.5,0,1); H=2048; slub=gf(np.random.RandomState(3).normal(size=(H,H)).astype(np.float32),(26,.8)); slub/=slub.std(); slub2=gf(np.random.RandomState(4).normal(size=(H,H)).astype(np.float32),(.8,22)); slub2/=slub2.std(); mot=noise(H,H,[90,28,9],5)
L=.215+.085*fade+.022*np.clip(cav,0,1.2)-.012*np.clip(-cav,0,1.2)+slub*.0042+slub2*.0030+mot*.010; L=np.clip(L*1.15,.07,.40); rgb(S+'skater_denim_d.png',L[...,None]*np.array([.955,.985,1.07])); mask(S+'skater_denim_m.png',np.clip(1+np.minimum(cav,0)*.22,.6,1),np.full((H,H),.17,np.float32))
# --- tee: off-white heavy cotton. 1 texture = 1.6 m; front centred at u .24, back at .72, pattern height from z .78
N=4096; px=N/1.6; im=Image.new('L',(N,N),0); d=ImageDraw.Draw(im); U=lambda u:u*N; V=lambda z:N-((z-.78)/1.6+.02)*N
def text(cx,z,s,size,sp=0,fn='Futura.ttc',i=4):
    f=F(fn,int(size*px),i); w=sum(d.textlength(c,font=f)+sp*px for c in s)-sp*px; x=cx-w/2
    for c in s: d.text((x,V(z)),c,font=f,fill=255,anchor='lm'); x+=d.textlength(c,font=f)+sp*px
# back print: a fan of cobbles, the way Paris lays them
cx,zc=U(.72),1.262; r0=.018
for k in range(9):
    r=(.026+k*.0165)*px; m=7+k*4; w=.0142*px
    for j in range(m):
        a0,a1=math.pi*(j+.07)/m,math.pi*(j+.93)/m; pts=[(cx+math.cos(a)*q,V(zc)-math.sin(a)*q) for q,A in((r,np.linspace(a0,a1,6)),(r+w,np.linspace(a1,a0,6))) for a in A]; d.polygon(pts,fill=255)
text(cx,1.228,'PAVÉ',.056,.030); text(cx,1.180,'RÉPUBLIQUE  PARIS',.0165,.0065)
text(U(.24)+.078*px,1.415,'pavé',.024,.001,'Futura.ttc',0)
ink=np.asarray(im,np.float32)/255; crack=noise(1024,1024,[1.1,3],7); crack=np.asarray(Image.fromarray(crack).resize((N,N),Image.BICUBIC)); ink=gf(ink,.8)*np.clip(1.15-.42*np.clip(crack-.9,0,2),0,1)*.94
b=noise(1024,1024,[130,40,12],8); b=np.asarray(Image.fromarray(b).resize((N,N),Image.BICUBIC)); hz=(N-np.arange(N)-.02*N)/N*1.6+.78; HEM=.862
base=.735+b*.012; dirt=sst(HEM+.16,HEM,hz)[:,None]*np.clip(b*.5+.55,0,1)*.045; base=base-dirt
st=np.zeros((N,N),np.float32); xs=np.arange(N); dash=((xs/px*1000)%3.2<2.3).astype(np.float32)
for off in(.0215,.0265): y=int(N-((HEM+off-.78)/1.6+.02)*N); st[y-1:y+2,:int(.935*N)]=dash[:int(.935*N)]
ys=np.arange(N); dv=((ys/px*1000)%3.2<2.3).astype(np.float32)[:,None]
for off in(.0215,.0265): x=int((.94+(.255-off)*.217)*N); st[:,x-1:x+1]=dv
groove=gf(st,(5,3)); base=base-groove*.10+gf(st,.7)*.05
col=base[...,None]*np.array([1.0,.975,.925]); ic=np.array([.30,.055,.040]); col=col*(1-ink[...,None])+ic*ink[...,None]; rgb(S+'skater_tee_d.png',col)
q=2048; ds=lambda a:np.asarray(Image.fromarray(a.astype(np.float32)).resize((q,q),Image.BOX)); wr=noise(1024,1024,[46,18],9); wr=np.asarray(Image.fromarray(wr).resize((q,q),Image.BICUBIC)); hgt=wr*.9-ds(groove)*9+ds(gf(st,1))*3+ds(ink)*.5; normal(S+'skater_tee_n.png',hgt,.55); mask(S+'skater_tee_m.png',np.clip(1-ds(groove)*.6,0,1),np.clip(.16+ds(ink)*.20,0,1),0,1-ds(ink)*.65)
# --- shoe: u runs over the foot from the outer side to the inner side, v from heel (0) to toe (1)
q=2048; im=Image.new('L',(q,q),0); d=ImageDraw.Draw(im); P=lambda u,v:(u*q,(1-v)*q); W=lambda s:max(2,int(s*q))
lines=[]
def seam(pts,dbl=True):
    for o in((0,.0085) if dbl else (0,)): lines.append([(u,v+o) for u,v in pts])
arc=[(u,.835-.085*math.sin(math.pi*u)**.8) for u in np.linspace(0,1,40)]; seam(arc)                       # toe cap
for s in(0,1):
    m=lambda u:u if s==0 else 1-u; seam([(m(u),v) for u,v in((.02,.60),(.14,.655),(.24,.70),(.305,.735),(.335,.72),(.335,.40),(.32,.36))]); seam([(m(u),v) for u,v in((.0,.20),(.12,.215),(.24,.25),(.33,.30))]); seam([(m(u),v) for u,v in((.0,.47),(.10,.42),(.20,.345),(.29,.30))],False); seam([(m(u),v) for u,v in((.0,.53),(.11,.475),(.21,.395),(.30,.33))],False)
for l in lines: d.line([P(*p) for p in l],fill=255,width=W(.0042),joint='curve')
sm=np.asarray(im,np.float32)/255; Yq,Xq=np.mgrid[0:q,0:q]/q; dash=(np.sin((Xq+Yq*1.0)*2*np.pi*150)>-.35)|(np.abs(np.sin((Xq-Yq)*2*np.pi*150))>.9); stitch=sm*dash
v=1-Yq; u=Xq; tongue=(np.abs(u-.5)<.155)&(v<.72)&(v>.30); nap=noise(q,q,[1.0,3,14],11); big=noise(q,q,[160,60],12); base=.112+nap*.013+big*.012
scuff=np.exp(-(((u-.10)/.13)**2+((v-.80)/.10)**2))*np.clip(noise(q,q,[(1.2,16),(3,30)],13)*.55+.62,0,1.5); toe=np.exp(-((v-.985)/.035)**2)*np.clip(big*.4+.6,0,1)*.6   # the ollie patch: suede rubbed grey and fuzzy
base=base+scuff*.26+toe*.14; base=np.where(tongue,.075+nap*.004,base); base=base*(1-gf(sm,7)*.55); col=base[...,None]*np.array([1.02,1.0,.985]); col=col*(1-stitch[...,None])+np.array([.62,.60,.55])*stitch[...,None]
hole=np.zeros((q,q),np.float32); im2=Image.new('L',(q,q),0); d2=ImageDraw.Draw(im2); [d2.ellipse([P(uu,vv)[0]-15,P(uu,vv)[1]-12,P(uu,vv)[0]+15,P(uu,vv)[1]+12],fill=255) for uu in(.27,.73) for vv in np.linspace(.42,.68,6)]; hole=np.asarray(im2,np.float32)/255; col=col*(1-hole[...,None])+.015*hole[...,None]; rgb(S+'skater_basket_d.png',col); normal(S+'skater_basket_n.png',nap*.55-gf(sm,5)*9+stitch*5+gf(np.where(tongue,-4.,0.),6)+scuff*nap*1.2-hole*6,.42); mask(S+'skater_basket_m.png',np.clip(1-gf(sm,8)*.5-hole*.6,0,1),np.clip(.14+toe*.08-scuff*.06,0,1))
# rubber sidewall: u around the shoe, v from the ground up
h=256; w=2048; Yh,Xh=np.mgrid[0:h,0:w]; vv=1-Yh/h; b=noise(h,w,[24,7,2],14); L=.70+b*.018; grime=sst(.56,.18,vv)*np.clip(b*.35+.55,0,1)*.42+np.clip(b-1.3,0,1)*.12; L=L-grime; line=((vv>.60)&(vv<.665)); L=np.where(line,.05,L); tex=np.where(vv<.5,np.sin(Xh/w*2*np.pi*420)*.5,0); rgb(S+'skater_gomme_d.png',L[...,None]*np.array([1,.965,.89])); normal(S+'skater_gomme_n.png',tex*1.4-line*3.+b*.2,.35); mask(S+'skater_gomme_m.png',np.ones((h,w)),np.clip(.36-grime*.4,0,1))
# laces: flat woven cotton
Yl,Xl=np.mgrid[0:128,0:512]; wv=np.sin(Xl/512*2*np.pi*64+np.where((Yl//16)%2,np.pi,0))*np.abs(np.sin(Yl/16*np.pi)); rgb(S+'skater_lacet_d.png',(.70+wv*.05+noise(128,512,[9],15)*.02)[...,None]*np.array([1,.98,.93])); normal(S+'skater_lacet_n.png',wv*2.,.5)
# --- grip tape, 21 x 81 cm: fresh in the middle, dusty where the feet stand, rubbed along the edges
w,h=1024,3840; g=noise(h,w,[.75],16); big=noise(h,w,[120,40,12],17); Yg,Xg=np.mgrid[0:h,0:w]; x=(Xg/w-.5)*.21; z=(.5-Yg/h)*.81; B=lambda cx,cz,sx,sz,a:np.exp(-((((x-cx)*math.cos(a)+(z-cz)*math.sin(a))/sx)**2+((-(x-cx)*math.sin(a)+(z-cz)*math.cos(a))/sz)**2))
dust=B(0,.155,.085,.050,.35)*.9+B(-.02,.255,.075,.055,.2)*.65+B(0,-.300,.090,.055,0)*1.0+B(.01,-.185,.085,.05,0)*.35; streak=gf(np.random.RandomState(18).normal(size=(h,w)).astype(np.float32),(34,2.2)); streak/=streak.std(); dust=np.clip(dust*(.62+.24*big+.20*streak),0,1.3)
hw=.105; e1=hw-np.abs(x); zz=np.abs(z)-(.405-hw); e2=np.where(zz>0,hw-np.sqrt(x*x+np.clip(zz,0,None)**2),e1); edge=sst(.0065,.0005,np.minimum(e1,e2))*np.clip(.55+.4*big,0,1)
L=.088+.026*np.clip(g,-1,3)+dust*.20*(.7+.3*np.clip(g,-1,2))+edge*.16; spark=(np.random.RandomState(19).rand(h,w)>.9965)*(1-np.clip(dust,0,1)*.8); L=L+spark*.30; rgb(G+'grip_d.png',np.clip(L,0,1)[...,None]*np.array([1.03,1.0,.95])); normal(G+'grip_n.png',g*(1-.55*np.clip(dust,0,1)),.75); mask(G+'grip_m.png',np.clip(1-.25*np.clip(-g,0,2),0,1),np.clip(.10+spark*.75+edge*.06,0,1))
print('skater textures done')
