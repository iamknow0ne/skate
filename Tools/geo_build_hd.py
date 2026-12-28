# The Mac game's buildings: same footprints, storeys and walls as geo_build.py, with deep facades. Writes Geo/build_hd.bin and Geo/out/facades_hd.bytes.
# Rules followed: running balconies on the second and fifth floors, windows calmer as they rise, a stone cornice under a zinc or slate mansard, shops cut into a stone base.
from geo_plan import *; import math; B=BagHD(); ct=Counter()
SOOT=[.18,.42,.3,.62,.1,.85,.38,.5,.25,.95,.08,.55,.35,.72,.22,1]
def put(n,x,y,z,yaw=0,sx=1,sy=1,i=0): B.put(n,x,y,z,yaw,sx,sy,1+i*1e-4) # the id rides in the z scale
def sweep(mat,a,b,n,prof,z,key,caps=True):
    d=(b-a)/np.hypot(*(b-a)); L=np.hypot(*(b-a)); H=max(prof[-1][1]-prof[0][1],.01)
    for (o0,h0),(o1,h1) in zip(prof[:-1],prof[1:]):
        nn=np.array([n[0]*(h1-h0),-(o1-o0),n[1]*(h1-h0)]); l=np.linalg.norm(nn)
        if l<1e-6: continue
        q=lambda p,o,h:(p[0]+n[0]*o,z+h,p[1]+n[1]*o); w=np.hypot(o1-o0,h1-h0); u=1. if nn[1]<-.3*l else .55; B.o1=[(z+h0-B.base,u),(z+h0-B.base,u),(z+h1-B.base,u),(z+h1-B.base,u)]; B.quad(mat,q(a,o0,h0),q(b,o0,h0),q(b,o1,h1),q(a,o1,h1),nn/l,[(0,z+h0),(L,z+h0),(L,z+h0+w),(0,z+h0+w)],key)
    if caps:
        for p,s in((a,-1),(b,1)):
            t=d*s; pts=[(p[0]+n[0]*o,z+h,p[1]+n[1]*o) for o,h in prof]+[(p[0],z+prof[-1][1],p[1]),(p[0],z+prof[0][1],p[1])]; c=np.mean(pts,0); V=np.array([c]+pts); k=len(pts); Tt=[[0,i+1,(i+1)%k+1] for i in range(k)]
            if sum(np.cross(V[x[1]]-V[0],V[x[2]]-V[0]) for x in Tt)@np.array([t[0],0,t[1]])<0: Tt=[x[::-1] for x in Tt]
            B.add(mat,V,np.tile([t[0],0,t[1]],(len(V),1)),np.stack([V[:,0]*n[0]+V[:,2]*n[1],V[:,1]],1),Tt,key)
def cell(mat,P,n,uv,key,o1,oc): B.o1=o1; B.oc=[(B.tone[0]/255,B.tone[1]/255,c,B.tone[2]/255) for c in oc]; B.quad(mat,*P,n,uv,key)
def pierced(mat,a,d,n,L,z0,z1,op,key,depth=.3,rev=None):
    """Wall strip z0..z1 with openings op=[(centre,width,bottom,top)] and their reveals. The colour carries where rain runs: from the sills down."""
    q=lambda s,z,o=0:(a[0]+d[0]*s+n[0]*o,z,a[1]+d[1]*s+n[1]*o); nv=(n[0],0,n[1]); t_=lambda z:(z-z0)/(z1-z0); hh=lambda z:z-B.base
    def f(s0,s1,h0,h1,run=0):
        if s1-s0>.005 and h1-h0>.005: cell(mat,(q(s0,h0),q(s1,h0),q(s1,h1),q(s0,h1)),nv,[(s0,h0),(s1,h0),(s1,h1),(s0,h1)],key,[(hh(h0),t_(h0)),(hh(h0),t_(h0)),(hh(h1),t_(h1)),(hh(h1),t_(h1))],[0,0,run,run])
    s=0; rm=rev or mat
    for c,w,b,t in op:
        l,r=c-w/2,c+w/2; f(s,l,z0,z1); f(l,r,z0,b,1); f(l,r,t,z1); s=r
        for x,k in((l,1),(r,-1)): cell(rm,(q(x,b),q(x,b,-depth),q(x,t,-depth),q(x,t)),(d[0]*k,0,d[1]*k),[(0,b),(depth,b),(depth,t),(0,t)],key,[(hh(b),0)]*2+[(hh(t),.9)]*2,[0]*4)
        cell(rm,(q(l,t),q(r,t),q(r,t,-depth),q(l,t,-depth)),(0,-1,0),None,key,[(hh(t),1)]*4,[0]*4); cell(rm,(q(l,b),q(r,b),q(r,b,-depth),q(l,b,-depth)),(0,1,0),None,key,[(hh(b),0)]*4,[0]*4)
    f(s,L,z0,z1)
