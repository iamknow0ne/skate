# Parked cars: three generic body shapes lofted from side, plan and section curves. x = length, nose at +x.
from geo_kit import *
from scipy.interpolate import PchipInterpolator as PI
def car(name,L,W,roof,hood,belt,wb,wr,c):
    """c: roofline as (x fraction, height), windows as x ranges on the side."""
    o=new(name); N_=150; xs=np.linspace(-L/2,L/2,N_); f=(xs+L/2)/L; top=PI(*zip(*c['top']))(f); bl=PI(*zip(*c['belt']))(f); plan=PI(*zip(*c['plan']))(f)*W/2; low=PI([0,.05,.16,.84,.95,1],[.40,.27,.21,.21,.25,.36])(f); gh=np.clip((top-bl)/.12,0,1); tum=c.get('tumble',.17)
    pts=[]; tags=[]
    for i in range(N_):
        w=plan[i]; b=min(bl[i],top[i]-.004); t=top[i]; z0=low[i]; h=b-z0; r=t-b; P=[(w*.90,z0),(w*.965,z0+h*.10),(w*.99,z0+h*.30),(w*1.0,z0+h*.55),(w*.992,z0+h*.74),(w*.985,z0+h*.80),(w*.955,z0+h*.965),(w*.935,b)]
        q=min(1,r/.30); wi=w*.935; wt=wi*(1-tum*q)-.03*q; ed=.055*q
        for u in(.08,.35,.65,.92): P.append((wi*(1-u)+wt*u+.012*math.sin(math.pi*u)*q,b+(r-ed)*u))
        for u in(.25,.6,1.): a=u*math.pi/2; P.append((wt-(1-math.cos(a))*0-.06*q*math.sin(a),b+r-ed+ed*math.sin(a)*.92))
        for u in(.7,.35,0): P.append(((wt-.06*q)*u,b+r-ed*.08*u**2+.0*q))
        pts.append(P)
    P=np.array(pts); K=P.shape[1]; V=np.zeros((N_,2*K-1,3)); V[:,:K,2]=-P[:,:,0]; V[:,:K,1]=P[:,:,1]; V[:,K:,2]=P[:,::-1,0][:,1:]; V[:,K:,1]=P[:,::-1,1][:,1:]; V[:,:,0]=xs[:,None]
    ends=lambda k:1-np.clip((np.abs(xs)-(L/2-.10))/.10,0,1)**2*k
    V[:,:,0]*=1-(.018*(np.abs(V[:,:,2])/(W/2))**3)*(np.abs(xs)[:,None]>L*.36)*1.6
    wx=(wb/2+c['off'],-wb/2+c['off']); ar=wr+.055; side=np.abs(V[:,:,2])>W*.36
    for cx in wx: # snap the grid to the wheel arches
        d=np.hypot(V[:,:,0]-cx,V[:,:,1]-wr); near=side&(np.abs(d-ar)<.028)&(V[:,:,1]<wr+ar*1.05); s=np.where(near,ar/np.maximum(d,1e-6),1); V[:,:,0]=cx+(V[:,:,0]-cx)*s; V[:,:,1]=np.where(near,wr+(V[:,:,1]-wr)*s,V[:,:,1])
    du=np.gradient(V,axis=1); dv=np.gradient(V,axis=0); nn=np.cross(dv,du); nn/=np.linalg.norm(nn,axis=2,keepdims=True)+1e-9; ctr=np.array([0,.7,0]); sg=np.sign(np.einsum('ijk,ijk->ij',nn,V-ctr)); nn*=np.where(np.median(sg)<0,-1,1); M2=2*K-1; T={}
    win=c['win']
    for i in range(N_-1):
        x=(xs[i]+xs[i+1])/2; fx=(x+L/2)/L
        for j in range(M2-1):
            p=(V[i,j]+V[i+1,j+1])/2; jj=min(j,M2-2-j)
            if any(np.hypot(p[0]-cx,p[1]-wr)<ar-.004 for cx in wx) and jj<8: continue
            m='peinture_auto'
            if jj<1: m='plastique'
            elif 7<=jj<=10 and any(a<fx<b for a,b in win) : m='vitre_auto'
            elif jj>=12 and (c['ws'][0]<fx<c['ws'][1] or c['rw'][0]<fx<c['rw'][1]): m='vitre_auto'
            elif 7<=jj<12 and (c['ws'][0]+.02<fx<c['ws'][1]-.05): m='vitre_auto' if False else m
            if fx>.965 and 3<=jj<=5: m='phare'
            if fx<.03 and 4<=jj<=7: m='feu_arriere'
            if fx>.985 and jj<=1: m='plastique'
            if m=='peinture_auto' and jj<7 and any(abs(fx-s_)<.0035 for s_ in c['seam']) and jj>1: m='plastique'
            a,b_,c_,d_=i*M2+j,i*M2+j+1,(i+1)*M2+j+1,(i+1)*M2+j; T.setdefault(m,[]).extend([[a,b_,c_],[a,c_,d_]])
    F=V.reshape(-1,3); FN=nn.reshape(-1,3)
    for m,t in T.items():
        t=np.array(t); g=np.cross(F[t[:,1]]-F[t[:,0]],F[t[:,2]]-F[t[:,0]]); 
        bad=np.einsum('ij,ij->i',g,FN[t[:,0]])<0; t[bad]=t[bad][:,[0,2,1]]; u,inv=np.unique(t,return_inverse=True); o.add(m,F[u],FN[u],F[u][:,[0,1]],inv.reshape(-1,3),K0)
    for e in(0,N_-1): # nose and tail caps
        R_=V[e]; cc=R_.mean(0); n=np.array([1. if e else -1.,0,0]); VV=np.concatenate([[cc],R_]); t=np.array([[0,k+1,k+2] for k in range(M2-1)]+[[0,M2,1]]); g=np.cross(VV[1]-VV[0],VV[2]-VV[0]); t=t if g@n>0 else t[:,[0,2,1]]; o.add('peinture_auto',VV,np.tile(n,(len(VV),1)),VV[:,[2,1]],t,K0)
        s=1 if e else -1; x=xs[e]+s*.004; q=lambda z0,z1,y0,y1,m,dx=0:o.quad(m,(x+s*dx,y0,z0),(x+s*dx,y0,z1),(x+s*dx,y1,z1),(x+s*dx,y1,z0),n,[(0,0),(1,0),(1,1),(0,1)],K0); q(-.26,.26,.44,.555,'immat',.006)
        if e: q(-W*.27,W*.27,.30,.42,'plastique'); q(-W*.22,W*.22,.60,.68,'plastique')
        else: q(-W*.30,W*.30,.28,.37,'plastique')
    for s in(-1,1): o.bx('peinture_auto',L*(c['ws'][0]-.5)+.02,bl[int(N_*c['ws'][0])]+.02,s*(W/2+.055),.13,.13,.17); o.bx('miroir',L*(c['ws'][0]-.5)-.047,bl[int(N_*c['ws'][0])]+.035,s*(W/2+.06),.004,.10,.14)
    for s in(-1,1):
        for fx in c['handle']: o.bx('peinture_auto',L*(fx-.5),bl[int(N_*fx)]-.115,s*(W/2*.993),.17,.025,.025)
    o.bx('plastique',0,.18,0,L*.9,.06,W*.82) # floor
    for cx in wx:
        o.bx('noir_mat',cx,.2,0,ar*2.05,ar*1.6,W*.80)
        for s in(-1,1):
            w=Mo(); z=.105; w.lathe('pneu',[(wr*.66,-z),(wr*.90,-z),(wr*.985,-z*.72),(wr,-z*.4),(wr,z*.4),(wr*.985,z*.72),(wr*.90,z),(wr*.66,z)],30); w.lathe('jante',[(wr*.67,z*.93),(wr*.62,z*.86),(wr*.60,z*.45)],30); w.lathe('noir_mat',[(wr*.61,z*.2),(0,z*.2)],20); w.lathe('jante',[(.075,z*.55),(.065,z*.70),(0,z*.72)],16)
            for k in range(c['spokes']):
                a=2*math.pi*k/c['spokes']; ca,sa=math.cos(a),math.sin(a)
                for off in(-.022,.022): p0=np.array([ca*.05-sa*off,z*.62,sa*.05+ca*off]); p1=np.array([ca*wr*.63-sa*off*1.5,z*.74,sa*wr*.63+ca*off*1.5]); w.tube('jante',[p0,(p0+p1)/2+np.array([0,.006,0]),p1],[.013,.012,.014],5)
            for k_,L_ in w.d.items(): # lathe axis y -> z, outward on side s
                f3=lambda v:np.stack([v[:,0],v[:,2]*s,v[:,1]*s],1).astype(np.float32) 
                for vv,nv,uv,tt in list(zip(*L_[:4])):
                    tt=tt-tt.min(); v2=f3(vv)+np.array([cx,wr,s*(W/2-.115)],np.float32); n2=f3(nv); g=np.cross(v2[tt[:,1]]-v2[tt[:,0]],v2[tt[:,2]]-v2[tt[:,0]]); tt=tt if np.einsum('ij,ij->i',g,n2[tt[:,0]]).sum()>0 else tt[:,[0,2,1]]; o.add(k_[2],v2,n2,uv,tt,K0)
