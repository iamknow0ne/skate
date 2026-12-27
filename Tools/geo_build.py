# Buildings: real footprints, storeys and heights; facades composed to the period's rules.
import sys,time,pickle; from geo_lib import *
from scipy.ndimage import map_coordinates; from collections import Counter,defaultdict
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../'); Z=pickle.load(open(O+'Geo/zones.pkl','rb')); D=np.load(O+'Geo/dem.npz'); D0=D['D0']; B=Bag(); t0=time.time()
rd=lambda x,y:map_coordinates(D0,[(np.asarray(y)-Y0)/.5,(np.asarray(x)-X0)/.5],order=1,mode='nearest'); g1=lambda c:float(rd(c[0:1],c[1:2])[0])+.14
pub=fix=Z['road'].union(Z['side']).union(Z['mix']).union(Z['green']); pubb=pub.buffer(.9); shapely.prepare(pubb)
P=[]
for f in J('volumesbatisparis'):
    g=geo(f); q=f['properties']; s=q['l_plan_h']
    if g is None: continue
    n=(int(s.split('+')[1]) if '+' in s else 0) if s else -1
    for p in polys(g.simplify(.12)):
        if p.area>6: P.append([shapely.geometry.polygon.orient(p,1.),n,q['n_sq_pf']])
ign=[(geo(f),f['properties']['hauteur']) for f in J('ign_bat') if f['properties']['hauteur']]; it=STRtree([g for g,_ in ign]); T=STRtree([p[0] for p in P]); mx=Counter()
for q in P: # no storey count in the register: take the height IGN measured
    if q[1]<0: b=max(((ign[i][0].intersection(q[0]).area,ign[i][1]) for i in it.query(q[0])),default=(0,4)); q[1]=int(min(9,max(0,round((b[1]-4.2)/3.05))))
for p,n,k in P: mx[k]=max(mx[k],n)
def style(k,n,c):
    r=h01(k); near=c[1]>210 and c[0]>60 or c[1]>330
    if n>=8: return 'moderne'
    if n<=3: return 'faubourg'
    return 'faubourg' if r<(.62 if near else .3) else 'moderne' if r>.965 else 'haussmann'
H=[]
for p,n,k in P:
    c=np.array(p.centroid.coords[0]); st=style(k,mx[k],c); gf={'haussmann':4.3,'faubourg':3.7,'moderne':3.8}[st]; fh={'haussmann':3.15,'faubourg':2.95,'moderne':2.85}[st]
    ms=st=='haussmann' and n>=4; nf=n-1 if ms else n; he=gf+fh*nf
    if n==mx[k] and n>=3:
        q=it.query(p); b=max(((ign[i][0].intersection(p).area,ign[i][1]) for i in q),default=(0,0))
        if b[0]>p.area*.4: s=np.clip(b[1]/he,.9,1.13); fh*=s; gf*=min(s,1.05); he=gf+fh*nf
    if n==0: he=3.4+h01(k,1)*.8
    H.append(dict(p=p,n=n,k=k,st=st,gf=gf,fh=fh,ms=ms,nf=nf,he=he,z=g1(c),tone=int(h01(k,7)*3)))
for h in H: h['z']=float(np.median([g1(np.array(c)) for c in h['p'].exterior.coords]))
osm=[e for e in json.load(open(R+'osm.json'))['elements'] if e.get('tags')]
LAB=['BOULANGERIE','CAFE','BRASSERIE','RESTAURANT','PHARMACIE','TABAC','COIFFEUR','LIBRAIRIE','FLEURISTE','OPTICIEN','MODE','ALIMENTATION','BANQUE','HOTEL','CAVISTE','SKATE SHOP']
MAP=dict(bakery=0,pastry=0,cafe=1,bar=1,pub=2,restaurant=3,fast_food=3,pharmacy=4,tobacco=5,hairdresser=6,beauty=6,books=7,stationery=7,florist=8,optician=9,clothes=10,shoes=10,fashion_accessories=10,supermarket=11,convenience=11,greengrocer=11,bank=12,hotel=13,wine=14,alcohol=14)
sh=[]
for e in osm:
    t=e['tags']; v=t.get('shop') or t.get('amenity') or t.get('tourism')
    if not v or not(t.get('shop') or v in MAP): continue
    c=(e['lon'],e['lat']) if 'lat' in e else ((e['bounds']['minlon']+e['bounds']['maxlon'])/2,(e['bounds']['minlat']+e['bounds']['maxlat'])/2) if 'bounds' in e else None
    if c: sh.append((np.array(m(c)),15 if t.get('sport')=='skateboard' or t.get('name')=='Nozbone' else MAP.get(v,10 if t.get('shop') else 3)))
