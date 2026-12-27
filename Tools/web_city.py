"""Packs the city files for the browser: 1/512 m steps, neighbouring values subtracted, bytes sorted by weight, then gzip."""
import struct,gzip,sys,os,numpy as np
D='Assets/StreamingAssets/City/'; O='Web/Assets/StreamingAssets/City/'; os.makedirs(O,exist_ok=True)
class R:
    def __init__(s,f): s.b=open(D+f,'rb').read(); s.o=0
    def I(s): v=struct.unpack_from('<i',s.b,s.o)[0]; s.o+=4; return v
    def S(s): n=s.I(); v=s.b[s.o:s.o+n]; s.o+=n; return v
    def A(s,n,t): a=np.frombuffer(s.b,t,n,s.o); s.o+=n*4; return a
def planes(v,k):  # differences, zigzag, k byte planes; the first value is kept whole in front
    v=v.astype(np.int64); d=np.diff(v,prepend=v[:1]); z=((d<<1)^(d>>63)).astype(np.uint64); assert z.size==0 or z.max()<1<<(8*k),z.max()
    return struct.pack('<i',int(v[0]) if v.size else 0)+b''.join(((z>>np.uint64(8*i))&np.uint64(255)).astype(np.uint8).tobytes() for i in range(k))
def mesh(r):
    nv,ni=r.I(),r.I(); p=r.A(nv*3,'<f4').reshape(-1,3); n=r.A(nv*3,'<f4').reshape(-1,3); u=r.A(nv*2,'<f4').reshape(-1,2); i=r.A(ni,'<i4')
    s=PS; q=np.rint(p*s).astype(np.int64); m=max(1,np.abs(u).max()) if nv else 1; us=1024. if m<4000 else 256.; w=np.rint(u*us).astype(np.int64)
    out=struct.pack('<iif',nv,ni,us)
    for c in range(3): out+=planes(q[:,c],4)
    for c in range(3): out+=np.clip(np.rint(n[:,c]*127),-127,127).astype(np.int8).tobytes()
    for c in range(2): out+=planes(w[:,c],4)
    return out+planes(i,4)
def save(f,b): z=gzip.compress(b,9,mtime=0); open(O+f+'.gz','wb').write(z); print(f,len(b)>>10,'->',len(z)>>10,'KB')
for f in ('ground','build','walls'):
    PS=512. if f!='walls' else 512.; r=R(f+'.bin'); n=r.I(); o=struct.pack('<if',n,PS)
    for _ in range(n): t=struct.pack('<ii',r.I(),r.I()); m=r.S(); o+=t+struct.pack('<i',len(m))+m+mesh(r)
    assert r.o==len(r.b); save(f+'.bin',o)
for f in ('kit','cars','board'):
    PS=16384.; r=R(f+'.bin'); n=r.I(); o=struct.pack('<if',n,PS)
    for _ in range(n):
        m=r.S(); k=r.I(); o+=struct.pack('<i',len(m))+m+struct.pack('<i',k)
        for _ in range(k): q=r.S(); o+=struct.pack('<i',len(q))+q+mesh(r)
    print(f,r.o,len(r.b)); save(f+'.bin',o)
for f in ('edges','furniture','facades'): save(f+'.bytes',open(D+f+'.bytes','rb').read())
