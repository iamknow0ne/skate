# The parts of Paris: windows, ironwork, shopfronts, street furniture, trees. Fronts face -z, x along the wall.
from geo_lib import *; import math
K0=(0,0,0)
class Mo(Bag):
    def bx(s,mat,x,y,z,sx,sy,sz,skip=''): s.box(mat,(x,y,z),(1,0),sx,sy,sz,K0,skip)
    def lathe(s,mat,prof,n=16,c=(0,0),flute=0):
        th=np.linspace(0,2*np.pi,n+1); P=np.array(prof,float); L=0
        for (r0,y0),(r1,y1) in zip(P[:-1],P[1:]):
            dr,dy=r1-r0,y1-y0; l=math.hypot(dr,dy)
            if l<1e-6: continue
            V=[];Nn=[];U=[]
            for r,y,v in ((r0,y0,L),(r1,y1,L+l)):
                for t in th: V.append((c[0]+r*np.cos(t),y,c[1]+r*np.sin(t))); Nn.append((np.cos(t)*dy/l,-dr/l,np.sin(t)*dy/l)); U.append((t*max(r0,r1),v))
            T=[]; k=n+1
            for i in range(n): T+=[[i,i+k,i+1],[i+1,i+k,i+k+1]]
            T=np.array(T); V=np.array(V); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); bad=np.einsum('ij,ij->i',f,np.array(Nn)[T[:,0]]).sum()<0
            s.add(mat,V,Nn,U,T[:,[0,2,1]] if bad else T,K0); L+=l
    def tube(s,mat,path,r,n=8,v0=0,uv=1.):
        P=np.array(path,float); r=np.broadcast_to(np.asarray(r,float),(len(P),)); th=np.linspace(0,2*np.pi,n+1); T_=np.gradient(P,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); up=np.array([0,1.,0]) if abs(T_[0][1])<.9 else np.array([1.,0,0]); V=[];Nn=[];U=[]; L=v0
        for i in range(len(P)):
            a=np.cross(up,T_[i]); a/=np.linalg.norm(a); b=np.cross(T_[i],a); up=b
            if i: L+=np.linalg.norm(P[i]-P[i-1])
            for t in th: d=a*np.cos(t)+b*np.sin(t); V.append(P[i]+d*r[i]); Nn.append(d); U.append((t/(2*np.pi)*uv,L))
        k=n+1; T=np.array([q for i in range(len(P)-1) for j in range(n) for q in ([i*k+j,i*k+j+1,(i+1)*k+j],[i*k+j+1,(i+1)*k+j+1,(i+1)*k+j])]); V=np.array(V); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
        if np.einsum('ij,ij->i',f,np.array(Nn)[T[:,0]]).sum()<0: T=T[:,[0,2,1]]
        s.add(mat,V,Nn,U,T,K0)
    def card(s,mat,a,b,c,d,uv,two=True):
        n=np.cross(np.subtract(b,a),np.subtract(d,a)); n=n/np.linalg.norm(n); s.quad(mat,a,b,c,d,n,uv,K0)
        if two: s.quad(mat,a,b,c,d,-n,uv,K0)
M={}
def new(n): M[n]=Mo(); return M[n]
FULL=[(0,0),(1,0),(1,1),(0,1)]
def sash(o,w,h,z=0,fr='boiserie_blanche',panes=3,u=0,uw=.25,leaf=2):
    t=.055; o.quad('vitre',(-w/2,0,z+.03),(w/2,0,z+.03),(w/2,h,z+.03),(-w/2,h,z+.03),(0,0,-1),[(u,0),(u+uw,0),(u+uw,1),(u,1)],K0)
    for x in (-w/2+t/2,w/2-t/2): o.bx(fr,x,0,z,t,h,.07,'td')
    for y in (0,h-t): o.bx(fr,0,y,z,w-2*t,t if y else .1,.07)
    for i in range(1,leaf): o.bx(fr,-w/2+w*i/leaf,0,z-.01,.085,h,.075,'td')
    for i in range(1,panes): o.bx(fr,0,h*i/panes+.1*(i<panes),z+.005,w-2*t,.03,.045)
