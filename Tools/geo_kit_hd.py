# The Mac game's facade pieces: windows with moulded surrounds, ironwork, shopfronts with depth, dormers, chimneys. Fronts face -z, the wall is at z = 0, x runs along it.
# Sizes are nominal; geo_build_hd.py scales them to each opening and hides an id in the z scale (see PaveData.hlsl).
import math; from geo_lib import *
K0=(0,0,0); FULL=[(0,0),(1,0),(1,1),(0,1)]
class Mo(BagHD):
    def add(s,mat,V,Nn,U,T,key=None):
        n=np.asarray(Nn,float)
        if s.oc is None: s.oc=np.stack([0*n[:,1],np.clip(-n[:,1],0,1),0*n[:,1],0*n[:,1]],1)
        if s.o1 is None: s.o1=np.zeros((len(n),2))
        BagHD.add(s,mat,V,Nn,U,T,K0)
    def q(s,mat,a,b,c,d,uv=None,n=None):
        if n is None: n=np.cross(np.subtract(b,a),np.subtract(d,a)); n=-n/(np.linalg.norm(n)+1e-12)
        s.quad(mat,a,b,c,d,n,uv,K0)
    def bx(s,mat,x,y,z,sx,sy,sz,skip='b'):
        """Box from y up, z = its front face, sz deep; b skips the back, t the top, d the bottom."""
        a,b,c,d=x-sx/2,x+sx/2,z,z+sz
        s.q(mat,(a,y,c),(b,y,c),(b,y+sy,c),(a,y+sy,c),None,(0,0,-1))
        if 't' not in skip: s.q(mat,(a,y+sy,c),(b,y+sy,c),(b,y+sy,d),(a,y+sy,d),None,(0,1,0))
        if 'd' not in skip: s.q(mat,(a,y,c),(b,y,c),(b,y,d),(a,y,d),None,(0,-1,0))
        if 's' not in skip: s.q(mat,(a,y,c),(a,y+sy,c),(a,y+sy,d),(a,y,d),None,(-1,0,0)); s.q(mat,(b,y,c),(b,y+sy,c),(b,y+sy,d),(b,y,d),None,(1,0,0))
        if 'b' not in skip: s.q(mat,(a,y,d),(b,y,d),(b,y+sy,d),(a,y+sy,d),None,(0,0,1))
    def bev(s,mat,x,y,z,sx,sy,sz,e):
        """Raised panel with a chamfer all round."""
        a,b,c,d=x-sx/2,x+sx/2,y,y+sy; s.q(mat,(a+e,c+e,z),(b-e,c+e,z),(b-e,d-e,z),(a+e,d-e,z),None,(0,0,-1)); w=z+sz
        for P,n in((((a,c,w),(b,c,w),(b-e,c+e,z),(a+e,c+e,z)),(0,-1,-1)),(((a,d,w),(b,d,w),(b-e,d-e,z),(a+e,d-e,z)),(0,1,-1)),(((a,c,w),(a,d,w),(a+e,d-e,z),(a+e,c+e,z)),(-1,0,-1)),(((b,c,w),(b,d,w),(b-e,d-e,z),(b-e,c+e,z)),(1,0,-1))): s.q(mat,*P,None,n)
    def run(s,mat,x0,x1,prof,caps=True):
        """Horizontal moulding; prof = (out, up) from bottom to top."""
        for (o0,h0),(o1,h1) in zip(prof[:-1],prof[1:]):
            l=math.hypot(o1-o0,h1-h0)
            if l>1e-6: s.q(mat,(x0,h0,-o0),(x1,h0,-o0),(x1,h1,-o1),(x0,h1,-o1),[(x0,h0),(x1,h0),(x1,h0+l),(x0,h0+l)],(0,-(o1-o0)/l,-(h1-h0)/l))
        if caps:
            for x,k in((x0,-1),(x1,1)):
                P=[(x,h,-o) for o,h in prof]+[(x,prof[-1][1],0),(x,prof[0][1],0)]; c=np.mean(P,0); s.fan(mat,[c]+P,(k,0,0))
    def fan(s,mat,P,n):
        P=np.array(P,float); m=len(P)-1; T=[[0,i+1,(i+1)%m+1] for i in range(m)]; A=sum(np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]]) for t in T)
        if A@np.array(n,float)<0: T=[t[::-1] for t in T]
        s.add(mat,P,np.tile(np.array(n,float)/np.linalg.norm(n),(m+1,1)),P[:,[0,1]] if abs(n[2])>.5 else P[:,[2,1]],T)
    def around(s,mat,w,h,prof,y0=-.02):
        """Moulding round three sides of an opening w by h; prof = (away from the edge, out)."""
        for (u0,p0),(u1,p1) in zip(prof[:-1],prof[1:]):
            l=math.hypot(u1-u0,p1-p0); nu,nz=-(p1-p0)/l,-(u1-u0)/l
            for k in(-1,1): s.q(mat,(k*(w/2+u0),y0,-p0),(k*(w/2+u1),y0,-p1),(k*(w/2+u1),h+u1,-p1),(k*(w/2+u0),h+u0,-p0),[(u0,y0),(u1,y0),(u1,h+u1),(u0,h+u0)],(k*nu,0,nz))
            s.q(mat,(-(w/2+u0),h+u0,-p0),(w/2+u0,h+u0,-p0),(w/2+u1,h+u1,-p1),(-(w/2+u1),h+u1,-p1),[(-w/2,h+u0),(w/2,h+u0),(w/2,h+u1),(-w/2,h+u1)],(0,nu,nz))
        s.fan(mat,[(-(w/2+u),y0,-p) for u,p in prof]+[(-(w/2+prof[-1][0]),y0,0)],(0,-1,0)); s.fan(mat,[((w/2+u),y0,-p) for u,p in prof]+[((w/2+prof[-1][0]),y0,0)],(0,-1,0))
    def lathe(s,mat,prof,n=12,c=(0,0),sm=True):
        th=np.linspace(0,2*np.pi,n+1); L=0
        for (r0,y0),(r1,y1) in zip(prof[:-1],prof[1:]):
            dr,dy=r1-r0,y1-y0; l=math.hypot(dr,dy)
            if l<1e-6: continue
            V=[(c[0]+r*np.cos(t),y,c[1]+r*np.sin(t)) for r,y in((r0,y0),(r1,y1)) for t in th]; N=[(np.cos(t)*dy/l,-dr/l,np.sin(t)*dy/l) for _ in(0,1) for t in th]; U=[(t*max(r0,r1),v) for v in(L,L+l) for t in th]; k=n+1; T=np.array([q for i in range(n) for q in([i,i+k,i+1],[i+1,i+k,i+k+1])]); V=np.array(V); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); s.add(mat,V,N,U,T[:,[0,2,1]] if np.einsum('ij,ij->i',f,np.array(N)[T[:,0]]).sum()<0 else T); L+=l
    def ball(s,mat,c,r,k=(1,1,1),n=14):
        th,ph=np.meshgrid(np.linspace(0,2*np.pi,n+1),np.linspace(-np.pi/2,np.pi/2,n//2+1)); d=np.stack([np.cos(ph)*np.cos(th),np.sin(ph),np.cos(ph)*np.sin(th)],-1).reshape(-1,3); k=np.array(k,float); N=d/k; N/=np.linalg.norm(N,axis=1,keepdims=True); w=n+1; T=np.array([q for i in range(n//2) for j in range(n) for q in([i*w+j,i*w+j+1,(i+1)*w+j],[i*w+j+1,(i+1)*w+j+1,(i+1)*w+j])]); V=np.array(c,float)+d*r*k; f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); bad=np.einsum('ij,ij->i',f,N[T].mean(1))<0; T[bad]=T[bad][:,[0,2,1]]; s.add(mat,V,N,np.stack([th.ravel(),ph.ravel()],1),T)
    def glass(s,mat,x0,x1,y0,y1,z,w,h,ox=0,oy=0,flag=(0,0)):
        s.o1=[(w,h)]*4; s.oc=[(0,flag[0],flag[1],0)]*4; s.q(mat,(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),[(x0-ox,y0-oy),(x1-ox,y0-oy),(x1-ox,y1-oy),(x0-ox,y1-oy)],(0,0,-1))
    def iron(s,k,a,b,c,d):
        u,v=(k%2)*.5,(k//2)*.5; e=.002; uv=[(u+e,v+e),(u+.5-e,v+e),(u+.5-e,v+.5-e),(u+e,v+.5-e)]; n=np.cross(np.subtract(b,a),np.subtract(d,a)); n/=np.linalg.norm(n); s.quad('h_fer',a,b,c,d,n,uv,K0)
M={}
def new(n): M[n]=Mo(); return M[n]
ST,BL,BO='h_pierre','h_blanc','h_bois'
# ---- casement windows. The frame stands .27 behind the wall
def sash(o,w,h,z,bars=2,low=.34,imp=0,openl=False,fr=BL,basse=False):
    t=.05; o.bx(fr,-w/2+t/2,0,z,t,h,.09,'btd'); o.bx(fr,w/2-t/2,0,z,t,h,.09,'btd'); o.bx(fr,0,h-t,z,w-2*t,t,.09,'bts'); o.bx(fr,0,-.01,z-.025,w,.05,.11,'bs'); H=h-t-imp; x0,x1=-w/2+t,w/2-t; m=0.
    if imp: o.bx(fr,0,H-.03,z-.01,w-2*t,.07,.09,'bs'); o.glass('h_verre',x0,x1,H+.04,h-t,z+.045,w,h,-w/2); o.bx(fr,0,H+.04,z+.02,.035,imp-.04,.03,'btd')
    for k,(a,b) in enumerate(((x0,m),(m,x1))):
        if openl and k==0:
            o.glass('h_verre',a,b,.04,H,z+.09,w,h,-w/2,0,(1,0)); th=math.radians(68); c,s=math.cos(th),math.sin(th); W=b-a; P=lambda u,y,q=0.:(a+u*c+q*s,y,z+.05+u*s-q*c)
            for u0,u1,y0,y1 in((0,.055,.04,H),(W-.055,W,.04,H),(.055,W-.055,.04,.04+low),(.055,W-.055,H-.05,H)):
                o.q(fr,P(u0,y0),P(u1,y0),P(u1,y1),P(u0,y1),None,(s,0,-c)); o.q(fr,P(u0,y0,-.04),P(u1,y0,-.04),P(u1,y1,-.04),P(u0,y1,-.04),None,(-s,0,c))
            o.q(fr,P(W,.04),P(W,H),P(W,H,-.04),P(W,.04,-.04),None,(c,0,s)); o.o1=[(w,h)]*4; o.q('h_verre',P(.055,.04+low),P(W-.055,.04+low),P(W-.055,H-.05),P(.055,H-.05),[(0,low),(W,low),(W,H),(0,H)],(s,0,-c)); continue
        g0=.04+low; o.bx(fr,a+.0275,.04,z+.012,.055,H-.04,.05,'btd'); o.bx(fr,b-.0275,.04,z+.012,.055,H-.04,.05,'btd'); c,W=(a+b)/2,b-a-.11; o.bx(fr,c,H-.05,z+.012,W,.05,.05,'bts'); o.glass('h_verre',a+.055,b-.055,g0,H-.05,z+.045,w,h,-w/2,0,(0,1 if basse else 0))
        if low>.1: o.bx(fr,c,.04,z+.03,W,low,.03,'bds'); o.bev(fr,c,.09,z+.018,W-.07,low-.11,.012,.018); o.bx(fr,c,.04+low-.035,z+.012,W,.045,.05,'bs')
        else: o.bx(fr,c,.04,z+.012,W,low,.05,'bds')
        for i in range(1,bars+1): o.bx(fr,c,g0+(H-.05-g0)*i/(bars+1)-.013,z+.022,W,.026,.03,'bs')
    if not openl: o.bx(fr,m,.04,z-.008,.05,H-.04,.03,'btd'); o.bx('laiton',m,h*.42,z-.03,.03,.09,.025,'b')
W0,H0=1.1,2.2
def sill(o,w=W0,p=.13): o.run(ST,-w/2-.17,w/2+.17,[(.03,-.13),(.07,-.10),(.07,-.075),(p,-.06),(p,-.005),(p-.02,.004),(0,.008)]); o.run(ST,-w/2,w/2,[(0,.008),(-.28,.014)],False)
ARCH=[(0,-.02),(0,.055),(.022,.072),(.085,.072),(.098,.098),(.15,.104),(.168,.07),(.185,.0)]
def key(o,h,p=.13,w=.17):
    a,b=w/2-.02,w/2+.025; V=lambda x,y,z:(x,y,-z)
    o.q(ST,V(-a,h-.03,p-.02),V(a,h-.03,p-.02),V(b,h+.26,p+.02),V(-b,h+.26,p+.02),None,(0,-.1,-1)); o.q(ST,V(-a,h-.03,0),V(a,h-.03,0),V(a,h-.03,p-.02),V(-a,h-.03,p-.02),None,(0,-1,0)); o.q(ST,V(-b,h+.26,0),V(b,h+.26,0),V(b,h+.26,p+.02),V(-b,h+.26,p+.02),None,(0,1,0))
    for k in(-1,1): o.q(ST,V(k*a,h-.03,0),V(k*b,h+.26,0),V(k*b,h+.26,p+.02),V(k*a,h-.03,p-.02),None,(k,0,0))
def bracket(o,x,y1,hh,d,w,mat=ST,n=10):
    """Scrolled bracket: S profile, hangs hh under y1, d deep at the top."""
    P=[(0,-hh),(.10*d,-hh*.99)]+[(d*(.12+.88*(.5-.5*math.cos(math.pi*t))**.8),-hh*(1-.86*t**1.35)) for t in np.linspace(.08,1,n)]+[(d,-.02),(d,0)]
    for k in(-1,1): o.fan(mat,[(x+k*w/2,y1-hh*.35,-d*.3)]+[(x+k*w/2,y1+y,-z) for z,y in P]+[(x+k*w/2,y1,0)],(k,0,0))
    for (z0,a0),(z1,a1) in zip(P[:-1],P[1:]): l=math.hypot(z1-z0,a1-a0); o.q(mat,(x-w/2,y1+a0,-z0),(x+w/2,y1+a0,-z0),(x+w/2,y1+a1,-z1),(x-w/2,y1+a1,-z1),None,(0,-(z1-z0)/l,-(a1-a0)/l))
    for k in(-.62,0,.62): o.q(mat,(x+k*w/2-.012,y1-hh*.5,-d*.62-.004),(x+k*w/2+.012,y1-hh*.5,-d*.62-.004),(x+k*w/2+.012,y1-.05,-d-.012),(x+k*w/2-.012,y1-.05,-d-.012),None,(0,-.6,-1))
for s_ in range(3):
    for v in range(3):
        o=new(f'baie{s_}_{v}'); sash(o,W0,H0,.27,2 if v!=1 else 3,.34 if v!=1 else .26,.0 if v!=1 else .42,v==2); sill(o)
        o.around(ST,W0,H0,ARCH if s_<2 else [(0,-.02),(0,.05),(.14,.055),(.155,0)])
        if s_==0: # entablature on two brackets
            o.bx(ST,0,H0+.185,-.05,W0+.37,.2,.06,'bt'); o.run(ST,-W0/2-.30,W0/2+.30,[(.05,H0+.36),(.10,H0+.375),(.10,H0+.41),(.21,H0+.445),(.25,H0+.45),(.25,H0+.515),(.275,H0+.54),(.275,H0+.56),(0,H0+.60)]); [bracket(o,k*(W0/2+.20),H0+.375,.42,.20,.13,ST,6) for k in(-1,1)]; o.bev(ST,0,H0+.215,-.066,.62,.13,.017,.02)
        if s_==1: o.run(ST,-W0/2-.24,W0/2+.24,[(.06,H0+.185),(.10,H0+.20),(.10,H0+.225),(.17,H0+.25),(.17,H0+.295),(0,H0+.32)]); key(o,H0-.02,.15)
        if s_==2: key(o,H0-.02,.09)
for v in range(3): o=new(f'baief_{v}'); sash(o,W0,H0,.17,2 if v!=1 else 1,.0 if v!=1 else .3,.0 if v!=1 else .5,v==2); sill(o,W0,.09)
o=new('baie_basse'); sash(o,W0,H0,.2,2,.05,.0,False,BL,True); sill(o,W0,.10); [o.lathe('fer',[(.012,.0),(.012,1.72),(.0,1.8)],6,(x,-.03)) for x in np.linspace(-.49,.49,9)]; [o.bx('fer',0,y,-.045,W0,.03,.03,'') for y in(.1,.9,1.6)]
o=new('baie_large'); w,h=1.9,1.5; F_='alu'
for x in(-w/2+.03,w/2-.03): o.bx(F_,x,0,.12,.06,h,.09,'btd')
for y in(0,h-.06): o.bx(F_,0,y,.12,w-.12,.06,.09,'bs')
o.bx(F_,.02,.06,.13,.07,h-.12,.05,'btd'); o.glass('h_verre',-w/2+.06,w/2-.06,.06,h-.06,.18,w,h,-w/2); o.run('h_beton',-w/2-.06,w/2+.06,[(.0,-.1),(.06,-.08),(.06,-.02),(-.12,.0)])
# ---- ironwork
for k in range(4):
    o=new(f'gc{k}'); o.iron(k,(-.55,.05,-.085),(.55,.05,-.085),(.55,.96,-.085),(-.55,.96,-.085)); o.run('fer',-.57,.57,[(.055,.955),(.115,.955),(.122,.975),(.108,.995),(.066,.995),(.055,.975),(.055,.955)]); o.bx('fer',0,.045,-.1,1.12,.022,.03,'')
    for x in(-.56,.56): [o.bx('fer',x,y,-.09,.022,.022,.13,'b') for y in(.06,.94)]
    o=new(f'balcon{k}'); o.iron(k,(-.5,.05,0),(.5,.05,0),(.5,.97,0),(-.5,.97,0)); o.run('fer',-.5,.5,[(-.034,.965),(.034,.965),(.044,.985),(.028,1.012),(-.028,1.012),(-.044,.985),(-.034,.965)],False); o.bx('fer',0,.035,-.018,1.,.024,.036,''); o.bx('fer',-.5,0,-.018,.036,.98,.036,'td')
    o=new(f'bout{k}'); o.iron(k,(0,.05,0),(0,.05,-.72),(0,.97,-.72),(0,.97,0)); o.bx('fer',0,.965,-.74,.075,.046,.74,''); o.bx('fer',0,.035,-.74,.036,.024,.74,''); o.bx('fer',0,0,-.75,.04,.99,.04,'td')
o=new('console'); bracket(o,0,0,.66,.70,.2,ST,11); o.bx(ST,0,-.02,-.74,.26,.05,.74,'b')
o=new('console_s'); bracket(o,0,0,.46,.52,.18,ST,9); o.bx(ST,0,-.02,-.56,.24,.05,.56,'b')
o=new('modillon')
for x in(-.25,.25): o.bx(ST,x,0,-.34,.15,.10,.34,'bt'); o.bx(ST,x,-.075,-.20,.12,.075,.20,'bt')
o=new('geranium'); o.bx('terrecuite',0,.0,-.19,.86,.15,.16,''); g='geranium'
for z,t in((-.21,.10),(-.11,-.05),(-.04,.0)): o.o1=None; o.quad(g,(-.5,.06,z),(.5,.06,z),(.5,.50,z-t),(-.5,.50,z-t),(0,.35,-1),FULL,K0)
o.quad(g,(-.5,.14,-.26),(.5,.14,-.26),(.5,.2,.05),(-.5,.2,.05),(0,1,0),[(0,.0),(1,.0),(1,.6),(0,.6)],K0)
# ---- roofs
for i in range(2):
    o=new(f'lucarne{i}'); w,h,d=1.5,2.1,1.15
    for k in(-1,1): o.q('h_zinc',(k*w/2,.0,0),(k*w/2,h,0),(k*w/2,h,d),(k*w/2,.0,d),None,(k,0,0)); o.bx(ST,k*(w/2-.13),.1,-.06,.27,h-.1,.2,'btd'); o.bx(ST,k*(w/2-.13),.42,-.085,.18,h-.7,.03,'b'); bracket(o,k*(w/2+.09),.72,.62,.02,.18,ST,3)
    o.run(ST,-w/2-.07,w/2+.07,[(.04,.0),(.13,.03),(.13,.12),(-.15,.16)]); sash_=Mo(); Hs=1.62
    t=.05; o.bx(BL,-.47,.2,.1,.06,Hs,.06,'btd'); o.bx(BL,.47,.2,.1,.06,Hs,.06,'btd'); o.bx(BL,0,.2,.09,.08,Hs,.05,'btd'); [o.bx(BL,0,y,.105,.9,.04,.05,'bs') for y in(.2,.62,1.04,1.44,1.78)]; o.glass('h_verre',-.48,.48,.2,1.82,.14,1.,1.65,-.48,.2); [o.q(ST,(k*.49,.16,-.06),(k*.49,1.85,-.06),(k*.49,1.85,.16),(k*.49,.16,.16),None,(-k,0,0)) for k in(-1,1)]; o.bx(ST,0,1.83,-.06,1.0,h-1.83,.2,'bts'); key(o,1.83,.12,.16)
    o.run(ST,-w/2-.12,w/2+.12,[(.06,h),(.10,h+.02),(.10,h+.06),(.20,h+.11),(.20,h+.17),(0,h+.19)])
    if i==0: C=[(-w/2-.12,h+.17)]+[(x,h+.17+.40*math.sqrt(max(0,1-(x/(w/2+.16))**2))) for x in np.linspace(-w/2-.02,w/2+.02,9)]+[(w/2+.12,h+.17)]
    else: C=[(-w/2-.12,h+.17),(0,h+.60),(w/2+.12,h+.17)]
    o.fan(ST,[(0,h+.25,-.08)]+[(x,y,-.08) for x,y in C],(0,0,-1))
    for (x0,y0),(x1,y1) in zip(C[:-1],C[1:]): l=math.hypot(x1-x0,y1-y0); n=(-(y1-y0)/l,(x1-x0)/l,0); o.q('h_zinc',(x0,y0+.05,-.24),(x1,y1+.05,-.24),(x1,y1+.05,d+.3),(x0,y0+.05,d+.3),None,n); o.q(ST,(x0,y0-.03,-.22),(x1,y1-.03,-.22),(x1,y1+.05,-.24),(x0,y0+.05,-.24),None,(0,0,-1)); o.q(ST,(x0,y0-.03,-.22),(x1,y1-.03,-.22),(x1,y1-.03,-.08),(x0,y0-.03,-.08),None,(-n[0],-n[1],0))
for i,(w,hh,np_) in enumerate(((1.5,2.0,4),(2.7,2.3,8),(4.0,2.1,12))):
    o=new(f'cheminee{i}'); z=.32
    for k in(-1,1): o.q('h_brique',(-w/2,-2.5,k*z),(w/2,-2.5,k*z),(w/2,hh,k*z),(-w/2,hh,k*z),None,(0,0,k)); o.q('h_brique',(k*w/2,-2.5,-z),(k*w/2,-2.5,z),(k*w/2,hh,z),(k*w/2,hh,-z),None,(k,0,0))
    for y,e,t in((hh-.34,.05,.07),(hh,.07,.10)): o.bx(ST,0,y,-z-e,w+2*e,t,2*(z+e),'')
    r=np.random.RandomState(i)
    for j in range(np_): x=(j-(np_-1)/2)*(w-.32)/(np_-1); h=.34+.42*(r.rand()<.35)+r.rand()*.12; y=hh+.1; o.lathe('terrecuite',[(.115,y),(.088,y+h),(.108,y+h),(.108,y+h+.06),(.07,y+h+.06),(.07,y+h-.1)],9,(x,r.uniform(-.1,.1)))
o=new('antenne'); o.lathe('acier',[(.018,-.6),(.018,2.2),(0,2.2)],5); o.bx('acier',0,2.0,-.5,.015,.015,1.0,''); [o.bx('acier',0,2.02,z,.5-.05*j,.01,.01,'') for j,z in enumerate(np.linspace(-.5,.45,7))]
o=new('descente'); o.lathe('h_zincmat',[(.05,0),(.05,1)],9,(0,-.10))
o=new('dauphin'); o.lathe('fonte_brune',[(.058,.12),(.058,1.9),(.075,1.92),(.075,2.0),(.055,2.02)],9,(0,-.10)); o.lathe('fonte_brune',[(.07,1.0),(.07,1.05)],9,(0,-.1)); o.bx('fonte_brune',0,.06,-.22,.11,.12,.16,'')
o=new('collier'); o.lathe('h_zincmat',[(.05,-.03),(.066,-.02),(.066,.02),(.05,.03)],9,(0,-.1)); o.bx('fer',0,-.012,-.1,.03,.024,.1,'b')
# ---- doors, 2.5 by 3.5 with a fanlight, and 1.2 by 2.6
def leaf(o,x0,x1,y0,y1,z,mat,rows):
    c,w=(x0+x1)/2,x1-x0; o.bx(mat,c,y0,z,w,y1-y0,.05,'btd'); H=y1-y0
    for a,b in rows: o.bx(mat,c,y0+a*H,z-.012,w-.14,(b-a)*H,.012,'b'); o.bev(mat,c,y0+a*H+.05,z-.026,w-.24,(b-a)*H-.10,.026,.045)
o=new('portail'); w,h=2.5,3.5; o.around(BO,w-.24,h-.12,[(0,.0),(0,.03),(.05,.05),(.07,.05),(.12,.02)],0); [leaf(o,a,b,.02,2.72,.0+.0,BO,((.03,.10),(.13,.42),(.47,.96))) for a,b in((-1.13,-.02),(.02,1.13))]; o.bx(BO,0,.02,-.05,.09,2.7,.05,'btd'); o.run(BO,-1.13,1.13,[(.0,2.70),(.05,2.72),(.05,2.80),(.02,2.84),(0,2.85)]); o.glass('h_verre',-1.13,1.13,2.85,3.38,.02,2.3,.6,-1.13,2.85); o.iron(0,(-1.13,2.85,-.02),(0,2.85,-.02),(0,3.38,-.02),(-1.13,3.38,-.02)); o.iron(0,(0,2.85,-.02),(1.13,2.85,-.02),(1.13,3.38,-.02),(0,3.38,-.02)); [(o.ball('laiton',(k*.17,1.28,-.085),.038,(1,1,.8),18),o.ball('laiton',(k*.17,1.28,-.03),.05,(1,1,.22),18),o.bx('laiton',k*.17,1.268,-.07,.024,.024,.06)) for k in(-1,1)]; [o.bx('laiton',k*.58,.04,-.018,.96,.22,.01,'b') for k in(-1,1)]
o=new('porte'); leaf(o,-.6,.6,.0,2.05,.02,BO,((.04,.16),(.20,.50),(.54,.97))); o.bx(BO,0,2.05,-.02,1.2,.07,.06,'bs'); o.glass('h_verre',-.56,.56,2.12,2.56,.04,1.12,.45,-.56,2.12); o.iron(3,(-.56,2.12,.0),(.56,2.12,.0),(.56,2.56,.0),(-.56,2.56,.0)); o.ball('laiton',(.44,1.04,-.055),.030,(1,1,.8),16); o.ball('laiton',(.44,1.04,-.008),.04,(1,1,.2),16); o.bx('gris_mat',-.8,1.35,-.02,.13,.24,.02,'b'); o.bx('laiton',-.8,1.40,-.024,.09,.13,.01,'b')
# ---- shopfronts: joinery applied on the stone, the panes .1 behind it, a floor to the display. a: 2.2 m, b: 4.6 m with a recessed door
def pilaster(o,x,h,w=.17,p=.07): o.bx(BO,x,0,-p-.02,w+.03,.42,p+.08,'bt'); o.bx(BO,x,.42,-p,w,h-.62,p+.06,'btd'); o.bev(BO,x,.55,-p-.012,w-.06,h-.98,.012,.016); o.run(BO,x-w/2-.02,x+w/2+.02,[(p,h-.26),(p+.035,h-.23),(p+.035,h-.16),(p+.015,h-.14),(p+.015,h),(0,h)])
def pane(o,x0,x1,v,H=3.,foot=.46):
    c,w=(x0+x1)/2,x1-x0; o.bx(BO,c,0,-.02,w,foot,.1,'bt'); n=max(1,round(w/1.0))
    for i in range(n): o.bev(BO,x0+w*(i+.5)/n,.10,-.038,w/n-.12,foot-.17,.018,.028)
    o.run(BO,x0,x1,[(.02,foot),(.055,foot+.01),(.055,foot+.045),(-.10,foot+.06)],False); y0=foot+.05; tr=2.28 if v!=1 else None; ztr=.08
    if tr: o.glass('h_boutique',x0,x1,tr+.07,H-.14,ztr+.02,w,2.3,x0,y0-.0); o.bx(BO,c,tr,ztr-.05,w,.07,.07,'bs'); [o.bx(BO,x0+w*i/(2*n),tr+.07,ztr-.01,.035,H-.21-tr,.03,'btd') for i in range(1,2*n)]
    o.glass('h_boutique',x0,x1,y0,tr or H-.14,ztr+.02,w,2.3,x0,y0); o.bx(BO,c,H-.14,ztr-.05,w,.14,.09,'bts'); [o.bx(BO,x,y0,ztr-.04,.05,H-.14-y0,.07,'btd') for x in(x0+.025,x1-.025)]
    if v==2 and w>1.4: o.bx(BO,c,y0,ztr-.04,.05,(tr or H-.14)-y0,.07,'btd')
def sdoor(o,x0,x1,z,H=3.):
    c,w=(x0+x1)/2,x1-x0; o.bx(BO,c,.02,z,w,.34,.05,'btd'); o.bev(BO,c,.08,z-.014,w-.2,.22,.014,.02); [o.bx(BO,x,.02,z,.09,2.18,.05,'btd') for x in(x0+.045,x1-.045)]; o.bx(BO,c,2.12,z,w-.18,.09,.05,'bts'); o.glass('h_boutique',x0+.09,x1-.09,.36,2.12,z+.025,w+1.,2.3,x0-.5,-.05); o.bx(BO,c,2.2,z-.03,w,.08,.09,'bs'); o.glass('h_boutique',x0,x1,2.28,H-.14,z+.025,w+1.,2.3,x0-.5,-.05); o.bx(BO,c,H-.14,z-.03,w,.14,.09,'bts'); o.bx('laiton',x1-.13,.85,z-.06,.025,.42,.025,'')
for v in range(3):
    o=new(f'dev_a{v}'); H=3.; [pilaster(o,k*(1.1-.085),H) for k in(-1,1)]
    if v==1: pane(o,-1.02,.02,v); sdoor(o,.06,1.01,.10); o.bx(BO,.04,0,.02,.06,H-.1,.1,'btd')
    else: pane(o,-1.02,1.02,v)
for v in range(2):
    o=new(f'dev_b{v}'); H=3.; [pilaster(o,k*(2.3-.085),H) for k in(-1,1)]; c=0. if v==0 else 1.2; a,b=c-.62,c+.62; dz=.82; pane(o,-2.2,a,2,H); pane(o,b,2.2,0 if v else 2,H); [pilaster(o,x,H,.11,.05) for x in(a,b)]
    # the entrance is set back: side panes, tiled step, ceiling
    for x,k in((a,1),(b,-1)):
        x1=c+k*-.47; o.o1=[(1.,2.3)]*4; o.q('h_boutique',(x,.5,.08),(x1,.5,dz),(x1,H-.14,dz),(x,H-.14,.08),[(0,0),(.8,0),(.8,2.3),(0,2.3)],(k*dz,0,-.15)); o.q(BO,(x,0,.06),(x1,0,dz-.02),(x1,.52,dz-.02),(x,.52,.06),None,(k*dz,0,-.15))
    sdoor(o,c-.47,c+.47,dz); o.q('granit',(a,.02,-.02),(b,.02,-.02),(c+.47,.02,dz+.05),(c-.47,.02,dz+.05),None,(0,1,0)); o.q(BO,(a,H-.14,-.02),(b,H-.14,-.02),(c+.47,H-.14,dz+.05),(c-.47,H-.14,dz+.05),None,(0,-1,0)); o.bx(BO,c,H-.14,-.03,b-a,.14,.08,'b')
o=new('rideau'); H=3.
for i in range(1): o.q('h_rideau',(-1.02,0,.06),(1.02,0,.06),(1.02,2.72,.06),(-1.02,2.72,.06),[(0,0),(2.04,0),(2.04,2.72),(0,2.72)],(0,0,-1))
o.bx('alu',0,2.70,-.10,2.1,.30,.2,'b'); [o.bx('alu',x,0,-.01,.07,2.72,.09,'btd') for x in(-1.06,1.06)]; o.bx('alu',0,0,.02,2.04,.07,.05,'b')
o=new('fascia'); o.run(BO,-.5,.5,[(0,0),(.10,.0),(.12,.03),(.09,.06),(.075,.08),(.075,.50),(.09,.52),(.10,.55),(.20,.60),(.24,.61),(.24,.67),(.27,.69),(.27,.71),(0,.76)])
for i,(L_,dr) in enumerate(((1.45,.62),(.95,.52),(1.7,.55))): # awnings: canvas on two arms, a slight belly, a hanging hem
    o=new(f'store{i}'); P=[(.04,.08)]+[(.04+L_*t,.08-dr*t-.035*math.sin(math.pi*t)) for t in(.25,.5,.75,1.)]; v=0.
    for (z0,y0),(z1,y1) in zip(P[:-1],P[1:]):
        l=math.hypot(z1-z0,y1-y0); uv=[(0,v),(1,v),(1,v+l),(0,v+l)]; n=np.array([0,(z1-z0)/l,(y1-y0)/l]); [o.q('h_banne',(-.5,y0,-z0),(.5,y0,-z0),(.5,y1,-z1),(-.5,y1,-z1),uv,s*n) for s in(1,-1)]; v+=l
    z,y=P[-1]; [o.q('h_banne',(-.5,y,-z-.005*s),(.5,y,-z-.005*s),(.5,y-.2,-z-.005*s),(-.5,y-.2,-z-.005*s),[(0,v),(1,v),(1,v+.2),(0,v+.2)],(0,0,-s)) for s in(1,-1)]; o.bx('alu',0,y-.03,-z-.0,.995,.05,.05,''); o.bx('alu',0,.0,-.12,.99,.13,.12,'b')
    for x in(-.47,.47): a=np.array([x,-.16,-.03]); b=np.array([x,y-.02,-z+.03]); o.q('alu',a+(-.004,-.02,0),b+(-.004,-.02,0),b+(-.004,.02,0),a+(-.004,.02,0),None,(-1,0,0)); o.q('alu',a+(.004,-.02,0),b+(.004,-.02,0),b+(.004,.02,0),a+(.004,.02,0),None,(1,0,0))
o=new('drapeau0') # pharmacy cross, lit
o.bx('gris_mat',0,-.03,-.55,.05,.06,.55,'b')
for k in(-1,1):
    x=k*.055; [o.q('feu_vert',(x,y0,z0),(x,y0,z1),(x,y1,z1),(x,y1,z0),None,(k,0,0)) for y0,y1,z0,z1 in((-.12,.12,-1.05,-.45),(.12,.36,-.87,-.63),(-.36,-.12,-.87,-.63))]
for y0,y1,z0,z1 in((-.12,.12,-1.05,-.45),(-.36,.36,-.87,-.63)): o.bx('gris_mat',0,y0,z0,.10,y1-y0,z1-z0,'')
o=new('drapeau1'); [o.fan('feu_arriere',[(k*.07,0,-.42),(k*.07,.42,-.42),(k*.07,.0,-.62),(k*.07,-.42,-.42),(k*.07,0,-.22)],(k,0,0)) for k in(-1,1)]; [o.q('feu_arriere',(-.07,a[0],a[1]),(.07,a[0],a[1]),(.07,b[0],b[1]),(-.07,b[0],b[1]),None,(0,(a[0]+b[0]),(a[1]+b[1]+.84))) for a,b in(((.42,-.42),(0,-.62)),((0,-.62),(-.42,-.42)),((-.42,-.42),(0,-.22)),((0,-.22),(.42,-.42)))]; o.bx('gris_mat',0,-.02,-.25,.04,.04,.25,'b')
o=new('drapeau2'); o.bx('fer',0,.30,-.75,.025,.025,.75,'b'); th=np.linspace(0,2*np.pi,21)[:-1]; [o.fan(BO,[(k*.03,0,-.45)]+[(k*.03,.27*np.sin(t),-.45+.27*np.cos(t)) for t in th],(k,0,0)) for k in(-1,1)]; [o.q('laiton',(-.034,.27*np.sin(a),-.45+.27*np.cos(a)),(.034,.27*np.sin(a),-.45+.27*np.cos(a)),(.034,.27*np.sin(b),-.45+.27*np.cos(b)),(-.034,.27*np.sin(b),-.45+.27*np.cos(b)),None,(0,np.sin(a),np.cos(a))) for a,b in zip(th,np.roll(th,-1))]
# ---- small things low on the wall and in the ground
def cast(n,cell,w,h,flat): # one square of the cast iron sheet
    o=new(n); u,v=(cell%2)*.5,.5-(cell//2)*.5; uv=[(u,v),(u+.5,v),(u+.5,v+.5),(u,v+.5)]
    if flat: o.q('h_fonte',(-w/2,.007,-h/2),(w/2,.007,-h/2),(w/2,.007,h/2),(-w/2,.007,h/2),uv,(0,1,0))
    else: o.q('h_fonte',(-w/2,0,-.012),(w/2,0,-.012),(w/2,h,-.012),(-w/2,h,-.012),uv,(0,0,-1)); o.around(ST,w,h,[(0,.0),(0,.02),(.06,.02),(.06,0)],0)
cast('regard',0,.86,.86,True); cast('trappe',1,.62,.5,True); cast('grille',2,.75,.42,True); cast('soupirail',3,.7,.26,False)
def write(path=None):
    O=path or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Geo/kit_hd.bin'); tot={}
    with open(O,'wb') as f:
        f.write(struct.pack('<i',len(M)))
        for n,o in M.items():
            b=n.encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<i',len(o.d))); tot[n]=0
            for k in sorted(o.d): b=k[2].encode(); q,t=o.pack(o.d[k]); tot[n]+=t; f.write(struct.pack('<i',len(b))+b+q)
    print(len(M),sorted({k[2] for o in M.values() for k in o.d})); print(tot)
if __name__=='__main__': write()
