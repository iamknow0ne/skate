# Real skaters' movement -> Assets/Pave/Resources/moves.bytes
# Source: RoMo-SMPL (huggingface.co/datasets/RoMoDataset/RoMo-SMPL, CC BY-NC 4.0): body motion recovered from public video.
# usage: moves.py romo.pkl  (rows of the dataset, keyed by (split,row index))
import sys,pickle,struct,os,numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R3
J=np.array([[-.0018,-.2233,.0282],[.0678,-.3148,.0214],[-.0695,-.3139,.0239],[-.0043,-.1144,.0015],[.1020,-.6899,.0169],[-.1078,-.6964,.0151],[.0012,.0208,.0026],[.0884,-1.0879,-.0268],[-.0920,-1.0948,-.0273],[.0026,.0737,.0280],[.1148,-1.1437,.0925],[-.1174,-1.1430,.0961],[-.0002,.2876,-.0148],[.0815,.1955,-.0061],[-.0791,.1926,-.0106],[.0050,.3526,.0365],[.1724,.2260,-.0149],[-.1752,.2251,-.0197],[.4321,.2132,-.0424],[-.4289,.2118,-.0411],[.6813,.2222,-.0436],[-.6842,.2196,-.0467]])
P=[-1,0,0,0,1,2,3,4,5,6,7,8,9,9,9,12,13,14,16,17,18,19]
SW=[0,2,1,3,5,4,6,8,7,9,11,10,12,14,13,15,17,16,19,18,21,20]
G=9.81
def fk(x):
    go=np.array(x['smpl_global_orient'],float).reshape(-1,3); T=len(go); bp=np.array(x['smpl_body_pose'],float).reshape(T,21,3); tr=np.array(x['smpl_transl'],float).reshape(-1,3)
    W=np.zeros((T,22,3,3)); X=np.zeros((T,22,3)); W[:,0]=R3.from_rotvec(go).as_matrix(); X[:,0]=J[0]+tr
    for j in range(1,22):
        W[:,j]=W[:,P[j]]@R3.from_rotvec(bp[:,j-1]).as_matrix(); X[:,j]=X[:,P[j]]+np.einsum('tij,j->ti',W[:,P[j]],J[j]-J[P[j]])
    return X,W
Mx=np.diag([-1.,1,1])
def mirror(X,W): return (X@Mx)[:,SW],(Mx@W@Mx)[:,SW]
def smooth(X,W,s):
    X=gaussian_filter1d(X,s,axis=0,mode='nearest'); W=gaussian_filter1d(W,s,axis=0,mode='nearest'); U,_,V=np.linalg.svd(W); return X,U@V