for i in range(3): sash(new(f'fenetre{i}'),1.1,2.2,0,'boiserie_blanche',3 if i<2 else 4,i*.25)
o=new('fenetre_basse'); sash(o,1.1,2.2,0,'boiserie_blanche',3,.75); [o.tube('fer',[(x,0,-.12),(x,1.75,-.12)],.011,6) for x in np.linspace(-.47,.47,8)]; [o.bx('fer',0,y,-.12,1.1,.03,.02) for y in (.08,1.4)]
o=new('fenetre_large'); sash(o,1.9,1.5,0,'alu',1,.25,.5,3)
o=new('chambranle')
for x in (-.55-.09,.55+.09): o.bx('pierre_b',x,-.02,-.03,.18,2.22,.06,'d')
o.bx('pierre_b',0,2.2,-.04,1.5,.2,.08); o.bx('pierre_b',0,2.4,-.09,1.62,.07,.18); o.bx('pierre_b',0,2.12,-.07,.2,.3,.14); o.bx('pierre_b',0,-.1,-.07,1.4,.1,.16)
o=new('gardecorps'); o.card('ferronnerie',(-.55,.06,0),(.55,.06,0),(.55,.98,0),(-.55,.98,0),[(0,0),(1,0),(1,1),(0,1)]); o.bx('fer',0,.96,0,1.14,.045,.05); o.bx('fer',0,.05,0,1.12,.02,.025)
o=new('balcon'); o.card('ferronnerie',(-.5,.05,0),(.5,.05,0),(.5,.96,0),(-.5,.96,0),FULL); o.bx('fer',0,.95,0,1.,.045,.055); o.bx('fer',0,.04,0,1.,.02,.03)
o=new('console_p'); pr=[(0,0),(.68,0),(.68,-.1),(.5,-.14),(.42,-.28),(.22,-.36),(.16,-.56),(0,-.62)]
for sx in (-.09,.09):
    V=np.array([(sx,y,-x) for x,y in pr]); t=[[0,i,i+1] for i in range(1,7)]; n=(np.sign(sx),0,0); f=np.cross(V[1]-V[0],V[2]-V[0]); o.add('pierre_b',V,np.tile(n,(8,1)),V[:,[2,1]],t if f@np.array(n)>0 else [q[::-1] for q in t],K0)
for (x0,y0),(x1,y1) in zip(pr[1:-1],pr[2:]): d=np.array([0,-(x1-x0),(y1-y0)]); d=d/np.linalg.norm(d); d=d if d[1]<0 or d[2]<0 else -d; o.quad('pierre_b',(-.09,y0,-x0),(.09,y0,-x0),(.09,y1,-x1),(-.09,y1,-x1),d,None,K0)
def volets(n,mat,shut):
    o=new(n)
    for s in (-1,1):
        x=(s*.275,s*.275) if shut else (s*(.55+.275+.03),)*2; z=-.02 if shut else -.035; a,b=x[0]-.27,x[0]+.27
        o.card(mat,(a,.02,z-.03),(b,.02,z-.03),(b,2.18,z-.03),(a,2.18,z-.03),FULL,False); o.bx(mat+'_c',x[0],.02,z,.54,2.16,.05)
        o.quad(mat,(a,.02,z-.027),(b,.02,z-.027),(b,2.18,z-.027),(a,2.18,z-.027),(0,0,-1),FULL,K0)
