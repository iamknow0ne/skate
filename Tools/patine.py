# Age: a 14 m layer of grime, gum and drips for the paving, waxed ledge edges, and the marks skating leaves. Also a coursed limestone for the ledges.
import numpy as np,os,sys,math
from PIL import Image
from scipy.ndimage import gaussian_filter as gf,zoom
Image.MAX_IMAGE_PIXELS=None
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/Pave/Art/Gen/')
def noise(h,w,ks,seed=0):
    r=np.random.RandomState(seed); o=np.zeros((h,w),np.float32); a=1.
    for k in ks: q=gf(r.normal(size=(h,w)).astype(np.float32),k,mode='wrap'); o+=q/q.std()*a; a*=.62
    return o/o.std()
up=lambda a,n:zoom(np.pad(a,((0,1),(0,1)),mode='wrap'),n/a.shape[0],order=1)[:n,:n]
sst=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
sv=lambda n,a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(G+n+'.png')
N=4096; M=14.; px=N/M; rs=np.random.RandomState(5)
big=up(noise(1024,1024,[190,70,26],1),N); mid=up(noise(1024,1024,[34,11,4],2),N); fine=noise(N,N,[1.3,3.5],3)
L=big*.055+mid*.045+fine*.012; S=-big*.03-mid*.02
# old water: tide lines where puddles dry
pud=up(noise(1024,1024,[60,24],4),N); lev=pud+mid*.10; wet=sst(1.05,1.35,lev); ring=np.exp(-((lev-1.12)/.045)**2); L+=-wet*.075-ring*.06; S+=wet*.10
# chewing gum: flattened dark discs, a few still pale
Y,X=np.mgrid[-14:15,-14:15]
for i in range(1500):
    x,y=rs.randint(0,N,2); 
    if rs.rand()>np.clip(.55+big[y,x]*.35,.1,1): continue
    r=rs.uniform(.010,.023)*px; e=rs.uniform(.75,1.3); a=rs.rand()*3.14; u=(X*math.cos(a)+Y*math.sin(a))*e; v=(-X*math.sin(a)+Y*math.cos(a))/e; w=1/(1+np.exp((np.sqrt(u*u+v*v)-r*(1+.05*np.sin(3*np.arctan2(v,u)+i)))*2.2)); k=rs.uniform(.16,.34)*(1 if rs.rand()<.86 else -.7); ii=(y+Y)%N; jj=(x+X)%N; L[ii,jj]=L[ii,jj]*(1-w*.6)-w*k; S[ii,jj]+=w*.10
# drips and spills
for i in range(70):
    x,y=rs.randint(0,N,2); n=rs.randint(4,26); 
    for j in range(n):
        q=rs.normal(size=2)*rs.uniform(.05,.35)*px; r=max(1.,abs(rs.normal(.006,.006))*px); yy=int(y+q[1])%N; xx=int(x+q[0])%N; w=1/(1+np.exp((np.hypot(X,Y)-r)*2)); ii=(yy+Y)%N; jj=(xx+X)%N; L[ii,jj]-=w*.13
# scuffs, heel drags
for i in range(420):
    x,y=rs.uniform(0,N,2); a=rs.uniform(0,6.28); l=rs.uniform(.04,.28)*px; c=rs.uniform(-.006,.006); t=np.linspace(0,1,int(l)); xx=(x+np.cos(a+c*t*l)*t*l).astype(int)%N; yy=(y+np.sin(a+c*t*l)*t*l).astype(int)%N; f=np.sin(t*3.14)*rs.uniform(.05,.14); L[yy,xx]-=f; L[(yy+1)%N,xx]-=f*.6