car('citadine',3.95,1.74,1.47,0,0,2.52,.305,dict(top=[(0,.86),(.02,1.02),(.07,1.30),(.14,1.42),(.35,1.475),(.52,1.45),(.62,1.31),(.735,1.00),(.80,.955),(.92,.86),(.98,.72),(1,.60)],belt=[(0,.80),(.05,.95),(.2,.965),(.5,.925),(.73,.90),(.85,.88),(.95,.76),(1,.56)],plan=[(0,.74),(.03,.88),(.12,.965),(.4,1),(.75,.985),(.9,.90),(.97,.76),(1,.60)],win=[(.10,.20),(.225,.415),(.43,.665)],ws=(.60,.735),rw=(.015,.085),off=.04,seam=(.215,.425,.69),handle=(.27,.475),spokes=5))
car('berline',4.45,1.83,1.62,0,0,2.68,.345,dict(top=[(0,.95),(.02,1.10),(.06,1.42),(.12,1.56),(.35,1.625),(.54,1.60),(.63,1.45),(.73,1.13),(.80,1.08),(.93,.99),(.985,.82),(1,.66)],belt=[(0,.88),(.05,1.04),(.2,1.06),(.5,1.02),(.73,1.01),(.86,.99),(.96,.86),(1,.62)],plan=[(0,.78),(.03,.90),(.12,.97),(.4,1),(.76,.99),(.91,.92),(.975,.80),(1,.66)],win=[(.085,.185),(.205,.40),(.415,.655)],ws=(.60,.73),rw=(.012,.07),off=.03,seam=(.195,.408,.68),handle=(.25,.46),spokes=10))
car('fourgon',4.75,1.92,1.95,0,0,3.02,.325,dict(top=[(0,1.86),(.01,1.92),(.06,1.955),(.4,1.965),(.60,1.94),(.68,1.80),(.80,1.28),(.86,1.16),(.95,1.02),(.985,.86),(1,.66)],belt=[(0,1.12),(.3,1.13),(.6,1.10),(.80,1.08),(.9,.98),(.97,.84),(1,.62)],plan=[(0,.93),(.02,.98),(.12,1),(.6,1),(.8,.97),(.92,.90),(.98,.78),(1,.66)],win=[(.60,.755)],ws=(.665,.80),rw=(-.1,-.05),off=.06,seam=(.30,.585,.775),handle=(.34,.62),spokes=6,tumble=.10))
if __name__=='__main__':
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/StreamingAssets/City/cars.bin'),'wb') as f:
        L3=['citadine','berline','fourgon']; f.write(struct.pack('<i',3))
        for nme in L3:
            o=M[nme]; b=nme.encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<i',len(o.d)))
            for k,L in sorted(o.d.items()): V,Nn,U,T=map(np.concatenate,L[:4]); b=k[2].encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<ii',len(V),len(T)*3)+V.astype('<f4').tobytes()+Nn.astype('<f4').tobytes()+U.astype('<f4').tobytes()+T.astype('<i4').tobytes())
            print(nme,sum(sum(len(t) for t in L[3]) for L in o.d.values()),sorted(k[2] for k in o.d))