def yawrot(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def low(X): return np.minimum(np.minimum(X[:,10,1],X[:,11,1]),np.minimum(X[:,7,1],X[:,8,1])-.055)
# name: row, kind, crouch frame, end frame, front foot (None: work it out), search window
C=dict(
 kick1=(18174,'trick',20,72,None),kick2=(52159,'trick',106,150,None),kick3=(39230,'trick',30,59,None),
 ollie1=(39225,'trick',13,59,None),ollie2=(39236,'trick',1,60,None),ollie3=(28956,'trick',0,46,None),ollie4=(31023,'trick',103,160,None),
 shuv1=(47257,'trick',112,165,None),shuv2=(17944,'trick',50,82,None),flip4=(23333,'trick',27,80,None,42,57),
 grind1=(41572,'trick',34,131,None,64,78),grind2=(34127,'trick',8,119,None,42,57),
 ride1=(15262,'ride',14,34,None),ride2=(2278,'ride',22,49,None),ride3=(33065,'ride',43,50,None),bal=(45155,'ride',10,117,None),
 push=(17891,'push',0,65,None),
 # 29 December: real heelflips and 360 flips, half turns both ways (alone and with a kickflip), two more ways to push
 heel1=(3162,'trick',334,372,None,342,356),heel2=(9519,'trick',126,154,None,134,150),
 tre1=(32279,'trick',34,59,None,44,57),tre2=(5987,'trick',2,44,None,12,23),
 half1=(39218,'spin',2,56,None,14,29),half2=(39280,'spin',116,170,None,129,140),half3=(10920,'spin',58,106,None,72,83),half4=(16114,'spin',10,62,None,27,36),half5=(37793,'spin',280,330,None,293,305),
 khalf1=(52159,'spin',108,156,None,124,137),khalf2=(6677,'spin',50,89,None,62,74),
 # a folded backside turn over tucked knees (BS flips), a front leg thrown far forward (double flips), a high tucked jump (nollies)
 bk1=(24836,'spin',2,52,None,12,27),dbl1=(22455,'trick',4,44,None,14,25),nol1=(12301,'trick',80,130,None,91,105),
 push2=(10775,'push2',24,119,'L'),push3=(6678,'push2',0,61,'L'))
# share of a half turn done, from the pop to the landing: the board waits for the shoulders, then comes round (measured on the seven clips; the same table is in SkateAir.cs)
TU=np.array([0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.]); TC=np.array([0,.012,.05,.13,.26,.42,.59,.74,.86,.95,1.])
def build(D,only=None,log=True):
    out={}
    global sense; sense={}
    for n,(row,kind,a,b,front,*fix) in C.items():
        X,W=fk(D[row]); X,W=smooth(X,W,.7 if kind=='trick' else 1.6 if kind=='ride' else .9); b=min(b,len(X)-1)
        pop=land=0; L=X[:,7]; R=X[:,8]
        lf=np.minimum(X[:,10,1],L[:,1]-.055); rf=np.minimum(X[:,11,1],R[:,1]-.055)
        if kind in('trick','spin'):
            vy=np.gradient(X[:,0,1])*30; w=np.arange(a,min(a+26 if n[:5]!='grind' else a+34,b)); c=max(w[np.argmax(vy[w])],a+3)
            g0=np.percentile(np.minimum(lf,rf)[a:c],30); k=c
            while k<b and min(lf[k],rf[k])-g0<.045: k+=1
            pop=fix[0] if fix else k-1; back='R' if rf[max(pop-1,0):pop+2].mean()<lf[max(pop-1,0):pop+2].mean() else 'L'
            f=front or ('L' if back=='R' else 'R')
            k=pop+5
            g1=np.percentile(np.minimum(lf,rf)[min(pop+8,b-3):b+1],12)
            while k<b and min(lf[k],rf[k])-g1>.05: k+=1
            land=fix[1] if fix else k
        else:
            i=np.arange(a,b+1); ax=(L-R)[i].mean(0); ax[1]=0; gaze=W[i,15][:,:,2].mean(0); f=front or ('L' if ax@gaze>0 else 'R')
        if f=='R': X,W=mirror(X,W); L=X[:,7]; R=X[:,8]
        # the board runs from the back foot to the front foot
        def axis(i): d=(L-R)[i].mean(0); return np.arctan2(d[0],d[2])
        def mid(i): return ((L+R)/2)[i].mean(0)
        T=len(X); t=np.arange(T)
        if kind in('trick','spin'):
            i0=np.arange(max(a,pop-6),pop-1); i1=np.arange(land+1,min(land+7,b+1)); i1=i1 if len(i1) else np.array([land])
            y0,y1=axis(i0),axis(i1); y1=y0+(y1-y0+np.pi)%(2*np.pi)-np.pi
            if abs(y1-y0)>1.0: y1=y0
            u=np.clip((t-pop)/max(land-pop,1),0,1); yaw=y0+(y1-y0)*u
            if kind=='spin':
                fy=np.unwrap(np.arctan2((L-R)[:,0],(L-R)[:,2])); sg=np.sign(fy[min(land+2,b)]-fy[pop-2]); yaw=y0+sg*np.pi*np.interp(u,TU,TC); sense[n]='F' if sg>0 else 'B'
            m0,m1=mid(i0),mid(i1); org=m0+(m1-m0)*u[:,None]
            gr0=np.percentile(low(X)[i0],30); gr1=np.percentile(low(X)[i1],30); org[:,1]=gr0+(gr1-gr0)*u
            dur=(land-pop)/30; tt=np.clip((t-pop)/30,0,dur); arc=.5*G*tt*(dur-tt)
        elif kind=='push2':
            d=R-L; d[:,1]=0; ii=np.arange(a,b+1); c=np.linalg.svd(d[ii]-d[ii].mean(0),full_matrices=False)[2][0]; k_=ii[np.argmax(np.linalg.norm(d[ii],axis=1))]; c=c if d[k_]@c<0 else -c
            yaw=np.full(T,np.arctan2(c[0],c[2])); org=np.stack([L[:,0],np.full(T,np.percentile(low(X)[ii],20)),L[:,2]],1)-c*.167; arc=np.zeros(T)
        elif kind=='push':
            i=np.arange(46,60); yaw=np.full(T,axis(i)); org=np.stack([L[:,0],np.full(T,np.percentile(low(X),20)),L[:,2]],1); arc=np.zeros(T)
            f0=np.array([np.sin(yaw[0]),0,np.cos(yaw[0])]); org=org-f0*.167 # his standing foot stays on the front bolts
        else:
            i=np.arange(a,b+1); yaw=np.full(T,axis(i)); org=np.repeat(mid(i)[None],T,0); org[:,1]=np.percentile(low(X)[i],30); arc=np.zeros(T)
        Q=np.stack([yawrot(-q) for q in yaw]); Y=np.einsum('tij,tkj->tki',Q,X-org[:,None]); V=Q[:,None]@W
        # to Unity's left-handed axes
        Y=Y@Mx; V=Mx@V@Mx
        rows=[]
        for k in range(a,b+1):
            q=R3.from_matrix(V[k,[0,3,6,9,12,15,13,14]]).as_quat(); r=[]
            hp=Y[k,0].copy(); hp[1]-=arc[k]; r+=list(hp); r+=list(q.reshape(-1))
            for s in (0,1): # left (front) then right (back)
                h,kn,an,to=Y[k,1+s],Y[k,4+s],Y[k,7+s],Y[k,10+s]; e=(an-h)/.777; mid_=h+(an-h)*.49; pole=kn-mid_; pole-=(an-h)*((pole@(an-h))/max((an-h)@(an-h),1e-6)); pole/=max(np.linalg.norm(pole),1e-4); td=to-an; td[1]+=.0558; r+=list(e)+list(pole)+list(td/np.linalg.norm(td))
            for s in (0,1):
                sh,el,wr=Y[k,16+s],Y[k,18+s],Y[k,20+s]; r+=list((el-sh)/np.linalg.norm(el-sh))+list((wr-el)/np.linalg.norm(wr-el))
            rows.append(r)
        A=np.array(rows,np.float32); qs=A[:,3:35].reshape(len(A),8,4)
        for k in range(1,len(A)): 
            s=np.sign((qs[k]*qs[k-1]).sum(-1)); s[s==0]=1; qs[k]*=s[:,None]
        A[:,3:35]=qs.reshape(len(A),32); out[n]=(kind,pop-a if kind in('trick','spin') else 0,land-a if kind in('trick','spin') else 0,A,Y[a:b+1])
        if log: print(f'{n:7s} row {row} front {f} frames {len(A)} pop {pop-a} ({(pop-a)/30:.2f}s) land {land-a} (air {(land-pop)/30:.2f}s) hips {A[0,1]:.2f} low {A[:,1].min():.2f} high {A[:,1].max():.2f} twist {np.degrees(yaw[min(land+1,T-1)]-yaw[a]):.0f} {sense.get(n,"")}')
    # a backside flip: a real take-off, going over in six frames into the folded turn; the arms stay mostly those of the take-off
    def splice(w,air):
        kd,pw,lw,Aw,Yw=out[w]; _,pa,la,Aa,Ya=out[air]; rows=[Aw[i] for i in range(pw)]
        for i in range(len(Aa)-pa):
            j=pw+i*(lw-pw)/(la-pa) if i<=la-pa else lw+i-(la-pa); j=min(j,len(Aw)-1); k=min(int(j),len(Aw)-2); q0=Aw[k]*(1-(j-k))+Aw[k+1]*(j-k); q1=Aa[pa+i].copy(); a0=min(1,i/6); a0=a0*a0*(3-2*a0)
            for b in range(8):
                z=slice(3+b*4,7+b*4)
                if q0[z]@q1[z]<0: q1[z]*=-1
            wt=np.full(65,float(a0)); wt[27:35]*=.3; wt[53:65]*=.3; wt[1]*=.40; rows.append(q0*(1-wt)+q1*wt)
        return (kd,pw,pw+la-pa,np.array(rows,np.float32),Ya)
    # two recordings end badly just after touching down (a squat on a box; cut three frames later): they borrow the landing of their twin
    def tail(w,src):
        kd,pw,lw,Aw,Yw=out[w]; _,ps,ls,As,Ys=out[src]; rows=[Aw[i] for i in range(lw-8)]
        for i in range(-8,len(As)-ls):
            q0=Aw[min(lw+i,len(Aw)-1)]; q1=As[ls+i].copy(); a0=min(1,max(0,(i+8)/14)); a0=a0*a0*(3-2*a0)
            for b in range(8):
                z=slice(3+b*4,7+b*4)
                if q0[z]@q1[z]<0: q1[z]*=-1
            rows.append(q0*(1-a0)+q1*a0)
        return (kd,pw,lw,np.array(rows,np.float32),Ys)
    if 'heel2' in out: out['heel2']=tail('heel2','heel1'); out['tre1']=tail('tre1','tre2')
    if 'bk1' in out: out['bk2']=splice('half5','bk1'); out['bk3']=splice('half1','bk1'); del out['bk1']
    return out
if __name__=='__main__':
    D={k[1]:v for k,v in pickle.load(open(sys.argv[1],'rb')).items()}; O=build(D)
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/Pave/Resources/moves.bytes'); os.makedirs(os.path.dirname(p),exist_ok=True)
    with open(p,'wb') as f:
        f.write(struct.pack('<i',len(O)))
        for n,(kind,pop,land,A,_) in O.items(): b=n.encode(); f.write(struct.pack('<i',len(b))+b+struct.pack('<iiii',pop,land,*A.shape)+A.astype('<f4').tobytes())
    print(os.path.getsize(p),'bytes')