for i in range(3): volets(f'volets{i}',f'persienne{i}',False)
volets('volets_clos','persienne0',True)
o=new('lucarne'); W_,Hh,Dp=1.35,2.15,1.0
o.quad('zinc',(-W_/2,.1,0),(-W_/2,Hh,0),(-W_/2,Hh,Dp),(-W_/2,.1,Dp),(-1,0,0),None,K0); o.quad('zinc',(W_/2,.1,0),(W_/2,Hh,0),(W_/2,Hh,Dp),(W_/2,.1,Dp),(1,0,0),None,K0)
for x in(-.6,.6): o.bx('pierre_b',x,.05,-.02,.2,Hh-.05,.12)
o.bx('pierre_b',0,Hh-.22,-.03,W_,.22,.14); o.bx('pierre_b',0,.05,-.05,1.5,.2,.2); s=Mo(); 
o.quad('vitre',(-.5,.25,.03),(.5,.25,.03),(.5,1.93,.03),(-.5,1.93,.03),(0,0,-1),[(.5,0),(.75,0),(.75,1),(.5,1)],K0); [o.bx('boiserie_blanche',x,.25,.0,w,1.68,.06) for x,w in((-.47,.06),(.47,.06),(0,.08))]; [o.bx('boiserie_blanche',0,y,0,1.,.035,.05) for y in (.25,.8,1.35,1.9)]
for sg in(-1,1): o.quad('zinc',(0,Hh+.38,-.18),(sg*.85,Hh,-.18),(sg*.85,Hh,Dp+.3),(0,Hh+.38,Dp+.3),(sg*.38,.85,0),None,K0)
o.add('pierre_b',[(-.72,Hh,-.08),(.72,Hh,-.08),(0,Hh+.34,-.08)],[(0,0,-1)]*3,[(0,0),(1,0),(.5,.3)],[[0,2,1]],K0)
for i in range(2):
    o=new(f'cheminee{i}'); w=1.6+i*1.2; o.bx('pignon',0,-2.5,0,w,4.3,.5); o.bx('pierre_b',0,1.8,0,w+.12,.12,.62); n=4+i*3
    for j in range(n): x=(j-(n-1)/2)*(w-.3)/(n-1); h=.5+.25*(j*7%3==0); o.lathe('terrecuite',[(.13,1.9),(.1,1.9+h),(.12,1.9+h),(.12,1.97+h),(.0,1.97+h)],10,(x,0))
def door(o,mat,w,h,panels,glass=False):
    o.bx(mat,0,0,.03,w,h,.06)
    for s in (-1,1):
        for y0,y1 in panels: o.bx(mat,s*w/4,y0*h,-.02,w/2-.18,(y1-y0)*h,.05); o.bx(mat,s*w/4,y0*h+.07,-.045,w/2-.34,(y1-y0)*h-.14,.03)
    o.bx(mat,0,0,-.03,.09,h,.06); o.bx('laiton',.1,h*.42,-.07,.05,.14,.05)
for i in range(3): o=new(f'porte{i}'); door(o,f'boiserie{i}',1.2,2.6,[(.04,.3),(.34,.74)]); o.quad('vitre',(-.52,2.08,-.04),(.52,2.08,-.04),(.52,2.5,-.04),(-.52,2.5,-.04),(0,0,-1),[(.8,.3),(.95,.3),(.95,.5),(.8,.5)],K0)
o=new('portail'); door(o,'boiserie1',2.5,3.5,[(.03,.24),(.27,.62),(.65,.76)]); o.card('ferronnerie',(-1.15,2.85,-.06),(1.15,2.85,-.06),(1.15,3.4,-.06),(-1.15,3.4,-.06),[(0,0),(2,0),(2,.5),(0,.5)],False)
for i in range(4):
    o=new(f'vitrine{i}'); b=f'boiserie{i}'; u=i*.25; o.bx(b,0,0,0,2.4,.5,.12); [o.bx(b,x,.08,-.07,1.0,.34,.03) for x in(-.58,.58)]
    o.quad('boutique',(-1.16,.5,.04),(1.16,.5,.04),(1.16,2.35,.04),(-1.16,2.35,.04),(0,0,-1),[(u,0),(u+.25,0),(u+.25,.8),(u,.8)],K0); o.quad('boutique',(-1.16,2.42,.04),(1.16,2.42,.04),(1.16,2.95,.04),(-1.16,2.95,.04),(0,0,-1),[(u,.8),(u+.25,.8),(u+.25,1),(u,1)],K0)
    for x in (-1.17,1.17,0 if i%2 else .4): o.bx(b,x,.5,0,.07,2.5,.1)
    o.bx(b,0,2.33,0,2.4,.1,.11); o.bx(b,0,2.93,0,2.4,.07,.1); o.bx('alu',.46 if i%2==0 else .12,1.05,-.08,.03,.5,.04)
    o=new(f'bandeau{i}'); o.bx(b,0,0,-.06,1,.56,.14); o.bx(b,0,.56,-.1,1.,.09,.26); o.bx(b,0,-.03,-.08,1.,.05,.18)
    o=new(f'store{i}'); c=f'banne{i}'; x=.48; o.quad(c,(-x,.05,-.02),(x,.05,-.02),(x,-.62,-1.45),(-x,-.62,-1.45),(0,.9,-.4),[(0,1),(3,1),(3,.12),(0,.12)],K0); o.quad(c,(-x,.045,-.02),(x,.045,-.02),(x,-.625,-1.45),(-x,-.625,-1.45),(0,-.9,.4),[(0,1),(3,1),(3,.12),(0,.12)],K0)
    for sg in(1,-1): o.quad(c,(-x,-.62,-1.45),(x,-.62,-1.45),(x,-.84,-1.46),(-x,-.84,-1.46),(0,0,-sg),[(0,.12),(3,.12),(3,0),(0,0)],K0)
    o.bx('alu',0,-.02,.0,.98,.12,.14)