CORN=[(0,-.32),(.05,-.30),(.05,-.12),(.09,-.08),(.09,.0),(.12,.03),(.12,.18),(.46,.20),(.46,.30),(.50,.33),(.58,.42),(.58,.48),(.0,.50)]; BAND=[(0,0),(.05,.0),(.06,.03),(.06,.12),(.11,.17),(.13,.18),(.13,.23),(0,.26)]; THIN=[(0,0),(.05,.02),(.05,.10),(.075,.12),(.075,.15),(0,.17)]; PLAIN=[(0,-.05),(.10,.0),(.14,.08),(.24,.16),(.24,.22),(0,.24)]
plq=set(); taken=np.zeros(len(sc)); porte=polys(Z['porte']); pt_=STRtree(porte) if porte else None; num={}
MAT={'haussmann':'h_pierre','faubourg':'h_enduit','moderne':'h_beton'}
def tone(h):
    k=h['k']; t=int(h01(k,70)*16)+(0 if h['st']=='haussmann' else 16); return t
shops=[]
def trade(want,x,z,s): # the surveyed trade if none like it stands within 60 m, else the one whose nearest twin is farthest
    far=lambda t:min((np.hypot(q[0]-x,q[1]-z) for q in shops if q[2]==t),default=999.)
    if want>=0 and far(want)>60: return want
    c=sorted((t for t in range(16) if t!=want and not(t in(4,5,12,13,15) and h01(*s,t)<.6)),key=lambda t:(-min(far(t),60),h01(*s,t,1))); return c[0]
def sign(t,x,z,s): # 8 names a trade; none twice within 60 m
    near={q[3] for q in shops if q[2]==t and np.hypot(q[0]-x,q[1]-z)<60}; c=[v for v in range(8) if v not in near] or list(range(8)); v=c[int(h01(*s,50)*len(c))]; shops.append((x,z,t,v)); return v
hues=[]
def paint(x,z,s):
    near={q[2] for q in hues[-60:] if np.hypot(q[0]-x,q[1]-z)<14}; c=[v for v in range(16) if v not in near] or list(range(16)); v=c[int(h01(*s,51)*len(c))]; hues.append((x,z,v)); return v