sv('patine_det_m',np.dstack([.5+L*.95,np.full((N,N),.5),.5+S,np.full((N,N),.5)]))
# limestone ledges: sawn blocks, 1.3 m long, with shell pits and a slightly different tone each
n=2048; a=np.asarray(Image.open(G+'pierre_d.png' if not os.path.exists(G+'src_pierre_d.png') else G+'src_pierre_d.png').convert('RGB'),np.float32)/255
if not os.path.exists(G+'src_pierre_d.png'): Image.open(G+'pierre_d.png').save(G+'src_pierre_d.png')
b1=noise(n,n,[180,60,20],6); b2=noise(n,n,[7,2.5],7); pit=gf((np.random.RandomState(8).rand(n,n)>.99965).astype(np.float32),1.1); pit=np.clip(pit/pit.max()*2.2,0,1); X=np.mgrid[0:n,0:n][1]/n; j=np.minimum((X*2)%1,1-(X*2)%1)/2*2.6; jt=sst(.0045,.0015,j); tone=np.where((X*2)%2<1,.018,-.018); ch=noise(n,n,[3,9],9); chip=sst(.018,.004,j+np.clip(ch,-1,1)*.004)*(1-jt)
c=a.mean((0,1)); L=(1+b1*.020+b2*.020+tone-pit*.30+chip*.05)[...,None]*c*(1-jt[...,None]*.62); L=L*np.array([1,1,1])+b1[...,None]*np.array([.004,.001,-.003]); sv('pierre_d',L)
h=b2*.7-pit*7-jt*10-chip*2; dx=(np.roll(h,1,1)-np.roll(h,-1,1))*.55; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.55; l=np.sqrt(dx*dx+dy*dy+1); Image.fromarray(((np.dstack([dx/l,dy/l,1/l])*.5+.5)*255).astype(np.uint8)).save(G+'pierre_n.jpg',quality=94); sv('pierre_m',np.dstack([0*L[...,0],1-pit*.5-jt*.6,0*pit+1,np.clip(.34+b1*.03-pit*.1,0,1)]))
# everything underfoot listens to the grime layer (mask blue = detail)
for nme in('dalle','gradin','granit','asphalt','trottoir','beton'):
    p=G+nme+'_m.png'; m=Image.open(p).convert('RGBA'); r,g,b,al=m.split(); Image.merge('RGBA',(r,g,Image.new('L',m.size,255),al)).save(p,compress_level=1)
# waxed edge, 1.6 m long: three rows (light, used, hammered). Across: top face, corner, front face
w,h=2048,256; rows=[]
for k,am in enumerate((.45,.8,1.15)):
    st=gf(np.random.RandomState(20+k).normal(size=(h,w)).astype(np.float32),(1.1,70),mode='wrap'); st/=st.std(); cl=noise(h,w,[60,18],30+k); v=(np.arange(h)[:,None]+.5)/h; dc=np.abs(v-.5)*2; body=np.exp(-(dc/(.34+.10*k))**2)*np.clip(.62+.30*st+.32*cl,0,1.4)*am; chips=np.clip(noise(h,w,[5,2],40+k)-1.25+.35*k,0,1)*np.exp(-(dc/.16)**2); wax=np.clip(body,0,1)*.80; wax[:3]=0; wax[-3:]=0; pale=np.clip(chips*2.2,0,1); al=np.clip(np.maximum(wax,pale*.85),0,1); col=(.085+.05*np.clip(st,-1,2)*.4)[...,None]*np.array([1.,.96,.90]); col=col*(1-pale[...,None])+np.array([.70,.67,.61])*pale[...,None]; rows.append(np.dstack([col,al]))
sv('usure_d',np.concatenate(rows[::-1],0))
# marks he leaves: 0 grind on stone, 1 wheels sliding, 2 tail on the ground
rows=[]
for k in range(3):
    st=gf(np.random.RandomState(50+k).normal(size=(h,w)).astype(np.float32),(1.0 if k!=1 else 2.6,90 if k!=1 else 160),mode='wrap'); st/=st.std(); v=(np.arange(h)[:,None]+.5)/h; e=sst(0,.18,v)*sst(1,.82,v); cl=noise(h,w,[40,10],60+k); al=np.clip((.30+.34*st+.18*cl),0,1)*e*(.75,.42,.7)[k]; c=(.10,.16,.52)[k]; rows.append(np.dstack([np.full((h,w),c),np.full((h,w),c*.97),np.full((h,w),c*.92),al]))
sv('trace_d',np.concatenate(rows[::-1],0)); 
q=256; Y,X=np.mgrid[0:q,0:q]/q-.5; r=np.hypot(X,Y)*2; al=np.clip(1-r,0,1)**1.6*np.clip(.75+.28*noise(q,q,[30,12,5],70),0,1.3); sv('poussiere_d',np.dstack([np.ones((q,q,3)),al])); print('patine done')
