# Paints the board: grip tape, graphic, plies, cast metal, wheels. Maps follow HDRP: _d colour, _n normal, _m (metal, AO, detail mask, smoothness). Everything original.
import numpy as np,os,math
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc,distance_transform_edt as edt
import board as B
from board import sst,HL,HW,YB,AX,ys,nrm
ART=os.environ.get('BOARD_ART',B.ART)
FUT='/System/Library/Fonts/Supplemental/Futura.ttc'
def rs(k): return np.random.RandomState(k)
def noise(h,w,ks,seed=0):
    r=rs(seed); o=np.zeros((h,w),np.float32); a=1.
    for k in ks: q=gf(r.normal(size=(h,w)).astype(np.float32),k,mode='wrap'); o+=q/q.std()*a; a*=.62
    return o/o.std()
def big(h,w,ks,seed=0,f=8): return np.asarray(Image.fromarray(noise(h//f,w//f,[k/f for k in ks],seed)).resize((w,h),Image.BICUBIC))
def im(n,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(ART+n+'.png',compress_level=3); print(n,a.shape,flush=True)
def nor(n,h,k):  # h in millimetres of relief, k = pixels per millimetre
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*.5*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k; l=np.sqrt(dx*dx+dy*dy+1); im(n+'_n',np.dstack([dx/l,dy/l,1/l])*.5+.5)
def msk(n,metal,ao,det,sm): s=np.broadcast(metal,ao,det,sm).shape; im(n+'_m',np.dstack([np.broadcast_to(np.asarray(q,np.float32),s) for q in(metal,ao,det,sm)]))
blob=lambda x,z,cx,cz,sx,sz,a:np.exp(-((((x-cx)*math.cos(a)+(z-cz)*math.sin(a))/sx)**2+((-(x-cx)*math.sin(a)+(z-cz)*math.cos(a))/sz)**2))
def plan(w,h): Y,X=np.mgrid[0:h,0:w].astype(np.float32); return ((X+.5)/w-.5)*2*HW,(.5-(Y+.5)/h)*2*HL
def lines(h,w,n,seed,xs,zs,lx,ang,wd):  # thin scratches, drawn at full size: xs,zs pick the middle in 0..1
    r=rs(seed); I=Image.new('L',(w,h),0); d=ImageDraw.Draw(I)
    for i in range(n):
        x,y=xs(r)*w,zs(r)*h; l=lx(r)*w; a=ang(r); c=r.normal()*.03*l; p=[(x+math.cos(a)*l*t-math.sin(a)*c*(1-4*t*t),y+math.sin(a)*l*t+math.cos(a)*c*(1-4*t*t)) for t in np.linspace(-.5,.5,7)]; d.line(p,fill=int(r.uniform(70,255)),width=int(max(1,wd(r))))
    return np.asarray(I,np.float32)/255
def grip():
    w,h=1024,4096; k=5.04; x,z=plan(w,h); g=noise(h,w,[.62],16); g2=noise(h,w,[1.5],15); cl=big(h,w,[120,44,14],17); st=gf(rs(18).normal(size=(h,w)).astype(np.float32),(38,1.6),mode='wrap'); st/=st.std()
    # where shoes work: front foot over the front bolts, the drag up to the nose, the ball of the back foot on the tail, the heel edges
    foot=blob(x,z,-.004,.165,.080,.048,.30)*.75+blob(x,z,-.012,.262,.060,.060,.22)*.95+blob(x,z,.004,-.322,.082,.050,0)*1.05+blob(x,z,.012,-.205,.075,.042,0)*.30; pocket=blob(x,z,-.088,.245,.016,.055,.10)+blob(x,z,.086,.215,.012,.05,-.05)*.6+blob(x,z,0,-.402,.060,.013,0)*1.1
    dust=np.clip(foot*(.62+.28*cl+.16*st)+pocket*.4,0,1.25); hw=B.halfw(z[:,:1]); e1=hw-np.abs(x); lip=np.clip(1-e1/.004,0,1)*(np.abs(z)<HL-.012); fray=sst(.35,1.15,lip*.75+pocket*.95+cl*.13-.18+g2*.05)
    bare=sst(.86,1.25,pocket*1.05+cl*.20+g2*.13+lip*.35)                       # rubbed through to the wood
    scr=lines(h,w,240,5,lambda r:r.uniform(.05,.95),lambda r:r.choice([r.normal(.22,.10),r.normal(.88,.06),r.uniform(0,1)]),lambda r:r.uniform(.03,.22),lambda r:1.57+r.normal()*.5,lambda r:1)
    grit=np.clip(g,-1.6,2.8); L=.150+.030*grit+.010*cl; L=L*(1-dust*.12)+dust*(.080+.030*grit+.012*st)+fray*.10+scr*.05*(1+.4*g)
    warm=np.array([1.0,.985,.955]); col=L[...,None]*np.where(dust[...,None]>.02,1,1)*(1+(warm-1)*np.clip(dust*1.6,.15,1)[...,None])
    wood=np.array([.66,.51,.35])*(1+.07*st+.05*g2)[...,None]; col=col*(1-bare[...,None])+wood*bare[...,None]
    sp=(rs(19).rand(h,w)>.985)*(1-np.clip(dust,0,1)*.85)*(1-bare); sp=np.maximum(sp,np.roll(sp,1,1)*.7); col=col*(1+sp*.9)[...,None]
    im('board_grip_d',col); r1=rs(21).normal(size=(h,w)).astype(np.float32); r2=rs(22).normal(size=(h,w)).astype(np.float32)   # each grain is its own facet
    hg=grit*(1-.62*np.clip(dust,0,1))*(1-.92*bare)*.045+st*bare*.01; dx=(np.roll(hg,1,1)-np.roll(hg,-1,1))*.5*k+gf(r1,.55)*sp*.55; dy=(np.roll(hg,-1,0)-np.roll(hg,1,0))*.5*k+gf(r2,.55)*sp*.55; l=np.sqrt(dx*dx+dy*dy+1); im('board_grip_n',np.dstack([dx/l,dy/l,1/l])*.5+.5)
    msk('board_grip',0,np.clip(.82+.11*np.clip(g,-1.5,1),0,1),1-np.clip(dust*.5+bare,0,1),np.clip(.13+sp*.62-dust*.03+bare*.20,0,1))
    n=512; a=noise(n,n,[1.5],30); c=noise(n,n,[3.2],31); q=np.clip(a+.4*c,-1.5,2.6); k=n/34.; dx=(np.roll(q,1,1)-np.roll(q,-1,1))*.5*k*.05; dy=(np.roll(q,-1,0)-np.roll(q,1,0))*.5*k*.05; l=np.sqrt(dx*dx+dy*dy+1); s=(rs(3).rand(n//4,n//4)>.95).repeat(4,0).repeat(4,1); im('board_grip_det_m',np.dstack([.5+.13*q,dy/l*.5+.5,.45+.4*gf(s.astype(np.float32),.8),dx/l*.5+.5]))
def fans(w,h):  # the fan paving of Paris streets, every sett its own piece of enamel
    x,z=plan(w,h); x=x*1000; y=z*1000; R=50.75; n=6; C=np.array([[24,46,112],[233,224,201],[193,56,36],[222,176,72],[38,84,142]],np.float32)/255; out=np.zeros((h,w,3),np.float32); out[:]=C[0]; done=np.zeros((h,w),bool); dy=R*.5; hj=np.zeros((h,w),np.float32)
    for j in range(-10,int(HL*2000/dy)+12):   # nearest fan first, each one hides what lies behind it
        cy=-HL*1000-R+j*dy
        for i in range(-2,3):
            cx=i*2*R+(j%2)*R; m=(np.abs(x-cx)<R+1)&(np.abs(y-cy)<R+1)&~done; 
            if not m.any(): continue
            iy,ix=np.nonzero(m); a=x[iy,ix]-cx; b=y[iy,ix]-cy; r=np.hypot(a,b); t=np.arctan2(a,b); ok=r<R; iy,ix,r,t=iy[ok],ix[ok],r[ok],t[ok]; done[iy,ix]=True; k=np.minimum(n-1,(r/R*n).astype(int)); fr=r/R*n-k; cnt=np.maximum(3,np.round(2*np.pi*(k+.5)/.95)).astype(int); u=(t/(2*np.pi)+.5)*cnt+k*.37; s=np.floor(u); fu=u-s
            wd=2*np.pi*(k+.5)*R/n/cnt; g=np.minimum(np.minimum(fr,1-fr)*R/n,np.minimum(fu,1-fu)*wd); hsh=np.sin(s*127.1+k*311.7+i*74.7+j*19.3)*43758.5453; hsh-=np.floor(hsh); base=np.array([0,1,2,1,4,1])[(k+(j%3))%6]; base=np.where((k==5)&(j%4==1),3,base); c=C[base]*(1+(hsh-.5)*.17)[:,None]; jt=sst(.62,.34,g)[:,None]; ink=np.where((base==0)|(base==4),0,1)[:,None]*C[0]*.72+np.where((base==0)|(base==4),1,0)[:,None]*C[1]*.86; out[iy,ix]=c*(1-jt)+ink*jt; hj[iy,ix]=jt[:,0]
    return out,hj,C
def deck():
    w,h=1024,4096; k=5.04; x,z=plan(w,h); x=-x; W2,H2=w*2,h*2; a,hj,C=fans(w,h)
    t=Image.new('RGBA',(W2,H2),(0,0,0,0)); d=ImageDraw.Draw(t); px=H2/(2*HL*1000); cy=H2/2; cr=tuple(int(v*255) for v in C[1]); bl=tuple(int(v*255) for v in C[0]); rd=tuple(int(v*255) for v in C[2]); y=lambda mm:cy+mm*px
    d.rectangle([0,y(-66),W2,y(66)],fill=bl+(255,)); [d.rectangle([0,y(s*61-.6),W2,y(s*61+.6)],fill=cr+(255,)) for s in(-1,1)]; [d.rectangle([0,y(s*66-.9),W2,y(s*66+.9)],fill=cr+(255,)) for s in(-1,1)]
    T=Image.new('RGBA',(int(118*px),int(203*px)),(0,0,0,0)); q=ImageDraw.Draw(T); q.text((T.width/2,T.height/2-5*px),'PAVÉ',font=ImageFont.truetype(FUT,int(45*px),index=2),fill=cr+(255,),anchor='mm'); f=ImageFont.truetype(FUT,int(4.6*px),index=0); s='PLACE  DE  LA  RÉPUBLIQUE     PARIS  X · XI · III'; q.text((T.width/2,T.height/2+25*px),s,font=f,fill=cr+(255,),anchor='mm'); q.text((T.width/2,T.height/2-42*px),'8.0 × 32     WB 14.25     7 PLIS D’ÉRABLE',font=f,fill=cr+(255,),anchor='mm'); T=T.rotate(90,expand=True); t.alpha_composite(T,((W2-T.width)//2,(H2-T.height)//2))
    t=np.asarray(t.resize((w,h),Image.LANCZOS),np.float32)/255; al=t[...,3:]; a=a*(1-al)+t[...,:3]*al; hj=hj*(1-al[...,0]); cl=big(h,w,[110,40,14],7); fine=noise(h,w,[1.2],8); gr=gf(rs(9).normal(size=(h,w)).astype(np.float32),(60,.9),mode='wrap'); gr/=gr.std(); a=a*(1+.018*gr+.02*cl)[...,None]
    # slides: the rail runs across the board, so the scratches do too; middle for boardslides, under the kicks for nose and tail
    zone=np.exp(-(z/.062)**4)*1.0+np.exp(-((z-.292)/.034)**2)*.95+np.exp(-((z+.290)/.036)**2)*1.15; sx=gf(rs(11).normal(size=(h,w)).astype(np.float32),(1.0,150),mode='wrap'); sx/=sx.std(); sb=gf(rs(12).normal(size=(h,w)).astype(np.float32),(5,220),mode='wrap'); sb/=sb.std()
    fz=lambda r:np.clip(.5-r.choice([r.normal(0,.055),r.normal(.292,.02)/(2*HL),r.normal(-.29,.022)/(2*HL)],p=[.5,.2,.3]),0,1); L1=lines(h,w,520,13,lambda r:r.uniform(0,1),fz,lambda r:r.uniform(.1,.9),lambda r:r.normal()*.05,lambda r:r.choice([1,1,1,2])); L2=lines(h,w,150,14,lambda r:r.uniform(0,1),lambda r:r.uniform(0,1),lambda r:r.uniform(.04,.3),lambda r:r.uniform(-3.1,3.1),lambda r:1)
    crown=1-.55*sst(.55,.95,np.abs(x)/HW)                                   # the belly touches less than the raised edges of the concave
    edge=.8+.5*sst(.35,.9,np.abs(x)/HW); worn=np.clip(zone*edge*(.30+.30*sx+.34*sb+.16*cl),0,1.3); bare=np.clip(sst(.52,.86,worn)+L1*.75*sst(.1,.5,zone)+L2*.45,0,1); dull=np.clip(worn*.8+L1*.4,0,1)
    dp=np.zeros((h,w),np.float32)
    for s,c in((-1,.0030),(1,.0010)):                                        # the filed tail: the cut runs slantwise through the plies
        m=(ys(np.zeros(1),np.array([s*HL]))[0]+c)/(HL-AX); dp=np.maximum(dp,np.where(z*s>AX+.1,np.clip((z*s-AX)*m-ys(x,z),0,.0042),0))
    dp+= (np.abs(z)>.36)*(fine*.00005+cl*.00012)*(dp>0); ply=np.array([[.76,.60,.41],[.17,.27,.47],[.70,.53,.35],[.76,.60,.41]]); pi=np.clip(dp/.00145,0,2.999).astype(int); wood=np.array([.745,.585,.395])*(1+.055*gr+.03*cl)[...,None]; cut=ply[pi]*(1+.07*gr)[...,None]; dirt=np.clip(.35+.22*cl+.2*sb,0,1)
    f=sst(.00006,.0003,dp); f3=f[...,None]; ew=sst(.0045,.0008,B.halfw(z[:,:1])-np.abs(x))*np.clip(.55+.5*cl+.3*fine,0,1)*.9; bare=np.maximum(bare,ew)*(1-f); a=a*(1-.10*dull)[...,None]+.05*dull[...,None]; b3=bare[...,None]; a=a*(1-b3*.88)+wood*(1-.30*dirt)[...,None]*b3*.88; a=a*(1-f3)+cut*(.80-.18*dirt)[...,None]*f3
    grime=np.clip(big(h,w,[60,20],33)*.5-.55,0,1)*.25+.05*np.clip(L2,0,1); a=a*(1-grime)[...,None]+np.array([.16,.15,.13])*grime[...,None]; im('board_deck_d',a)
    nor('board_deck',-bare*.05-L1*.05-L2*.03+hj*.012+gr*.004*(bare+f)+sx*.012*dull-f*.0,k); msk('board_deck',0,1,1,np.clip(.74-dull*.34-bare*.30-f*.36-grime*.5+.02*cl,.12,.8))
def plis():
    w,h=2048,256; v=(h-1-np.mgrid[0:h,0:w][0])/h; cc=np.array([(.78,.62,.43),(.17,.25,.40),(.70,.54,.36),(.79,.63,.44),(.70,.54,.36),(.52,.19,.14),(.77,.61,.42)]); i=np.minimum(6,(v*7).astype(int)); f=v*7-i; g=noise(h,w,[.9],1); lg=gf(rs(2).normal(size=(h,w)).astype(np.float32),(1.1,70),mode='wrap'); lg/=lg.std(); eg=gf(rs(3).normal(size=(h,w)).astype(np.float32),(5,1.1),mode='wrap'); eg/=eg.std(); cl=noise(h,w,[60,18],4); x=((i==2)|(i==4)); t=np.where(x,1+.10*eg-.05*np.clip(g,0,3),1+.07*lg+.02*g); glue=sst(.055,.01,np.minimum(f,1-f)); a=cc[i]*(t*(1-.32*glue)*(1+.05*cl))[...,None]
    dirt=np.clip(sst(.80,1.0,v)*.75+sst(.22,0,v)*.45+np.clip(cl-.7,0,1)*.35,0,.85); a=a*(1-dirt*.62)[...,None]+np.array([.10,.095,.09])*(dirt*.35)[...,None]; im('board_plis_d',a); nor('board_plis',np.where(x,eg,lg*.6)*.02-glue*.03,8.4); msk('board_plis',0,1-glue*.25,1,np.clip(.42-.10*dirt-.08*x+.03*cl,0,1))
VOL=None
def n3(p,f,s=0):
    global VOL
    if VOL is None: VOL=rs(77).normal(size=(64,64,64)).astype(np.float32)
    return mc(VOL,(p*f+s*17.3).T,order=1,mode='grid-wrap')
def text(s,mm,k,flip=False,idx=2):
    f=ImageFont.truetype(FUT,int(mm*k*1.35),index=idx); b=f.getbbox(s); I=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0); ImageDraw.Draw(I).text((4-b[0],4-b[1]),s,font=f,fill=255); I=I.transpose(Image.FLIP_LEFT_RIGHT) if flip else I; return np.asarray(I,np.float32)/255
def alu():
    n=2048; k=n/B.AT; dd=np.zeros((n,n,3),np.float32); hh=np.zeros((n,n),np.float32); mt=np.ones((n,n),np.float32); ao=np.ones((n,n),np.float32); sm=np.full((n,n),.5,np.float32); have=np.zeros((n,n),bool)
    for nm,(fn,ax,s,ua,va,u0,v0,lu,lv,su,sv) in B.CH.items():
        W,Hh=int(su*k/2),int(sv*k/2); gx,gy=np.meshgrid((np.arange(W)+.5)*2/k+lu,(np.arange(Hh)+.5)*2/k+lv); p=np.zeros((W*Hh,3)); p[:,ua]=gx.ravel()/1000; p[:,va]=gy.ravel()/1000; p[:,ax]=s*.075; act=np.arange(len(p)); hit=np.zeros(len(p),bool)
        for it in range(60):
            q=fn(p[act]); p[act,ax]-=s*np.maximum(q,2e-5)*.85; hit[act]=q<1.2e-4; act=act[(q>=1.2e-4)&(p[act,ax]*s>-.075)]
            if not len(act): break
        N=B.grad(fn,p); A=np.zeros(len(p))
        for dis,wt in((.0015,.16),(.004,.24),(.009,.32),(.018,.28)): A+=wt*np.clip(1-fn(p+N*dis)/dis,0,1)
        A=np.clip(1-A*1.05,.12,1); cv=np.clip((fn(p-N*.0016)+.0016)/.0016,0,1); cc=np.clip((.0016-fn(p+N*.0016))/.0016,0,1); g=n3(p,1400)+.55*n3(p,2900,1); m=n3(p,260,2)+.6*n3(p,110,3); hang=fn is B.hanger; h=g*.0075+n3(p,420,5)*.010
        gz=n3(p*np.array([1,.02,.02]),2600,6)+.7*n3(p*np.array([1,.02,.02]),900,7); axl=sst(.0092,.0075,np.hypot(p[:,1],p[:,2])-0) if hang else 0*A
        grd=np.zeros(len(p)); 
        if hang: grd=sst(-.45,-.85,N[:,1])*sst(.052,.036,np.abs(p[:,0]))*sst(-.004,-.0075,p[:,1])*np.clip(.95+.2*m,0,1); grd=np.maximum(grd,.75*sst(-.2,-.8,N[:,1])*sst(.030,.040,np.abs(p[:,0]))*sst(-.0025,-.007,p[:,1])*np.clip(.7+.45*m,0,1))
        pol=np.clip(cv*1.5+.18*m,0,1)*(.75 if hang else .5); dirt=np.clip((1-A)*1.05-.20+cc*.35+.10*m,0,1); dirt*=1-grd
        L=(.70 if hang else .655)+.045*m*.5+.02*g+pol*.09+grd*(.12+.07*gz); L=np.clip(L,0,.93); c=L[:,None]*np.array([.985,.995,1.0]); c=c*(1-dirt[:,None]*.80)+np.array([.135,.125,.115])*dirt[:,None]*.80; h=h*(1-grd)*(1-.5*pol)+grd*gz*.014; S=np.clip((.60 if hang else .52)+pol*.16+grd*(.10+.05*gz)-dirt*.34+.03*m,.1,.9); Mz=np.clip(1-dirt*.85,0,1)
        for F,val in((dd,c.reshape(Hh,W,3)),(hh,h.reshape(Hh,W)),(mt,Mz.reshape(Hh,W)),(ao,A.reshape(Hh,W)),(sm,S.reshape(Hh,W)),(have,hit.reshape(Hh,W))):
            x0,y0=int(round(u0*k)),int(round(v0*k)); v=np.repeat(np.repeat(val,2,0),2,1) if F is have else np.asarray(val); 
            if F is not have: v=np.dstack([np.asarray(Image.fromarray(v[...,i].astype(np.float32) if v.ndim==3 else v.astype(np.float32)).resize((W*2,Hh*2),Image.BICUBIC)) for i in range(3 if v.ndim==3 else 1)]); v=v if val.ndim==3 else v[...,0]
            F[y0:y0+Hh*2,x0:x0+W*2]=v
        if nm in('h+z','h-z'):  # raised letters on the arms
            for sgn,tx in((-1,'PAVÉ'),(1,'149')):
                q=text(tx,5.0,k,s>0); cx=int((u0+sgn*(46 if tx=='149' else 45)-lu)*k); cyy=int((v0+.3-lv)*k); y0,x0=cyy-q.shape[0]//2,cx-q.shape[1]//2; t=gf(q[::-1],.9); sl=(slice(y0,y0+q.shape[0]),slice(x0,x0+q.shape[1])); hh[sl]+=t*.30; dd[sl]*=(1+.10*t)[...,None]; e=np.clip(gf(t,2.2)-t,0,1); dd[sl]*=(1-e*.7)[...,None]; sm[sl]+=t*.08
    i=edt(~have,return_distances=False,return_indices=True); dd,hh,mt,ao,sm=[F[i[0],i[1]] for F in(dd,hh,mt,ao,sm)]; fl=lambda a:a[::-1]; im('board_alu_d',fl(dd)); nor('board_alu',fl(gf(hh,.6))*1.0,k); msk('board_alu',fl(mt),fl(ao),1,fl(sm))
def arc_text(I,s,r,a0,mm,fill,inside=False,sp=1.,idx=2,k=18.4):
    f=ImageFont.truetype(FUT,int(mm*k*1.35),index=idx); w=[f.getlength(c)*sp for c in s]; tot=sum(w)/r; a=a0-tot/2*(1 if not inside else -1)
    for c,ww in zip(s,w):
        am=a+ww/2/r*(1 if not inside else -1); g=Image.new('RGBA',(int(mm*k*3),)*2,(0,0,0,0)); ImageDraw.Draw(g).text((g.width/2,g.height/2),c,font=f,fill=fill,anchor='mm'); g=g.rotate(-math.degrees(am)+(180 if inside else 0),resample=Image.BICUBIC); x,y=512+math.sin(am)*r-g.width/2,512-math.cos(am)*r-g.height/2; I.alpha_composite(g,(int(x),int(y))); a+=ww/r*(1 if not inside else -1)
def roue():
    n=1024; k=498/27.; Y,X=np.mgrid[0:n,0:n]-511.5; r=np.hypot(X,Y)/k; t=np.arctan2(X,-Y); cl=big(n,n,[90,30,9],1,2); fi=noise(n,n,[1.3],2); I=Image.new('RGBA',(n,n),(0,0,0,0)); bl=(28,52,120,235); rd=(196,58,38,235); d=ImageDraw.Draw(I)
    for rr,wd,c in((23.6,.35,bl),(13.6,.35,bl)): q=rr*k; d.ellipse([512-q,512-q,512+q,512+q],outline=c,width=int(wd*k))
    arc_text(I,'PAVÉ',18.5*k,0,5.2,rd,sp=1.10); arc_text(I,'54 mm · 99A · PARIS',18.7*k,math.pi,2.7,bl,True,1.12,0); [d.ellipse([512+s*18.6*k-7,512-7,512+s*18.6*k+7,512+7],fill=bl) for s in(-1,1)]
    p=np.asarray(I,np.float32)/255; rub=np.clip(.93+.12*cl-.10*np.clip(fi,0,2)-sst(20,24,r)*.35*np.clip(.6+cl,0,1.4),0,1); al=(p[...,3]*rub)[...,None]; b=np.array([.885,.855,.765])*(1+.012*cl)[...,None]; b=b*(1-.05*sst(14,11,r))[...,None]; rad=gf(rs(5).normal(size=(720,64)).astype(np.float32),(1.2,5),mode='wrap'); rad/=rad.std(); st=mc(rad,[((t/(2*np.pi)+.5)*719).ravel(),(np.clip(r/27*63,0,63)).ravel()],order=1).reshape(n,n)
    a=b*(1-al)+p[...,:3]*al; gr=np.clip(sst(21.5,26.8,r)*(.50+.25*cl+.22*st)+sst(13.2,11.2,r)*.55*np.clip(.7+.4*cl,0,1.3)+np.clip(cl-1.2,0,1)*.2,0,.92); dc=np.array([.40,.375,.335]); a=a*(1-gr[...,None]*.85)+dc*gr[...,None]*.85; hf=-al[...,0]*.0+p[...,3]*.006+fi*.0012+st*gr*.006; s1=np.clip(.62-gr*.30+.02*cl,0,1)
    w2=n; tx=(np.mgrid[0:n,0:w2][1]/w2-.5)/.46; g2=gf(rs(6).normal(size=(n,w2)).astype(np.float32),(34,3.0),mode='wrap'); g2/=g2.std(); c2=noise(n,w2,[40,10],7); pit=np.clip(noise(n,w2,[2.2],9)-2.1,0,1); q=np.clip(.62+.13*g2+.14*c2-.10*np.exp(-(tx/.5)**2),0,1); a2=np.array([.80,.77,.69])*(1-q[...,None]*.62)+np.array([.36,.34,.31])*q[...,None]*.62; a2*=(1-pit*.5)[...,None]
    im('board_roue_d',np.concatenate([a,a2],1)); nor('board_roue',np.concatenate([hf,g2*.006+noise(n,w2,[1.4],10)*.005-pit*.12],1),k); msk('board_roue',0,1,1,np.concatenate([s1,np.clip(.36-.06*q+.03*g2,0,1)],1))
    m=512; Y,X=np.mgrid[0:m//2,0:m]; r=np.hypot((X+.5)/m-.25,((Y+.5)/(m/2)-.5)/2)/.2*11; cl=noise(256,512,[20,6],3); sh=(r>6.0)&(r<9.0); a=np.where(sh[...,None],np.array([.075,.10,.17]),np.array([.70,.71,.72]))*(1+.05*cl)[...,None]; ring=np.exp(-((r-7.4)/.10)**2)+np.exp(-((r-8.6)/.08)**2); gap=np.exp(-((r-9.0)/.12)**2)+np.exp(-((r-6.0)/.12)**2); a*=(1+ring*.5)[...,None]; a*=(1-np.clip(gap,0,1)*.7)[...,None]; dr=np.clip(cl-.5,0,1)*.4; a=a*(1-dr)[...,None]+.12*dr[...,None]; im('board_roulement_d',a); msk('board_roulement',np.where(sh,0,1)*(1-dr),1-np.clip(gap,0,1)*.6,1,np.where(sh,.42,.80)-dr*.5)
def fx():
    # sixteen puffs, torn at the edge by turbulence; white, the light colours them
    n,c=1024,256; Y,X=np.mgrid[0:c,0:c]/c-.5+.5/c; A=np.zeros((n,n),np.float32)
    for i in range(16):
        a=noise(c,c,[34,16,7,3],200+i); b=noise(c,c,[40,18],300+i); d=noise(c,c,[40,18],400+i); q=mc(a,[(Y+.5)*c+b*13,(X+.5)*c+d*13],order=1,mode='grid-wrap'); r=np.hypot(X*(1+.12*b),Y*(1+.12*d))*2; v=np.clip(1-r,0,1); al=sst(.0,1.0,v*1.25+q*.20*sst(0,.35,v)-.10)*(.72+.28*np.clip(q,-1,1)); al*=sst(1.0,.86,np.hypot(X,Y)*2); A[i//4*c:i//4*c+c,i%4*c:i%4*c+c]=np.clip(al,0,1)
    im('fx_dust_d',np.dstack([np.ones((n,n,3)),A]))
    # crumbs (two rows), splinters, flakes of paint and wax
    n,c,k=512,128,4; I=Image.new('L',(n*k,n*k),0); S=Image.new('L',(n*k,n*k),170); d=ImageDraw.Draw(I); e=ImageDraw.Draw(S); r=rs(12)
    for i in range(16):
        ox,oy=(i%4+.5)*c*k,(i//4+.5)*c*k; m=r.randint(5,9); t=np.sort(r.uniform(0,6.28,m))+0; R=c*k*.40; w=(1,r.uniform(.6,1)) if i<8 else (1,r.uniform(.07,.16)) if i<12 else (1,r.uniform(.45,.8)); rot=r.uniform(0,6.28) if i<8 or i>=12 else r.uniform(-.1,.1); t=np.linspace(0,6.28,m,endpoint=False)+r.uniform(-.3,.3,m); P=[(math.cos(a)*R*r.uniform(.7,1)*w[0],math.sin(a)*R*r.uniform(.7,1)*w[1]) for a in t]; P=[(ox+x*math.cos(rot)-y*math.sin(rot),oy+x*math.sin(rot)+y*math.cos(rot)) for x,y in P]; d.polygon(P,fill=255)
        for j in range(3): q=[P[j],P[(j+1)%m],(ox+r.uniform(-.2,.2)*R,oy+r.uniform(-.2,.2)*R*w[1])]; e.polygon(q,fill=int(r.uniform(110,250)))
    al=np.asarray(I.resize((n,n),Image.LANCZOS),np.float32)/255; g=np.asarray(S.resize((n,n),Image.LANCZOS),np.float32)/255; im('fx_bits_d',np.dstack([g,g,g,al]))
    n=64; Y,X=np.mgrid[0:n,0:n]/n-.5+.5/n; q=np.clip(1-np.abs(Y)*2,0,1)**2*np.clip(1-np.abs(X)*2,0,1)**.8; im('fx_spark_d',np.dstack([np.ones((n,n,3)),q]))
    # four fallen leaves: plane tree green, plane tree dry, lime green, lime dry
    n,k=1024,4; I=Image.new('RGBA',(n*2,n*2),(0,0,0,0)); d=ImageDraw.Draw(I); r=rs(21); col=[(86,98,40),(142,100,52),(92,104,44),(158,122,56)]
    for i in range(4):
        ox,oy=(i%2+.5)*n,(i//2+.52)*n; cc=col[i]; dk=tuple(int(v*.72) for v in cc); lt=tuple(int(min(255,v*1.28)) for v in cc); P=[]
        if i<2:
            tips=[(-2.35,.62),(-1.25,.86),(0,1.0),(1.25,.88),(2.35,.60)]
            for j,(a,l) in enumerate(tips):
                for da,f in((-.40,.52),(-.27,.74),(-.17,.70),(-.09,.86),(0,1),(.09,.86),(.17,.70),(.27,.74),(.40,.52)): P.append((a+da,l*f*(1+r.normal()*.03)))
                if j<4: P.append(((a+tips[j+1][0])/2,.40))
            P+=[(2.95,.30),(3.14,.16),(-2.95,.30)]; pts=[(ox+math.sin(a)*l*n*.43,oy-math.cos(a)*l*n*.43+n*.02) for a,l in P]
        else:
            pts=[]
            for a in np.linspace(-3.0,3.0,90): l=(.60+.36*math.exp(-(a/.30)**2)+.10*math.cos(a))*(1+.035*math.sin(a*34)); pts.append((ox+math.sin(a)*l*n*.42,oy-math.cos(a)*l*n*.42)); 
            tips=[(-1.9,.5),(-1.2,.6),(-.6,.68),(0,.95),(.6,.68),(1.2,.6),(1.9,.5)]
        d.polygon(pts,fill=cc+(255,)); base=(ox,oy+n*(.08 if i<2 else .26))
        for a,l in tips: q=(ox+math.sin(a)*l*n*.40,oy-math.cos(a)*l*n*.40); d.line([base,q],fill=lt+(255,),width=9); [d.line([(base[0]+(q[0]-base[0])*t,base[1]+(q[1]-base[1])*t),(base[0]+(q[0]-base[0])*(t+.16)+math.cos(a)*s*n*.05,base[1]+(q[1]-base[1])*(t+.16)+math.sin(a)*s*n*.05)],fill=lt+(255,),width=4) for t in(.3,.5,.7) for s in(-1,1)]
        d.line([base,(ox+n*.03,oy+n*.46)],fill=dk+(255,),width=13)
    a=np.asarray(I.resize((n,n),Image.LANCZOS),np.float32)/255; al=a[...,3]; ix=edt(al<.5,return_distances=False,return_indices=True); rgb=a[...,:3][ix[0],ix[1]]; m=noise(n,n,[60,20,6],5); sp=np.clip(noise(n,n,[9,3],6)-1.4,0,1); rgb=rgb*(1+.10*m)[...,None]*(1-.45*sp)[...,None]; im('fx_leaf_d',np.dstack([rgb,al]))
def go(which=None):
    os.makedirs(ART,exist_ok=True)
    for f in(grip,deck,plis,alu,roue,fx):
        if not which or f.__name__ in which: f()
    print('board textures done')