sc=np.array([s[0] for s in sh]); print('shops',len(sh)); names=[(geo(f),f['properties']['typo_min'],f['properties']['arrdt'][0]) for f in J('denominations-emprises-voies-actuelles')]
NM=sorted({(n,a) for _,n,a in names}); json.dump(NM,open(O+'Geo/names.json','w'),ensure_ascii=False)
WM={'haussmann':['pierre_a','pierre_b','pierre_c'],'faubourg':['enduit_a','enduit_b','enduit_c'],'moderne':['beton','enduit_a','beton']}
def sweep(mat,a,b,n,prof,z,key):
    """Moulding along a wall; prof = (out, up) points from bottom to top."""
    for (o0,h0),(o1,h1) in zip(prof[:-1],prof[1:]):
        nn=np.array([n[0]*(h1-h0),-(o1-o0),n[1]*(h1-h0)]); l=np.linalg.norm(nn)
        if l<1e-6: continue
        q=lambda p,o,h:(p[0]+n[0]*o,z+h,p[1]+n[1]*o); L=np.hypot(*(b-a)); w=np.hypot(o1-o0,h1-h0)
        B.quad(mat,q(a,o0,h0),q(b,o0,h0),q(b,o1,h1),q(a,o1,h1),nn/l,[(0,z+h0),(L,z+h0),(L,z+h0+w),(0,z+h0+w)],key)
    for p,s in ((a,-1),(b,1)):
        t=(b-a)/np.hypot(*(b-a))*s; pts=[(p[0]+n[0]*o,z+h,p[1]+n[1]*o) for o,h in prof]+[(p[0],z+prof[-1][1],p[1]),(p[0],z+prof[0][1],p[1])]
        c=np.mean(pts,0); V=np.array([c]+pts); k=len(pts); Tt=[[0,i+1,(i+1)%k+1] for i in range(k)]
        if np.cross(V[1]-V[0],V[2]-V[0])@np.array([t[0],0,t[1]])<0: Tt=[x[::-1] for x in Tt]
        B.add(mat,V,np.tile([t[0],0,t[1]],(len(V),1)),V[:,[0,1]],Tt,key)
def pierced(mat,a,d,n,L,z0,z1,op,key,depth=.24,rev=None):
    """Wall strip z0..z1 with openings op=[(centre,width,bottom,top)], including the reveals."""
    q=lambda s,z,o=0:(a[0]+d[0]*s+n[0]*o,z,a[1]+d[1]*s+n[1]*o); nv=(n[0],0,n[1]); uv=lambda s0,s1,h0,h1:[(s0,h0),(s1,h0),(s1,h1),(s0,h1)]
    f=lambda s0,s1,h0,h1:B.quad(mat,q(s0,h0),q(s1,h0),q(s1,h1),q(s0,h1),nv,uv(s0,s1,h0,h1),key) if s1-s0>.005 and h1-h0>.005 else None
    s=0
    for c,w,b,t in op:
        l,r=c-w/2,c+w/2; f(s,l,z0,z1); f(l,r,z0,b); f(l,r,t,z1); s=r; rm=rev or mat
        for x,k in ((l,1),(r,-1)): B.quad(rm,q(x,b),q(x,b,-depth),q(x,t,-depth),q(x,t),(d[0]*k,0,d[1]*k),None,key)
        B.quad(rm,q(l,t),q(r,t),q(r,t,-depth),q(l,t,-depth),(0,-1,0),None,key); B.quad(rm,q(l,b),q(r,b),q(r,b,-depth),q(l,b,-depth),(0,1,0),None,key)
    f(s,L,z0,z1)
