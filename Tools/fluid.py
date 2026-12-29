# Reads what FluidTest wrote: how hard each joint is jerked (frame to frame change of velocity, m/s2) and what the hips do around the pop.
#   python Tools/fluid.py now        python Tools/fluid.py before now
import sys,glob,numpy as np
B="pelvis spine_03 head hand_l hand_r lowerarm_l lowerarm_r calf_l calf_r foot_l foot_r".split()
def load(f):
    a=np.loadtxt(f); st=a[:,0]; o=a[:,4:7]; J=a[:,8:8+33].reshape(len(a),11,3); Q=a[:,41:57].reshape(len(a),4,4); return a,st,o,J,Q
def one(f):
    a,st,o,J,Q=load(f); n=len(a); t=np.arange(n)/60; P=J.copy()
    for k in (0,2): # take the ride along the street away
        v=np.polyfit(t,o[:,k],1)[0]; P[:,:,k]-=(o[0,k]+v*t)[:,None]
    A=np.linalg.norm(P[2:]-2*P[1:-1]+P[:-2],axis=2)*3600; pop=int(np.argmax(st==1)); land=pop+int(np.argmax(st[pop:]!=1)); w=np.where(a[:,1]>=0)[0]; w0=w[0] if len(w) else pop
    ang=[]
    for q in range(4):
        d=np.abs((Q[1:,q]*Q[:-1,q]).sum(1)).clip(0,1); ang.append(2*np.degrees(np.arccos(d))*60)
    return dict(A=A,pop=pop,land=land,w0=w0,hip=J[:,0,1]-o[:,1].min(),ang=np.array(ang),n=n)
for tr in ("ollie","kickflip","heelflip","shove"):
    for h in ("quick","held"):
        for name in sys.argv[1:]:
            R=[one(f) for f in sorted(glob.glob(f"/tmp/lab/fluid/{name}_{tr}_{h}_*.txt"))]
            if not R: continue
            def seg(lo,hi): return np.array([[r['A'][max(0,lo(r)-1):hi(r),j].max() for j in range(11)] for r in R]).mean(0)
            wi=seg(lambda r:r['w0'],lambda r:r['pop']-2); po=seg(lambda r:r['pop']-1,lambda r:r['pop']+3); ai=seg(lambda r:r['pop']+3,lambda r:r['land']-3); la=seg(lambda r:r['land']-1,lambda r:r['land']+25)
            g=lambda x:"hip %4.0f chest %4.0f head %4.0f hands %4.0f knees %4.0f feet %4.0f"%(x[0],x[1],x[2],x[3:5].max(),x[7:9].max(),x[9:].max())
            r=R[0]; dip=r['hip'][r['w0']-6]-r['hip'][r['w0']-6:r['pop']+1].min()
            print(f"{tr:9}{h:6}{name:7} swipe to pop {1000*(r['pop']-r['w0'])/60:3.0f} ms, air {1000*(r['land']-r['pop'])/60:3.0f} ms, hips sink {100*dip:4.1f} cm")
            for k,x in (("wind-up",wi),("pop",po),("air",ai),("landing",la)): print("          %-8s"%k,g(x))