o=new('rideau'); o.quad('rideaufer',(-1.18,0,.02),(1.18,0,.02),(1.18,3,.02),(-1.18,3,.02),(0,0,-1),[(0,0),(1,0),(1,1),(0,1)],K0); o.bx('alu',0,2.75,-.06,2.4,.25,.2); [o.bx('alu',x,0,0,.08,2.8,.1) for x in(-1.18,1.18)]
# ---- street furniture
G_='fonte_verte'
o=new('potelet'); o.lathe('fonte_brune',[(.05,-.05),(.05,.06),(.038,.1),(.035,.98),(.044,1.0),(.044,1.03),(.03,1.08),(0,1.1)],12)
o=new('arceau'); o.tube('acier',[(-.5,-.05,0),(-.5,.6,0),(-.46,.72,0),(-.38,.78,0),(.38,.78,0),(.46,.72,0),(.5,.6,0),(.5,-.05,0)],.022,10)
o=new('cloture'); [o.lathe('fonte_verte',[(.011,0),(.011,.92),(0,1.0)],5,(x,0)) for x in np.linspace(-.68,.68,11)]; [o.bx(G_,0,y,0,1.5,.035,.02) for y in(.1,.82)]; o.bx(G_,-.75,0,0,.045,1.02,.045)
o=new('barreau'); o.lathe('fer_vert',[(.013,0),(.013,.98)],6)
o=new('maincourante'); o.tube('fer_vert',[(-.5,0,0),(.5,0,0)],.028,10)
o=new('lattis'); o.bx('fer_vert',0,.95,0,1,.05,.06); o.bx('fer_vert',0,.0,0,1,.05,.05); L_=1/3
for i in range(3):
    x=(i-1)*L_
    for s in(-1,1): o.tube('fer_vert',[(x-s*L_/2,.03,.012*s),(x+s*L_/2,.96,.012*s)],.012,5)
o.bx('fer_vert',-.5,0,0,.05,1,.05)
o=new('banc') # the 19th-century double bench of the boulevards
for x in(-.95,0,.95):
    for s in(-1,1): o.tube(G_,[(x,0,s*.36),(x,.2,s*.3),(x,.4,s*.16),(x,.43,s*.02)],[.03,.024,.022,.022],8); o.bx(G_,x,.40,s*.24,.045,.03,.42)
    o.tube(G_,[(x,.42,0),(x,.62,0),(x,.86,0)],.022,8)
for s in(-1,1):
    for j in range(4): o.bx('latte',0,.43,s*(.1+j*.105),2.2,.032,.088)