CN=[(0,0),(.08,.04),(.08,.14),(.2,.24),(.3,.27),(.42,.42),(.42,.5),(.0,.52)]; BD=[(0,0),(.07,.03),(.1,.16),(.0,.2)]
ct=Counter(); plq=set(); porte=polys(Z['porte']); pt_=STRtree(porte) if porte else None; terr=[]
def facade(h,a,b,i):
    d=b-a; L=np.hypot(*d); d=d/L; n=np.array([d[1],-d[0]]); yaw=np.degrees(np.arctan2(-d[1],d[0])); st=h['st']; mt=WM[st][h['tone']]; key=np.array([(a+b)[0]/2,0,(a+b)[1]/2]); z=max(g1(a+n*.5),g1(b+n*.5)); z=min(z,g1((a+b)/2+n*.5)+.25); lo=min(g1(a+n*.5),g1(b+n*.5))-.5; top=h['z']+h['he']; hz=top-z
    gf=h['gf']; nf=h['nf']; fh=(hz-gf)/nf if nf else 0; q=lambda s,o=0:a+d*s+n*o
    B.quad(mt,(a[0],lo,a[1]),(b[0],lo,b[1]),(b[0],z,b[1]),(a[0],z,a[1]),(n[0],0,n[1]),[(0,lo),(L,lo),(L,z),(0,z)],key)
    if L<1.9 or hz<2.6 or nf and fh<2.3:
        B.quad(mt,(a[0],z,a[1]),(b[0],z,b[1]),(b[0],top,b[1]),(a[0],top,a[1]),(n[0],0,n[1]),[(0,z),(L,z),(L,top),(0,top)],key); 
        if st=='haussmann' and nf>2: sweep(mt,a,b,n,CN,top-.5,key)
        return
    bay={'haussmann':2.5,'faubourg':2.55,'moderne':3.1}[st]; nb=max(1,int(round(L/bay))); bw=L/nb; ww=min({'haussmann':1.16,'faubourg':1.06,'moderne':1.9}[st],bw*.62); cs=[bw*(j+.5) for j in range(nb)]; ct['bays']+=nb*max(1,nf)
    # ground floor
    mid=(a+b)/2; near=np.hypot(*(sc-mid).T); js=np.argsort(near)[:1]; big=Z['plaza'].distance(Point(mid))<75 or L>9 and h01(h['k'],i)<.22; shop=(near[js[0]]<max(6,L*.6)) or big; door=None
    if pt_ is not None:
        for k in pt_.query(LineString([q(0,.5),q(L,.5)]).buffer(1.2)):
            s=(np.array(porte[k].centroid.coords[0])-a)@d
            if 1.8<s<L-1.8: door=min(cs,key=lambda x:abs(x-s)); break
    op=[]
    if gf>hz-1: gf=hz
    if door is not None: w=min(2.5,bw*.9); t=min(3.5,gf-.5); op.append((door,w,z,z+t)); B.put('portail',*[(lambda p:(p[0],z,p[1]))(q(door,-.24))][0],yaw,w/2.5,t/3.5)
    if shop and gf>3:
        lab=sh[js[0]][1] if near[js[0]]<12 else int(h01(h['k'],i,3)*15); hs=min(3.05,gf-.85); un=[c for c in cs if door is None or abs(c-door)>bw*.6]; G_=[]
        for c in un:
            if G_ and abs(G_[-1][-1]-c)<bw*1.1 and len(G_[-1])<2: G_[-1].append(c)
            else: G_.append([c])
        for gi,g in enumerate(G_):
            c=(g[0]+g[-1])/2; w=g[-1]-g[0]+bw*.84; op.append((c,w,z+.02,z+hs)); p=q(c,-.24); v='vitrine'+str(int(h01(h['k'],i,5)*4)) if h01(h['k'],i,gi)>.1 else 'rideau'; B.put(v,p[0],z+.02,p[1],yaw,w/2.4,(hs-.02)/3.)
        for gi,g in enumerate(G_):
            c=(g[0]+g[-1])/2; w=g[-1]-g[0]+bw*.9; p=q(c,.02); lb=lab if gi==0 else -1; col=int(h01(h['k'],i,5)*4); B.put('bandeau'+str(col),p[0],z+hs+.03,p[1],yaw,w,1,1)
            if lb>=0: k=lb%4; u,vv=k/4,1-(lb//4+1)/4; W=min(w*.8,2.6); r0,r1=q(c-W/2,.145),q(c+W/2,.145); zz=z+hs+.03; B.quad('enseigne',(r0[0],zz+.07,r0[1]),(r1[0],zz+.07,r1[1]),(r1[0],zz+.07+W*.16,r1[1]),(r0[0],zz+.07+W*.16,r0[1]),(n[0],0,n[1]),[(u,vv),(u+.25,vv),(u+.25,vv+.25),(u,vv+.25)],key)
            if h01(h['k'],i,gi,9)<.45 and lb!=12: p=q(c,.12); B.put('store'+str(int(h01(h['k'],i,8)*4)),p[0],z+hs-.02,p[1],yaw,w)
            if lb in(1,2,3) and L>4: terr.append((c,a,d,n,z,w,h['k']))
        op.sort(); pierced('boiserie'+str(int(h01(h['k'],i,5)*4)),a,d,n,L,z,z+gf,op,key,.24); 
    else:
        wt=z+gf-.75; wb=z+1.05
        for c in cs:
            if door is not None and abs(c-door)<bw*.6: continue
            if door is None and nb>2 and c==cs[nb//2] and L>7: op.append((c,1.25,z,z+2.75)); p=q(c,-.24); B.put('porte'+str(int(h01(h['k'],2)*3)),p[0],z,p[1],yaw,1.25/1.2,2.75/2.6); continue
            op.append((c,ww,wb,wt)); p=q(c,-.2); B.put('fenetre_basse',p[0],wb,p[1],yaw,ww/1.1,(wt-wb)/2.2)
        op.sort(); pierced(mt,a,d,n,L,z,z+gf,op,key)
    if nf==0: return
    if st!='moderne': sweep(mt,a,b,n,BD,z+gf-.2,key)
    for fl in range(nf):
        zb=z+gf+fl*fh; op=[]; wb=zb+(.34 if st=='haussmann' else .12 if st=='moderne' and 0 else .5 if st=='faubourg' else .9); wt=zb+fh-(.52 if st=='haussmann' else .42); cont=st=='haussmann' and nf>=4 and (fl==1 or fl==nf-1) and L>4
        if cont: wb=zb+.12
        for ci,c in enumerate(cs):
            op.append((c,ww,wb,wt)); p=q(c,-.2); hh=(wt-wb); r=h01(h['k'],i,fl,ci)
            if st=='haussmann':
                B.put('fenetre'+str(int(r*3)),p[0],wb,p[1],yaw,ww/1.1,hh/2.2); p=q(c,0); B.put('chambranle',p[0],wb,p[1],yaw,ww/1.1,hh/2.2)
                if not cont: p=q(c,.05); B.put('gardecorps',p[0],wb,p[1],yaw,ww/1.1)
            elif st=='faubourg':
                B.put('fenetre'+str(int(r*3)),p[0],wb,p[1],yaw,ww/1.1,hh/2.2); p=q(c,0); B.put('gardecorps',*[(q(c,.03)[0],wb,q(c,.03)[1])][0],yaw,ww/1.1,.86)
                if h01(h['k'],11)<.65 and bw-ww>1.05: B.put('volets'+str(int(h01(h['k'],12)*3)) if r>.08 else 'volets_clos',p[0],wb,p[1],yaw,ww/1.1,hh/2.2)
            else: B.put('fenetre_large',p[0],wb,p[1],yaw,ww/1.9,hh/1.5)
        pierced(mt,a,d,n,L,zb,zb+fh,op,key)
        if cont:
            dp=.78 if fl==1 else .6; c=q(L/2,dp/2); B.box(mt,(c[0],zb-.06,c[1]),d,L,.16,dp,key); k=max(1,round(L)); 
            for j in range(k): p=q(L*(j+.5)/k,dp-.05); B.put('balcon',p[0],zb+.1,p[1],yaw,L/k)
            for ci in range(nb+1): p=q(min(max(bw*ci,.15),L-.15),0); B.put('console_p',p[0],zb-.06,p[1],yaw,1,1,dp/.78)
        elif st=='haussmann' and fl>0: sweep(mt,a,b,n,[(0,0),(.05,.02),(.05,.1),(0,.12)],zb-.05,key)
    sweep(mt,a,b,n,CN if st=='haussmann' else [(0,0),(.12,.05),(.22,.2),(0,.22)],top-(.5 if st=='haussmann' else .2),key)
    if h['ms']:
        for ci,c in enumerate(cs):
            if ci%2==(nb%2==0) or nb<3: p=q(c,-.1); B.put('lucarne',p[0],top+.12,p[1],yaw)
    if L>5 and st!='moderne':
        for s in (1.1,):
            p=q(s,.8); g=min(names,key=lambda k:k[0].distance(Point(p))) if len(names) else None; key2=(g[1],int(p[0]//45),int(p[1]//45))
            if g[0].distance(Point(p))<4 and key2 not in plq:
                plq.add(key2); ix=NM.index((g[1],g[2])); u,v=(ix%6)/6,1-(ix//6+1)/9; r0,r1=q(s-.35,.03),q(s+.35,.03); B.quad('plaques',(r0[0],z+2.75,r0[1]),(r1[0],z+2.75,r1[1]),(r1[0],z+3.2,r1[1]),(r0[0],z+3.2,r0[1]),(n[0],0,n[1]),[(u,v),(u+1/6,v),(u+1/6,v+1/9),(u,v+1/9)],key); ct['plaques']+=1
for hi,h in enumerate(H):
    p=h['p']; top=h['z']+h['he']; fl=[]; mt=WM[h['st']][h['tone']]
    for r in [p.exterior,*p.interiors]:
        c=np.asarray(r.coords)[:,:2]
        for i in range(len(c)-1):
            a,b=c[i],c[i+1]; L=np.hypot(*(b-a))
            if L<.25: continue
            d=(b-a)/L; n=np.array([d[1],-d[0]]); mid=(a+b)/2; o=Point(mid+n*.45); oo=Point(mid+n*.10); nb_=[H[j] for j in T.query(oo) if j!=hi and H[j]['p'].contains(oo)]; street=not nb_ and (pubb.contains(o) or L<1.6 and pubb.contains(oo))
            if not (X0<mid[0]<X1 and Y0<mid[1]<Y1): continue
            if street: facade(h,a,b,i); fl.append(LineString([a,b])); ct['street']+=1; continue
            z0=max((k['z']+k['he'] for k in nb_),default=g1(mid)-.4)
            if not nb_: fl.append(LineString([a,b]))
            else: 
                if L>6 and h['n']>=4 and h01(hi,i)<.7: B.put('cheminee'+str(int(h01(hi,i,1)*2)),mid[0],top+(2.2 if h['ms'] else .3),mid[1],np.degrees(np.arctan2(-d[1],d[0])))
            tz=top+(3.1 if h['ms'] and nb_ else 0)
            if nb_ and max(k['z']+k['he'] for k in nb_)>=top-.3: continue
            if tz-z0>.1:
                B.quad('pignon' if nb_ else 'enduit_b',(a[0],z0,a[1]),(b[0],z0,b[1]),(b[0],tz,b[1]),(a[0],tz,a[1]),(n[0],0,n[1]),[(0,z0),(L,z0),(L,tz),(0,tz)],np.array([mid[0],0,mid[1]]))
                if not nb_ and L>2.4 and h['nf']:
                    k=int(L/2.8) or 1
                    for f in range(h['nf']):
                        zz=h['z']+h['gf']+f*h['fh']+.7
                        for j in range(k): c0=a+d*(L*(j+.5)/k)+n*.02; u=int(h01(hi,i,f,j)*4)/4; e=d*.5; B.quad('vitre',(*(c0-e)[:1],zz,(c0-e)[1]),((c0+e)[0],zz,(c0+e)[1]),((c0+e)[0],zz+1.6,(c0+e)[1]),((c0-e)[0],zz+1.6,(c0-e)[1]),(n[0],0,n[1]),[(u,0),(u+.25,0),(u+.25,1),(u,1)],np.array([mid[0],0,mid[1]]))
    # roof
    pi=p; key=np.array([p.centroid.x,0,p.centroid.y])
    if h['n']==0 or not fl: B.flat('zinc',pi,lambda x,y:0*x+top,0,0,key); continue
    dd,hh=(.95,2.9) if h['ms'] else (3.6,1.35); ml=unary_union(fl); st_=ml.buffer(dd,cap_style='flat',join_style='mitre'); inner=pi.difference(st_); ring=pi.intersection(st_)
    for q in polys(inner): B.flat('zinc',q,lambda x,y:0*x+top+hh,0,0,key)
    for q in [y for k in polys(ring) for y in polys(shapely.segmentize(k,3.))]:
        if q.area<.05: continue
        v,t=tri(q)
        if len(t)==0: continue
        w=shapely.distance(shapely.points(v),ml); hgt=np.clip(w/dd,0,1)*hh; Pp=np.stack([v[:,0],top+hgt,v[:,1]],1); Q=Pp[t].reshape(-1,3); fn=np.cross(Q[1::3]-Q[0::3],Q[2::3]-Q[0::3]); neg=fn[:,1]<0; Q=Q.reshape(-1,3,3); Q[neg]=Q[neg][:,[0,2,1]]; fn[neg]*=-1; ln=np.linalg.norm(fn,axis=1,keepdims=True); fn=fn/np.maximum(ln,1e-9)
        tn=np.stack([-fn[:,2],fn[:,0]],1); tl=np.linalg.norm(tn,axis=1,keepdims=True); tn=np.where(tl>.05,tn/np.maximum(tl,1e-9),[1,0]); uu=np.einsum('ijk,ik->ij',Q[:,:,[0,2]],tn); vv=(Q[:,:,1]-top)*np.hypot(1,dd/hh); mat='ardoise' if h['ms'] and h01(h['k'],20)<.55 else 'zinc'
        B.add(mat,Q.reshape(-1,3),np.repeat(fn,3,0),np.stack([uu.ravel(),vv.ravel()],1),np.arange(len(Q)*3),key)
# hairline gaps between neighbours, closed with plain render
allb=unary_union([h['p'] for h in H]); gaps=allb.buffer(.38,join_style='mitre').buffer(-.38,join_style='mitre').difference(allb); ng=0
for q in polys(gaps):
    if q.area<.03: continue
    hs=sorted((H[j]['z']+H[j]['he'] for j in T.query(q.buffer(.1))),reverse=True); c=np.array(q.centroid.coords[0])
    if len(hs)<2 or not (X0<c[0]<X1 and Y0<c[1]<Y1): continue
    B.prism('enduit_b',q,g1(c)-.5,hs[1]-.05,None,np.array([c[0],0,c[1]]),0); ng+=1
print('gaps',ng)
# cafe terraces
sd=Z['side'].buffer(-.9); shapely.prepare(sd)
for c,a,d,n,z,w,k in terr:
    for j in range(max(1,int(w/1.9))):
        for r in range(2):
            p=a+d*(c-w/2+1.+j*1.9)+n*(1.25+r*1.7)
            if sd.contains(Point(p)) and Z['road'].distance(Point(p))>2.2: B.put('terrasse',p[0],g1(p),p[1],np.degrees(np.arctan2(-d[1],d[0]))+(h01(*p)-.5)*50); ct['terrasse']+=1
print(ct,time.time()-t0); print(B.save(O+'Geo/build.bin')); B.save_inst(O+'Geo/out/facades.bytes'); print({k:len(v) for k,v in B.inst.items()},time.time()-t0)
# wall collision, one light strip per outer wall
C=Bag()
for h in H:
    c=np.asarray(h['p'].exterior.coords)[:,:2]
    for a,b in zip(c[:-1],c[1:]):
        L=np.hypot(*(b-a)); 
        if L<.05: continue
        d=(b-a)/L; n=np.array([d[1],-d[0]]); mid=(a+b)/2+n*.45
        if pubb.contains(Point(mid)): z=g1((a+b)/2); C.quad('mur',(a[0],z-1.5,a[1]),(b[0],z-1.5,b[1]),(b[0],z+12,b[1]),(a[0],z+12,a[1]),(n[0],0,n[1]))
print(C.save(O+'Geo/walls.bin'))