def facade(h,a,b,i,hi):
    d=b-a; L=np.hypot(*d); d=d/L; n=np.array([d[1],-d[0]]); yaw=np.degrees(np.arctan2(-d[1],d[0])); st=h['st']; mt=MAT[st]; key=np.array([(a+b)[0]/2,0,(a+b)[1]/2]); z=max(g1(a+n*.5),g1(b+n*.5)); z=min(z,g1((a+b)/2+n*.5)+.25); lo=min(g1(a+n*.5),g1(b+n*.5))-.5; top=h['z']+h['he']; hz=top-z; k=h['k']
    gf=h['gf']; nf=h['nf']; fh=(hz-gf)/nf if nf else 0; q=lambda s,o=0:a+d*s+n*o; T=tone(h); work={'haussmann':0,'faubourg':2,'moderne':3}[st]; B.base=z; B.tone=(T,int(h01(k,71)*255),work); rid=lambda *u:1+T+32*int(h01(k,i,*u)*32)
    def flat(z0,z1,w=work): B.tone=(T,B.tone[1],w); B.o1=[(z0-z,0),(z0-z,0),(z1-z,1),(z1-z,1)]; B.quad(mt,(a[0],z0,a[1]),(b[0],z0,b[1]),(b[0],z1,b[1]),(a[0],z1,a[1]),(n[0],0,n[1]),[(0,z0),(L,z0),(L,z1),(0,z1)],key); B.tone=(T,B.tone[1],work)
    flat(lo,z,1 if st=='haussmann' else work); P=lambda s,o,y:(q(s,o)[0],y,q(s,o)[1])
    if L<1.9 or hz<2.6 or nf and fh<2.3:
        zz=z
        while top-zz>.01: z1=min(top,zz+(gf if zz==z else max(fh,2.6))); z1=top if top-z1<1 else z1; flat(zz,z1); zz=z1
        if st=='haussmann' and nf>2: sweep(mt,a,b,n,CORN,top-.5,key,L>.6)
        return
    bay={'haussmann':2.5,'faubourg':2.55,'moderne':3.1}[st]; nb=max(1,int(round(L/bay))); bw=L/nb; ww=min({'haussmann':1.16,'faubourg':1.06,'moderne':1.9}[st],bw*.62); cs=[bw*(j+.5) for j in range(nb)]; ct['bays']+=nb*max(1,nf); irn=int(h01(k,72)*4)
    # ---- ground floor: a stone base; each shop has its own front, colour and trade
    mid=(a+b)/2; near=np.hypot(*(sc-mid).T); js=np.argsort(near)[:6]; big=Z['plaza'].distance(Point(mid))<75 or L>9 and h01(k,i)<.22; shop=(near[js[0]]<max(6,L*.6)) or big; dr=None
    if pt_ is not None:
        for j in pt_.query(LineString([q(0,.5),q(L,.5)]).buffer(1.2)):
            s=(np.array(porte[j].centroid.coords[0])-a)@d
            if 1.8<s<L-1.8: dr=min(cs,key=lambda x:abs(x-s)); break
    op=[]
    if gf>hz-1: gf=hz
    if dr is not None: w=min(2.5,bw*.9); t=min(3.5,gf-.5); op.append((dr,w,z,z+t)); put('portail',*P(dr,-.24 if not(shop and gf>3) else -.07,z),yaw,w/2.5,t/3.5,int(h01(k,2)*14)); nm_=dr+w/2+.28
    gw=1 if st=='haussmann' else work
    if shop and gf>3:
        hs=min(3.05,gf-.85); un=[c for c in cs if dr is None or abs(c-dr)>bw*.6]; G_=[]
        for c in un:
            if G_ and abs(G_[-1][-1]-c)<bw*1.1 and len(G_[-1])<2 and h01(k,i,c)<.78: G_[-1].append(c)
            else: G_.append([c])
        for gi,g in enumerate(G_):
            c=(g[0]+g[-1])/2; w=min(g[-1]-g[0]+bw*.86,L-.3); pw=P(c,0,0); d2=np.hypot(sc[:,0]-pw[0],sc[:,1]-pw[2])+taken*99; j=int(np.argmin(d2)); got=d2[j]<13; taken[j]=taken[j] or got; lab=trade(sh[j][1] if got else -1,pw[0],pw[2],(k,i,gi)); sg=sign(lab,pw[0],pw[2],(k,i,gi)); r=h01(k,i,gi,41); pc=paint(pw[0],pw[2],(k,i,gi)); sid=pc+16*(lab%16)+256*int(h01(k,i,gi,6)*4); closed=h01(k,i,gi)<.13
            op.append((c,w,z+.0,z+hs)); y=z+.01
            if closed: put('rideau',*P(c,-.06,y),yaw,w/2.13,(hs-.01)/3.,pc+16*int(h01(k,i,gi,8)*60))
            elif len(g)>1: put(f'dev_b{int(r*2)}',*P(c,-.02,y),yaw,w/4.6,(hs-.01)/3.,sid)
            else: put(f'dev_a{int(r*3)}',*P(c,-.02,y),yaw,w/2.2,(hs-.01)/3.,sid)
            put('fascia',*P(c,0,z+hs-.02),yaw,w+.12,1,pc); W=min(w*.80,3.0); r0,r1=P(c-W/2,.083,z+hs+.10),P(c+W/2,.083,z+hs+.10); u,vv=sg/8,1-(lab+1)/16; gold=[(26,26,28),(112,24,26),(22,52,44),(28,40,78)][int(h01(k,i,gi,7)*4)] if pc in(5,9,12) else [(232,206,150),(240,238,230),(222,180,88),(240,238,230),(236,200,120),(224,120,60),(170,206,190),(246,226,120)][int(h01(k,i,gi,7)*8)]
            B.oc=[(*[c_/255 for c_ in gold],1)]*4; B.quad('h_enseigne',r0,r1,(r1[0],r1[1]+W*.1875*.78,r1[2]),(r0[0],r0[1]+W*.1875*.78,r0[2]),(n[0],0,n[1]),[(u,vv+1/16*.11),(u+1/8,vv+1/16*.11),(u+1/8,vv+1/16*.89),(u,vv+1/16*.89)],key)
            if h01(k,i,gi,9)<.42 and lab not in(12,4): put(f'store{int(h01(k,i,gi,10)*3)}',*P(c,.10,z+hs-.10),yaw,w-.1,1,(pc if h01(k,i,gi,12)<.6 else int(h01(k,i,gi,13)*14))+16*int(h01(k,i,gi,14)*32))
            if lab==4: put('drapeau0',*P(c+w/2+.02,.02,z+hs+.55),yaw,1,1,0)
            elif lab==5: put('drapeau1',*P(c+w/2+.02,.02,z+hs+.45),yaw,1,1,0)
            elif h01(k,i,gi,15)<.22: put('drapeau2',*P(c+w/2-.05,.02,z+hs+.35),yaw,1,1,pc)
        op.sort(); B.tone=(T,B.tone[1],gw); pierced(mt,a,d,n,L,z,z+gf,op,key,.10); nm_=None if dr is None else nm_
    else:
        wt=z+gf-.75; wb=z+1.05
        for c in cs:
            if dr is not None and abs(c-dr)<bw*.6: continue
            if dr is None and nb>2 and c==cs[nb//2] and L>7: op.append((c,1.25,z,z+2.75)); put('porte',*P(c,-.2,z),yaw,1.25/1.2,2.75/2.6,int(h01(k,2)*14)); nm_=c+.62+.3; dr=c; continue
            op.append((c,ww,wb,wt)); put('baie_basse',*P(c,0,wb),yaw,ww/1.1,(wt-wb)/2.2,rid(c))
            if h01(k,i,c,20)<.6: put('soupirail',*P(c,.0,z+.18),yaw)
        op.sort(); B.tone=(T,B.tone[1],gw); pierced(mt,a,d,n,L,z,z+gf,op,key,.3)
        so=sorted(o for o in op if o[2]<z+.05); s0=0.
        for o in so+[(L,0,0,0)]: # plinth, broken at the doors
            if o[0]-o[1]/2-s0>.4: sweep(mt,q(s0),q(o[0]-o[1]/2),n,[(.05,-.4),(.05,.66),(.03,.70),(0,.72)],z,key)
            s0=o[0]+o[1]/2
    B.tone=(T,B.tone[1],work)
    if dr is not None:
        kk=(k,i//4); num[kk]=num.get(kk,int(h01(k,90)*60)); v=num[kk]; u,w=(v%10)/10,1-(v//10+1)/10; r0,r1=P(min(nm_,L-.2)-.13,.025,z+2.35),P(min(nm_,L-.2)+.13,.025,z+2.35); B.quad('numeros',r0,r1,(r1[0],r1[1]+.165,r1[2]),(r0[0],r0[1]+.165,r0[2]),(n[0],0,n[1]),[(u,w),(u+.1,w),(u+.1,w+.1),(u,w+.1)],key)
    if nf==0: return
    if st!='moderne': sweep(mt,a,b,n,BAND if st=='haussmann' else THIN,z+gf-.24,key)
    # ---- storeys
    noble=st=='haussmann' and nf>=4 and L>4; orn=int(h01(k,73)*3); shut=h01(k,11)<.65; vt=int(h01(k,12)*3); wv=int(h01(k,74)*2)
    for fl in range(nf):
        zb=z+gf+fl*fh; op=[]; wb=zb+(.34 if st=='haussmann' else .5 if st=='faubourg' else .9); wt=zb+fh-(.62 if st=='haussmann' else .42); cont=noble and fl in(1,nf-1)
        if cont: wb=zb+.13
        sty=(0 if fl==1 else 1 if fl<3 else 2) if orn<2 else (1 if fl<2 else 2)
        if fl==1 and sty==0: wt-=.10
        for ci,c in enumerate(cs):
            op.append((c,ww,wb,wt)); hh=wt-wb; r=h01(k,i,fl,ci); v=2 if r<.07 else wv; pid=rid(fl,ci,1); fer=irn if fl<nf-1 else (irn+3)%4
            if st=='haussmann':
                put(f'baie{sty}_{v}',*P(c,0,wb),yaw,ww/1.1,hh/2.2,pid)
                if not cont:
                    put(f'gc{fer}',*P(c,0,wb),yaw,ww/1.1)
                    if h01(k,i,fl,ci,30)<.07: put('geranium',*P(c,-.05,wb+.02),yaw,1.05)
            elif st=='faubourg':
                put(f'baief_{v}',*P(c,0,wb),yaw,ww/1.1,hh/2.2,pid); put(f'gc{3 if irn<2 else irn}',*P(c,.03,wb),yaw,ww/1.1,.86)
                if h01(k,i,fl,ci,30)<.09: put('geranium',*P(c,-.02,wb+.02),yaw,1.)
                if shut and bw-ww>1.05: put('volets'+str(vt) if r>.12 else 'volets_clos',*P(c,0,wb),yaw,ww/1.1,hh/2.2)
            else: put('baie_large',*P(c,0,wb),yaw,ww/1.9,hh/1.5,pid)
        pierced(mt,a,d,n,L,zb,zb+fh,op,key,.36 if st!='faubourg' else .26)
        if cont:
            dp=.80 if fl==1 else .62; c=q(L/2,dp/2); sweep(mt,a,b,n,[(0,-.10),(dp-.12,-.09),(dp-.10,-.05),(dp-.03,-.03),(dp,.0),(dp,.075),(dp-.02,.10),(0,.105)],zb,key); m=max(1,round(L-.1)); fer=irn if fl==1 else 3 if irn!=3 else 1
            for j in range(m): put(f'balcon{fer}',*P(.05+(L-.1)*(j+.5)/m,dp-.07,zb+.10),yaw,(L-.1)/m)
            for s in(.06,L-.06): p=P(s,dp-.07,zb+.10); B.put(f'bout{fer}',*p,yaw,1,1,(dp-.07)/.75)
            for ci in range(nb+1): put('console' if fl==1 else 'console_s',*P(min(max(bw*ci,.2),L-.2),0,zb-.10),yaw,1,1,rid(7))
            if fl==1 and ww+.9<bw or fl==nf-1 and h01(k,75)<.6:
                for ci,c in enumerate(cs):
                    if h01(k,i,fl,ci,31)<.10: put('geranium',*P(c+.2,dp-.12,zb+.12),yaw,.9)
        elif st=='haussmann' and fl>0: sweep(mt,a,b,n,THIN,zb-.10,key)
    # rusticated strips at both ends set each house apart from its neighbours
    if st=='haussmann' and L>6 and h01(k,76)<.75:
        B.tone=(T,B.tone[1],1)
        for s in(.0,L-.62):
            c=q(s+.31,.045); B.o1=None
            for fl in range(nf):
                z0=z+gf+.03+fl*fh; z1=z+gf+(fl+1)*fh-(.12 if fl<nf-1 else .8); e=q(s,.075),q(s+.62,.075),q(s,0),q(s+.62,0)
                for A,C_,nn in((e[0],e[1],n),(e[2],e[0],-d),(e[1],e[3],d)): l=np.hypot(*(C_-A)); B.o1=[(z0-z,0),(z0-z,0),(z1-z,1),(z1-z,1)]; B.quad(mt,(A[0],z0,A[1]),(C_[0],z0,C_[1]),(C_[0],z1,C_[1]),(A[0],z1,A[1]),(nn[0],0,nn[1]),[(s,z0),(s+l,z0),(s+l,z1),(s,z1)],key)
        B.tone=(T,B.tone[1],work)
    sweep(mt,a,b,n,CORN if st=='haussmann' else PLAIN,top-(.5 if st=='haussmann' else .24),key)
    if st=='haussmann':
        m=max(1,round(L)); [put('modillon',*P(L*(j+.5)/m,.10,top-.31),yaw,L/m,1,rid(8)) for j in range(m)]
        sweep('h_zincmat',a,b,n,[(.48,.0),(.62,.02),(.66,.08),(.64,.13),(.55,.14)],top-.02,key,False)
    # rainwater pipe where two houses meet
    if L>5 and st!='moderne' and h01(k,i,77)<.8:
        s=L-.14 if h01(k,i,78)<.5 else .14; off=.06; put('dauphin',*P(s,off,z),yaw); zt=top-(.52 if st=='haussmann' else .3); put('descente',*P(s,off,z+2.),yaw,1,zt-z-2.); [put('collier',*P(s,off,z+gf+f*fh+.5),yaw) for f in range(nf)]
    if h['ms']:
        odd=h01(k,79)<.35 or bw<2.1; lv=int(h01(k,80)*2)
        for ci,c in enumerate(cs):
            if (not odd or ci%2==(nb%2==0)) or nb<3: put(f'lucarne{lv}',*P(c,-.06,top+.10),yaw,1,1.0,rid(9,ci))
    if L>5 and st!='moderne':
        p=q(1.1,.8); g=min(names,key=lambda k:k[0].distance(Point(p))) if len(names) else None; key2=(g[1],int(p[0]//45),int(p[1]//45))
        if g[0].distance(Point(p))<4 and key2 not in plq:
            plq.add(key2); ix=NM.index((g[1],g[2])); u,v=(ix%6)/6,1-(ix//6+1)/9; r0,r1=q(.75,.10),q(1.45,.10); B.quad('plaques',(r0[0],z+3.35,r0[1]),(r1[0],z+3.35,r1[1]),(r1[0],z+3.8,r1[1]),(r0[0],z+3.8,r0[1]),(n[0],0,n[1]),[(u,v),(u+1/6,v),(u+1/6,v+1/9),(u,v+1/9)],key); ct['plaques']+=1
for hi,h in enumerate(H):
    p=h['p']; top=h['z']+h['he']; fl=[]; T=tone(h); mt=MAT[h['st']]
    for r in [p.exterior,*p.interiors]:
        c=np.asarray(r.coords)[:,:2]
        for i in range(len(c)-1):
            a,b=c[i],c[i+1]; L=np.hypot(*(b-a))
            if L<.25: continue
            d=(b-a)/L; n=np.array([d[1],-d[0]]); mid=(a+b)/2; o=Point(mid+n*.45); oo=Point(mid+n*.10); nb_=[H[j] for j in Tr.query(oo) if j!=hi and H[j]['p'].contains(oo)]; street=not nb_ and (pubb.contains(o) or L<1.6 and pubb.contains(oo))
            if not (X0<mid[0]<X1 and Y0<mid[1]<Y1): continue
            if street: facade(h,a,b,i,hi); fl.append(LineString([a,b])); ct['street']+=1; continue
            z0=max((q['z']+q['he'] for q in nb_),default=g1(mid)-.4)
            if not nb_: fl.append(LineString([a,b]))
            elif L>4 and h['n']>=3 and h01(hi,i)<.8: put('cheminee'+str(2 if L>8 and h01(hi,i,1)<.5 else 1 if L>5.5 else 0),mid[0],top+(2.0 if h['ms'] else .3)+h01(hi,i,2)*.7,mid[1],np.degrees(np.arctan2(-d[1],d[0])),1,1,1+T%32); h01(hi,i,4)<.3 and put('antenne',mid[0]+d[0]*L*.3,top+(3.1 if h['ms'] else 1.3),mid[1]+d[1]*L*.3,h01(hi,i,5)*360)
            tz=top+(3.1 if h['ms'] and nb_ else 0)
            if nb_ and max(q['z']+q['he'] for q in nb_)>=top-.3: continue
            if tz-z0>.1:
                B.base=z0-3 if nb_ else z0; B.tone=(16+T%16,128,2); K_=np.array([mid[0],0,mid[1]]); B.o1=[(3,0),(3,0),(tz-z0+3,1),(tz-z0+3,1)]; B.quad('h_brique' if nb_ else 'h_enduit',(a[0],z0,a[1]),(b[0],z0,b[1]),(b[0],tz,b[1]),(a[0],tz,a[1]),(n[0],0,n[1]),[(0,z0),(L,z0),(L,tz),(0,tz)],K_)
                if not nb_ and L>2.4 and h['nf']:
                    m=int(L/2.8) or 1
                    for f in range(h['nf']):
                        zz=h['z']+h['gf']+f*h['fh']+.7
                        for j in range(m): c0=a+d*(L*(j+.5)/m)+n*.02; e=d*.5; B.o1=[(1.,1.6)]*4; B.oc=[(h01(hi,i,f,j),0,0,0)]*4; B.quad('h_verre',((c0-e)[0],zz,(c0-e)[1]),((c0+e)[0],zz,(c0+e)[1]),((c0+e)[0],zz+1.6,(c0+e)[1]),((c0-e)[0],zz+1.6,(c0-e)[1]),(n[0],0,n[1]),[(0,0),(1,0),(1,1.6),(0,1.6)],K_)
    # roof
    pi=p; key=np.array([p.centroid.x,0,p.centroid.y]); B.base=top-10; B.tone=(T,0,0)
    if h['n']==0 or not fl: B.flat('h_zinc',pi,lambda x,y:0*x+top,0,0,key); continue
    dd,hh=(.95,2.9) if h['ms'] else (3.6,1.35); ml=unary_union(fl); st_=ml.buffer(dd,cap_style='flat',join_style='mitre'); inner=pi.difference(st_); ring=pi.intersection(st_)
    for q in polys(inner): B.flat('h_zinc',q,lambda x,y:0*x+top+hh,0,0,key)
    if h['ms']: # the zinc roll where the steep slope meets the flat
        for q in polys(inner):
            r=np.asarray(shapely.geometry.polygon.orient(q,1.).exterior.coords)[:,:2]
            for a,b in zip(r[:-1],r[1:]):
                L=np.hypot(*(b-a))
                if L<.4 or p.exterior.distance(Point((a+b)/2))<.5: continue
                d=(b-a)/L; sweep('h_zincmat',a,b,np.array([d[1],-d[0]]),[(-.02,-.22),(.10,-.20),(.12,-.12),(.16,-.08),(.18,.0),(.14,.07),(.02,.10),(-.1,.08)],top+hh,key,False)
    for q in [y for u in polys(ring) for y in polys(shapely.segmentize(u,3.))]:
        if q.area<.05: continue
        v,t=tri(q)
        if len(t)==0: continue
        w=shapely.distance(shapely.points(v),ml); hgt=np.clip(w/dd,0,1)*hh; Pp=np.stack([v[:,0],top+hgt,v[:,1]],1); Q=Pp[t].reshape(-1,3); fn=np.cross(Q[1::3]-Q[0::3],Q[2::3]-Q[0::3]); neg=fn[:,1]<0; Q=Q.reshape(-1,3,3); Q[neg]=Q[neg][:,[0,2,1]]; fn[neg]*=-1; fn=fn/np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9)
        tn=np.stack([-fn[:,2],fn[:,0]],1); tl=np.linalg.norm(tn,axis=1,keepdims=True); tn=np.where(tl>.05,tn/np.maximum(tl,1e-9),[1,0]); uu=np.einsum('ijk,ik->ij',Q[:,:,[0,2]],tn); vv=(Q[:,:,1]-top)*np.hypot(1,dd/hh); mat='h_ardoise' if h['ms'] and h01(h['k'],20)<.55 else 'h_zinc'
        B.add(mat,Q.reshape(-1,3),np.repeat(fn,3,0),np.stack([uu.ravel(),vv.ravel()],1),np.arange(len(Q)*3),key)
allb=unary_union([h['p'] for h in H]); gaps=allb.buffer(.38,join_style='mitre').buffer(-.38,join_style='mitre').difference(allb); B.tone=(20,128,2)
for q in polys(gaps):
    if q.area<.03: continue
    hs=sorted((H[j]['z']+H[j]['he'] for j in Tr.query(q.buffer(.1))),reverse=True); c=np.array(q.centroid.coords[0])
    if len(hs)<2 or not (X0<c[0]<X1 and Y0<c[1]<Y1): continue
    B.base=g1(c); B.prism('h_enduit',q,g1(c)-.5,hs[1]-.05,None,np.array([c[0],0,c[1]]),0)
# cafe tables stand where geo_build.py put them: they are solid, and both games share their places
def read_inst(path):
    b=open(path,'rb').read(); o=4; D={}
    for _ in range(struct.unpack_from('<i',b)[0]): l=struct.unpack_from('<i',b,o)[0]; nm=b[o+4:o+4+l].decode(); o+=4+l; c=struct.unpack_from('<i',b,o)[0]; D[nm]=np.frombuffer(b,'<f4',c*7,o+4).reshape(-1,7); o+=4+c*28
    return D
B.inst['terrasse']=[tuple(v) for v in read_inst(O+'Geo/out/facades.bytes').get('terrasse',[])]
if __name__=='__main__':
    d=[min((np.hypot(q[0]-p[0],q[1]-p[1]) for q in shops if q[2:]==p[2:] and q is not p),default=999.) for p in shops]; e=[min((np.hypot(q[0]-p[0],q[1]-p[1]) for q in shops if q[2]==p[2] and q is not p),default=999.) for p in shops]; print('signs',len(shops),'same sign nearest',round(min(d)),'m; same trade nearest: median',round(float(np.median(e))),'m, within 60 m',round(100*np.mean(np.array(e)<60)),'%')
    print(ct,time.time()-t0); print(B.save(O+'Geo/build_hd.bin')); B.save_inst(O+'Geo/out/facades_hd.bytes'); print(sum(map(len,B.inst.values())),{k:len(v) for k,v in sorted(B.inst.items())},time.time()-t0)