for j in range(2): o.bx('latte',0,.6+j*.14,0,2.2,.11,.035)
o=new('corbeille'); o.lathe('fonte_verte',[(.03,0),(.03,.98)],10,(0,.3)); o.lathe('fonte_verte',[(.27,.92),(.29,.92),(.29,.98),(.27,.98)],24)
for a in np.linspace(0,2*np.pi,16,endpoint=False): o.lathe(G_,[(.008,.22),(.008,.94)],4,(.28*np.cos(a),.28*np.sin(a)))
o.lathe('sac',[(.0,.2),(.2,.22),(.24,.5),(.265,.94),(.3,.96),(.3,.86)],20); o.bx(G_,0,.9,.29,.06,.06,.08)
o=new('candelabre'); o.lathe('gris_mat',[(.11,0),(.11,.9),(.075,1.),(.05,7)],10); o.tube('gris_mat',[(0,6.6,0),(0,7.2,-.15),(0,7.5,-.7),(0,7.55,-1.3)],[.045,.04,.035,.03],8); o.bx('gris_mat',0,7.5,-1.65,.26,.09,.75); o.bx('lampe',0,7.485,-1.7,.2,.015,.5)
o=new('mat'); o.lathe('gris_mat',[(.17,0),(.16,2),(.09,16.4),(0,16.5)],14)
for i,y in enumerate((12.5,13.6,14.7,15.6)): a=i*1.6; o.bx('gris_mat',.22*np.cos(a),y,.22*np.sin(a),.34,.42,.3); o.bx('lampe',.36*np.cos(a),y+.03,.36*np.sin(a),.1,.34,.1)
o=new('feu'); o.lathe('gris_mat',[(.055,0),(.055,3.1),(0,3.12)],10); o.bx('noir_mat',0,2.1,-.13,.3,.95,.2)
for j,c in enumerate(('feu_vert','feu_eteint','feu_eteint')): th=np.linspace(0,2*np.pi,17)[:-1]; V=[(0,2.27+j*.3,-.24)]+[(.1*np.cos(t),2.27+j*.3+.1*np.sin(t),-.24) for t in th]; o.add(c,V,[(0,0,-1)]*17,[(0,0)]*17,[[0,(i+1)%16+1,i+1] for i in range(16)],K0); o.tube('noir_mat',[(.11*np.cos(t),2.27+j*.3+.11*np.sin(t),-.3) for t in np.linspace(.2,np.pi-.2,8)],.012,4)
o.bx('noir_mat',.12,1.25,0,.2,.45,.16)
o=new('morris') # advertising column
o.lathe(G_,[(.82,0),(.82,.12),(.72,.2),(.7,.75),(.76,.8),(.76,.86),(.68,.88)],32); o.lathe('affiche',[(.68,.88),(.68,3.1)],32); o.lathe(G_,[(.68,3.1),(.8,3.14),(.86,3.22),(.86,3.3),(.95,3.34),(.95,3.42),(.78,3.46),(.76,3.62),(.72,3.75),(.6,3.98),(.4,4.2),(.18,4.36),(.1,4.42),(.1,4.55),(.15,4.62),(.1,4.72),(0,4.95)],32)
for a in np.linspace(0,2*np.pi,12,endpoint=False): o.tube(G_,[(.84*np.cos(a),3.1,.84*np.sin(a)),(.93*np.cos(a),3.2,.93*np.sin(a)),(.95*np.cos(a),3.36,.95*np.sin(a))],.02,5)
o=new('kiosque'); o.bx(G_,0,0,0,4,.2,2.4); o.bx(G_,0,.2,0,3.8,.9,2.2)
for x in(-1.85,-.6,.6,1.85):
    for z in(-1.05,1.05): o.bx(G_,x,.2,z,.1,2.5,.1)
o.quad('journaux',(-1.8,1.1,-1.02),(1.8,1.1,-1.02),(1.8,2.5,-1.02),(-1.8,2.5,-1.02),(0,0,-1),[(0,0),(2,0),(2,1),(0,1)],K0); o.quad('affiche',(-1.8,1.1,1.02),(1.8,1.1,1.02),(1.8,2.5,1.02),(-1.8,2.5,1.02),(0,0,1),[(0,0),(3,0),(3,1.4),(0,1.4)],K0)
for s in(-1,1): o.quad('affiche',(s*1.86,1.1,-1),(s*1.86,1.1,1),(s*1.86,2.5,1),(s*1.86,2.5,-1),(s,0,0),[(0,0),(2,0),(2,1.4),(0,1.4)],K0)
o.bx(G_,0,2.7,0,4.3,.22,2.7); 
for k,(a,b,c,d,n) in enumerate((((-2.1,2.92,-1.3),(2.1,2.92,-1.3),(1.1,3.6,-.2),(-1.1,3.6,-.2),(0,1,-.6)),((-2.1,2.92,1.3),(2.1,2.92,1.3),(1.1,3.6,.2),(-1.1,3.6,.2),(0,1,.6)),((-2.1,2.92,-1.3),(-2.1,2.92,1.3),(-1.1,3.6,.2),(-1.1,3.6,-.2),(-.7,1,0)),((2.1,2.92,-1.3),(2.1,2.92,1.3),(1.1,3.6,.2),(1.1,3.6,-.2),(.7,1,0)),((-1.1,3.6,-.2),(1.1,3.6,-.2),(1.1,3.6,.2),(-1.1,3.6,.2),(0,1,0)))): o.quad(G_,a,b,c,d,n,None,K0)
o=new('panneau'); o.bx('gris_mat',0,0,0,.16,.75,.12); o.bx('gris_mat',0,.75,0,1.28,1.85,.14)
for s in(-1,1): o.quad('affiche',(-.57,.82,s*.075),(.57,.82,s*.075),(.57,2.53,s*.075),(-.57,2.53,s*.075),(0,0,s),[(0,0),(1,0),(1,1.5),(0,1.5)],K0)
o=new('abribus'); [o.lathe('gris_mat',[(.04,0),(.04,2.45)],8,(x,z)) for x in(-1.9,1.9) for z in(-.6,.6)]; o.bx('gris_mat',0,2.45,-.1,4.3,.1,1.75); o.bx('gris_mat',0,.42,.4,1.9,.05,.32)
for sg in(-1,1): o.quad('verre_clair',(-1.9,.25,.6),(1.9,.25,.6),(1.9,2.3,.6),(-1.9,2.3,.6),(0,0,sg),None,K0); o.quad('affiche',(1.9+sg*.05,.4,-.55),(1.9+sg*.05,.4,.55),(1.9+sg*.05,2.2,.55),(1.9+sg*.05,2.2,-.55),(sg,0,0),[(0,0),(1,0),(1,1.5),(0,1.5)],K0)
o=new('metro'); o.lathe(G_,[(.12,0),(.12,.15),(.07,.3),(.05,3.),(.09,3.05),(.04,3.15)],12); o.lathe('globe',[(.0,3.1),(.12,3.16),(.18,3.28),(.18,3.4),(.12,3.52),(0,3.57)],16); o.bx('metro_bleu',0,2.35,0,1.0,.3,.05); [o.quad('metro_txt',(-.48,2.37,s*.027),(.48,2.37,s*.027),(.48,2.63,s*.027),(-.48,2.63,s*.027),(0,0,s),[(0,0),(1,0),(1,1),(0,1)] if s<0 else [(1,0),(0,0),(0,1),(1,1)],K0) for s in(-1,1)]
# monument: cylinder-and-drum pedestal in stone; the bronzes are added separately
o=new('monument'); o.lathe('pierre',[(5.6,0),(5.6,.9),(5.2,1.0),(5.2,2.6),(5.45,2.75),(5.45,3.),(4.3,3.05),(4.2,3.4)],48); o.lathe('pierre',[(2.9,3.3),(2.75,3.6),(2.5,3.8),(2.45,7.2),(2.6,7.35),(2.6,7.7),(2.35,7.8),(2.25,8.2),(2.1,11.4),(2.2,11.6),(2.55,11.9),(2.75,12.1),(2.75,12.5),(2.3,12.6),(2.2,13.),(1.8,13.05),(1.75,13.6),(0,13.6)],40)
for a in np.linspace(0,2*np.pi,3,endpoint=False)+.5:
    c,s_=np.cos(a),np.sin(a); o.box('pierre',(3.3*c,3.0,3.3*s_),(c,s_),1.7,2.2,1.7,K0); o.box('pierre',(3.3*c,5.2,3.3*s_),(c,s_),1.9,.2,1.9,K0)
for j in range(12):
    a=j*np.pi/6; o.box('bronze',(5.32*np.cos(a),1.35,5.32*np.sin(a)),(-np.sin(a),np.cos(a)),1.7,1.0,.14,K0)
# ---- trees: trunk and limbs grown, foliage as clusters on the outer twigs
def tree(name,H,trunk,spread,seed,bark,leaf,nl,rt):
    o=new(name); r=np.random.RandomState(seed); tips=[]
    def grow(p,d,l,rad,lv):
        n=5 if lv<2 else 4; P=[p]; q=p.copy(); dd=d.copy()
        for i in range(n): dd=dd+r.normal(0,.09 if lv else .025,3)+np.array([0,.05*(lv>0),0]); dd/=np.linalg.norm(dd); q=q+dd*l/n; P.append(q.copy())
        e=.62 if lv==0 else .45; o.tube(bark,P,np.linspace(rad,rad*e,n+1),[12,7,5,4][min(lv,3)],0,[2,1,1,1][min(lv,3)])
        if lv>=3 or rad<.018: tips.append((P[-1],dd)); tips.append((P[-2],dd)); return
        k=[7,4,3][lv]
        for i in range(k):
            t=(.72 if lv==0 else .4)+(.28 if lv==0 else .6)*(i+1)/k; j=min(int(t*n),n-1); b=P[j]+(P[j+1]-P[j])*(t*n-j); a=i*2.4+r.uniform(-.4,.4); el=[r.uniform(.45,1.05),r.uniform(.3,.8),r.uniform(.2,.9)][lv]
            u=np.cross(dd,[0,1,.1]); u/=np.linalg.norm(u); v=np.cross(dd,u); s_=(u*np.cos(a)+v*np.sin(a))*np.sin(el+.25)+dd*np.cos(el+.25); s_[1]=max(s_[1],-.05)+.1; s_/=np.linalg.norm(s_); grow(b,s_,l*[.62*spread,.6,.55][lv]*r.uniform(.75,1.15)*(H/trunk*.55 if lv==0 else 1),rad*[.42,.5,.5][lv],lv+1)
        if lv: tips.append((P[-1],dd))
    grow(np.array([0,-.1,0.]),np.array([0,1.,0]),trunk,rt,0); C=np.array([t[0] for t in tips]); top=C[:,1].max(); sc_=(H-.6)/top; c0=C.mean(0); idx=r.choice(len(tips),min(nl,len(tips)),False) if len(tips)>nl else range(len(tips)); reps=max(1,nl//len(tips)); V=[];Nn=[];U=[];T=[]
    for i in idx:
        for q in range(reps):
            p=tips[i][0]+r.normal(0,.35,3)*(q>0); s_=r.uniform(.75,1.25)*(H/15)**.35; a=r.normal(size=3); a/=np.linalg.norm(a); b=np.cross(a,r.normal(size=3)); b/=np.linalg.norm(b); a,b=a*s_*.6,b*s_*.6; k=len(V); V+=[p-a-b,p+a-b,p+a+b,p-a+b]; w=r.randint(0,2)*.5; h=r.randint(0,2)*.5; U+=[(w,h),(w+.5,h),(w+.5,h+.5),(w,h+.5)]
            nn=p-c0*np.array([1,.8,1]); nn/=np.linalg.norm(nn)+1e-6; nn[1]+=.25; nn/=np.linalg.norm(nn); Nn+=[nn]*4; T+=[[k,k+1,k+2],[k,k+2,k+3]]
    o.add(leaf,V,Nn,U,T,K0)
    for k,L in o.d.items(): L[0]=[(v*np.array([1,sc_,1])).astype(np.float32) for v in L[0]]
for i in range(3): tree(f'platane{i}',15,5.2,1.,i+3,'ecorce_platane','feuilles_platane',900,.24); tree(f'tilleul{i}',11,3.2,.8,i+13,'ecorce_tilleul','feuilles_tilleul',650,.15); tree(f'jeune{i}',6,2.4,.6,i+23,'ecorce_tilleul','feuilles_tilleul',260,.07)
if __name__=='__main__':
    O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Geo/kit.bin'); tot=0
    with open(O,'wb') as f:
        f.write(struct.pack('<i',len(M)))
        for n,o in M.items():
            b=n.encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<i',len(o.d)))
            for k,L in sorted(o.d.items()): V,Nn,U,T=map(np.concatenate,L[:4]); b=k[2].encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<ii',len(V),len(T)*3)+V.astype('<f4').tobytes()+Nn.astype('<f4').tobytes()+U.astype('<f4').tobytes()+T.astype('<i4').tobytes()); tot+=len(T)
    mats=set(k[2] for o in M.values() for k in o.d); print(len(M),tot,sorted(mats)); print({n:sum(sum(len(t) for t in L[3]) for L in o.d.values()) for n,o in M.items()})
