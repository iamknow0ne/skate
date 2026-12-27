# Draws the textures the city needs, and repacks scanned ones for HDRP (metal, AO, -, smoothness).
import numpy as np,os,json,math,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/Pave/Art/'); G=A+'Gen/'; os.makedirs(G,exist_ok=True); rs=np.random.RandomState(4)
def noise(n,s,seed=0,w=True):
    r=np.random.RandomState(seed); o=np.zeros((n,n)); a=1.
    for k in s: q=gf(r.normal(size=(n,n)),k,mode='wrap'); o+=q/q.std()*a; a*=.6
    return o/o.std()
def save(n,rgb,h=None,rough=None,metal=0,ao=None,alpha=None,nk=2.):
    rgb=np.clip(rgb,0,1); im=rgb if alpha is None else np.dstack([rgb,alpha]); Image.fromarray((im*255+.5).astype(np.uint8)).save(G+n+'_d.png'); H,W=rgb.shape[:2]
    if h is not None:
        dx=(np.roll(h,1,1)-np.roll(h,-1,1))*nk; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*nk; l=np.sqrt(dx*dx+dy*dy+1); Image.fromarray(((np.dstack([dx/l,dy/l,1/l])*.5+.5)*255).astype(np.uint8)).save(G+n+'_n.png')
    if rough is not None:
        f=lambda v:np.broadcast_to(np.asarray(v,float),(H,W)); Image.fromarray((np.clip(np.dstack([f(metal),f(1 if ao is None else ao),f(0),1-f(rough)]),0,1)*255).astype(np.uint8)).save(G+n+'_m.png')
def F(n,s,i=0):
    for p in ('/System/Library/Fonts/Supplemental/','/System/Library/Fonts/'):
        if os.path.exists(p+n): return ImageFont.truetype(p+n,s,index=i)
C=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
for p in glob.glob(A+'Tex/*_m.jpg'):
    o=p.replace('_m.jpg','_k.png')
    if not os.path.exists(o): a=np.asarray(Image.open(p).convert('RGB')).copy(); Image.fromarray(np.dstack([a[...,2],a[...,0],a[...,0]*0,255-a[...,1]])).save(o,compress_level=1)
n=1024; Y,X=np.mgrid[0:n,0:n]/n
# zinc with standing seams every 65 cm, 1.3 m tile
z=noise(n,[60,20,5],1); st=gf(np.random.RandomState(2).normal(size=(n,n)),(80,2),mode='wrap'); st/=st.std(); seam=np.minimum(np.abs((X*2)%1-.5),.5); s=np.clip(1-seam/.02,0,1); h=s**.5*8+z*.1; b=.40+z*.022+st*.016-(seam<.045)*.05; cross=(np.abs(((Y+np.floor(X*2)*.5)%1)-.5)<.004); b=b-cross*.1; save('zinc',b[...,None]*np.array([.95,1.,1.07]),h-cross*2,.48+z*.05,.75,nk=.5)
# slate courses
sl=np.zeros((n,n)); hh=np.zeros((n,n)); ny,nx=10,6
row=np.floor(Y*ny).astype(int); c=np.floor(X*nx+(row%2)*.5).astype(int)%nx; tone=rs.uniform(-.05,.05,(ny,nx))[row,c]; fy=(Y*ny)%1; fx=(X*nx+(row%2)*.5)%1; gap=(np.minimum(fx,1-fx)<.018)|(fy>.965); hh=fy*4+rs.uniform(-1,1,(ny,nx))[row,c]*.6; b=.17+tone+noise(n,[12,3],3)*.012; save('ardoise',np.where(gap,.05,b)[...,None]*np.array([.95,1,1.12]),np.where(gap,-2,hh),.55+tone,0,nk=1.2)
# wrought iron: scrolls between bars, 1 m by 1 m
q=2048; im=Image.new('L',(q,q),0); d=ImageDraw.Draw(im); L=lambda P,w:(d.line([(x*q,(1-y)*q) for x,y in P],fill=255,width=int(w*q),joint='curve'),[d.ellipse([x*q-w*q/2,(1-y)*q-w*q/2,x*q+w*q/2,(1-y)*q+w*q/2],fill=255) for x,y in P])
def spiral(cx,cy,r,a0,turn,sg,w=.014): L([(cx+r*(1-.78*t)*math.cos(a0+sg*t*turn),cy+r*(1-.78*t)*math.sin(a0+sg*t*turn)) for t in np.linspace(0,1,46)],w)
for x in np.arange(0,1.01,.25): L([(x,0),(x,1)],.017)
for y in(.03,.14,.84,.97): L([(0,y),(1,y)],.018)
for i in range(4):
    cx=.125+i*.25
    for sg in(-1,1): spiral(cx+sg*.052,.64,.055,math.pi/2+(0 if sg<0 else 0),4.9,-sg); spiral(cx+sg*.052,.335,.055,-math.pi/2,4.9,sg); L([(cx+sg*.052+sg*0,.695),(cx+sg*.012,.6),(cx,.49),(cx+sg*.012,.38),(cx+sg*.052,.28)],.013)
    d.ellipse([(cx-.022)*q,(1-.512)*q,(cx+.022)*q,(1-.468)*q],fill=255); d.ellipse([(cx-.05)*q,.035*q,(cx+.05)*q,.155*q],outline=255,width=int(.013*q)); d.ellipse([(cx-.05)*q,.865*q,(cx+.05)*q,.965*q],outline=255,width=int(.013*q))
a=np.asarray(im.resize((n,n),Image.LANCZOS))/255.; dd=edt(a>.5); save('ferronnerie',np.full((n,n,3),.022)+noise(n,[8,2],4)[...,None]*.003,np.minimum(dd,7)*.6,.5,.3,alpha=a,nk=1)
# window atlas: 4 columns, room behind glass with curtains, blinds, lamp glow
w=np.zeros((n,n,3)); wr=np.full((n,n),.06)
for k in range(4):
    sx=slice(k*256,(k+1)*256); x=np.linspace(0,1,256)[None,:]; y=np.linspace(0,1,n)[:,None]; r=.02+.05*np.clip(1-np.hypot(x-.5,(y-.35)*1.2)*1.3,0,1); col=r[...,None]*np.array([1.,.93,.82])*np.ones((n,256,1))
    fold=(.5+.5*np.sin(x*[90,70,110,60][k]+3*np.sin(y*2+k)))*.35+.65
    if k==0: cw=np.clip(np.abs(x-.5)*2-.38+.10*np.cos(y*3.),0,1)*14; m=np.clip(cw,0,1)*.95; cc=C('b9b2a2')*.42
    elif k==1: m=np.clip((y*0+1)*.82,0,1); cc=C('d9d6cc')*.36
    elif k==2: m=np.clip((y<.42)*1.,0,1); cc=C('c8c0ae')*.35; fold=(.8+.2*(np.sin(y*260)>0))*np.ones_like(x)
    else: m=np.clip((np.abs(x-.5)*2>.72)*1.,0,1)*.9; cc=C('7d5a4a')*.4
    m=(m*np.ones((n,256)))[...,None]; col=col*(1-m)+cc*(fold*np.ones((n,256)))[...,None]*m; w[:,sx]=col; wr[:,sx]=.05
save('vitre',w,None,np.full((n,n),.04),0)
# shop interiors, 4 across: window display below, transom above
im=Image.new('RGB',(2048,1024),(8,7,6)); d=ImageDraw.Draw(im); pal=[[(196,150,84),(150,100,50),(220,190,130)],[(60,70,80),(150,140,130),(200,60,50)],[(180,180,170),(90,110,90),(210,200,180)],[(120,60,60),(60,80,120),(190,170,120)]]
for k in range(4):
    x0=k*512; bg=[(58,42,28),(38,38,42),(64,62,56),(46,36,34)][k]; d.rectangle([x0,205,x0+512,1024],fill=bg)
    for y in (420,600,770):
        d.rectangle([x0+30,y,x0+482,y+9],fill=tuple(int(c*1.7) for c in bg)); x=x0+38
        while x<x0+465: ww=rs.randint(14,44); hh_=rs.randint(30,125); c=pal[k][rs.randint(3)]; f=rs.uniform(.4,.95); d.rectangle([x,y-hh_,x+ww,y],fill=tuple(int(q*f) for q in c)); x+=ww+rs.randint(2,20)
    d.rectangle([x0,860,x0+512,1024],fill=tuple(int(c*.6) for c in bg))
    for x in range(3): lx=x0+90+x*165; d.ellipse([lx-26,225,lx+26,250],fill=(255,228,180))
    d.rectangle([x0,0,x0+512,204],fill=(22,20,18))
im=im.filter(ImageFilter.GaussianBlur(3.2)); sh=np.asarray(im)/255.; save('boutique',sh**1.25*.8,None,np.full((1024,2048),.05),0); em=np.clip(sh-.55,0,1)*1.5+sh*.10; Image.fromarray((np.clip(em,0,1)*255).astype(np.uint8)).save(G+'boutique_e.png')
# louvred shutters
for i,c in enumerate(('d6d3ca','8f9a99','c9bfa8')):
    b=np.ones((n,n//2,3))*C(c)*.82; y=Y[:,:n//2]; x=X[:,:n//2]*2; fr=(x<.12)|(x>.88)|(y<.05)|(y>.95)|(np.abs(y-.5)<.028); s=(y*46)%1; h=np.where(fr,14,s*9); b*=np.where(fr,1,.52+.5*s)[...,None]; b*=(1+noise(n,[30,6],10+i)[:,:n//2]*.02)[...,None]; save(f'persienne{i}',b,h,.6,0,np.where(fr,1,.6+.4*s),nk=.8)
s=(Y*28)%1; h=np.sin(s*np.pi)*10; b=.42+noise(n,[40,8],22)*.02; b=b*(.75+.25*np.sin(s*np.pi)); 
im=Image.fromarray((np.dstack([b]*3)*255).astype(np.uint8)); d=ImageDraw.Draw(im); 
for (t,x,y,sz,c) in (('PAVE',150,420,230,(40,70,150)),('nono',560,650,150,(170,40,60)),('75',180,690,190,(30,30,34))):
    f=F('MarkerFelt.ttc',sz) or F('Futura.ttc',sz); d.text((x,y),t,font=f,fill=c,stroke_width=9,stroke_fill=(225,225,220))
save('rideaufer',np.asarray(im)/255.*(.8+.2*np.sin(s*np.pi))[...,None],h,.5,.5,nk=.6)
for i,(c1,c2) in enumerate((('7c1a1e','7c1a1e'),('1d3b2c','1d3b2c'),('1b2745','1b2745'),('8a2a22','ddd6c4'))):
    k=512; x=np.arange(k)/k; sg=((x*6).astype(int)%2)[None,:,None]; b=(C(c1)*(1-sg)+C(c2)*sg)*np.ones((k,1,1)); nn=noise(k,[20,1.2],30+i); save(f'banne{i}',b*(1+nn*.04)[...,None],nn*.25,.88,0)
L4=['BOULANGERIE','CAFE','BRASSERIE','RESTAURANT','PHARMACIE','TABAC','COIFFEUR','LIBRAIRIE','FLEURISTE','OPTICIEN','MODE','ALIMENTATION','BANQUE','HOTEL','CAVISTE','SKATE SHOP']; im=Image.new('RGBA',(4096,2560),(0,0,0,0)); d=ImageDraw.Draw(im)
fs=[('Didot.ttc',2),('Futura.ttc',0),('Bodoni 72.ttc',0),('GillSans.ttc',0)]
for i,t in enumerate(L4):
    f=F(fs[i%4][0],230,fs[i%4][1]); t=t.replace('CAFE','CAFÉ').replace('HOTEL','HÔTEL'); bb=d.textbbox((0,0),t,font=f); W=bb[2]-bb[0]
    if W>960: f=F(fs[i%4][0],int(230*960/W),fs[i%4][1]); bb=d.textbbox((0,0),t,font=f)
    d.text((i%4*1024+512,i//4*640+320),t,font=f,fill=(236,220,176,255),anchor='mm')
im=im.resize((2048,1280),Image.LANCZOS); a=np.asarray(im)/255.; 
# the wall quads are 1 : 0.16, atlas cells 1 : 0.625; keep only the middle band of each cell
cells=[a[r*320+118:r*320+202,c*512:(c+1)*512] for r in range(4) for c in range(4)]; at=np.concatenate([np.concatenate(cells[r*4:r*4+4],1) for r in range(4)],0); save('enseigne',np.where(at[...,3:]>0,at[...,:3],C('ecdcb0')),None,np.full(at.shape[:2],.35),0,alpha=at[...,3])
NM=json.load(open(A+'../../../Geo/names.json')); im=Image.new('RGB',(6*512,9*330),(16,38,104)); d=ImageDraw.Draw(im)
for i,(t,ar) in enumerate(NM):
    x,y=i%6*512,i//6*330; d.rectangle([x,y,x+511,y+329],fill=(20,74,52)); d.rectangle([x+16,y+16,x+495,y+313],fill=(233,233,224)); d.rectangle([x+20,y+20,x+491,y+309],fill=(17,41,112)); d.text((x+256,y+62),ar.lstrip('0').replace('e',' ᵉ')+' Arrᵗ',font=F('HelveticaNeue.ttc',44) or F('Helvetica.ttc',44),fill=(240,240,235),anchor='mm'); ws=t.upper().split(' '); k=max(1,len(ws)//2) if len(t)>13 else len(ws); 
    if len(ws)>2 and len(t)>13: k=min(range(1,len(ws)),key=lambda j:abs(len(' '.join(ws[:j]))-len(' '.join(ws[j:]))))
    ls=[' '.join(ws[:k]),' '.join(ws[k:])]; ls=[l for l in ls if l]; sz=66
    while max(d.textlength(l,font=F('HelveticaNeue.ttc',sz)) for l in ls)>440: sz-=3
    for j,l in enumerate(ls): d.text((x+256,y+195+(j-(len(ls)-1)/2)*sz*1.2),l,font=F('HelveticaNeue.ttc',sz),fill=(240,240,235),anchor='mm')
a=np.asarray(im)/255.; save('plaques',a,None,np.full(a.shape[:2],.18),0)
# posters: invented events only
def poster(W,H,seed):
    r=np.random.RandomState(seed); im=Image.new('RGB',(W,H),tuple(r.randint(150,245,3))); d=ImageDraw.Draw(im); k=seed%4; c1,c2=tuple(r.randint(10,120,3)),tuple(r.randint(120,250,3))
    if k==0: [d.ellipse([W*.5-q,H*.42-q,W*.5+q,H*.42+q],fill=c1 if j%2==0 else c2) for j,q in enumerate(range(int(W*.42),8,-int(W*.06)))]
    if k==1: [d.polygon([(0,H*j/9),(W,H*(j-2)/9),(W,H*(j-1.4)/9),(0,H*(j+.6)/9)],fill=c1 if j%2 else c2) for j in range(1,9)]
    if k==2: d.rectangle([0,H*.3,W,H],fill=c1); d.pieslice([W*.1,H*.35,W*.9,H*.95],180,360,fill=c2)
    if k==3: [d.rectangle([W*(.1+.2*(j%4)),H*(.2+.14*(j//4)),W*(.26+.2*(j%4)),H*(.31+.14*(j//4))],fill=(c1,c2,(20,20,24))[r.randint(3)]) for j in range(16)]
    t=['LA NUIT\nDES PAVÉS','CANAL\nSONORE','JAZZ AU\nKIOSQUE','GRAND\nBAL D’HIVER','CIRQUE\nLUNAIRE','EXPO\nBÉTON'][seed%6]; d.multiline_text((W*.07,H*.05),t,font=F('Futura.ttc',int(W*.15),2) or F('Futura.ttc',int(W*.15)),fill=(18,18,22),spacing=2); d.text((W*.07,H*.93),['12 JANVIER','DU 3 AU 28 MARS','TOUS LES SOIRS'][seed%3],font=F('Futura.ttc',int(W*.06)),fill=(250,250,245)); return im
im=Image.new('RGB',(2048,1536)); [im.paste(poster(512,768,i+3),(i%4*512,i//4*768)) for i in range(8)]; a=np.asarray(im)/255.; save('affiche',a*.9,None,np.full(a.shape[:2],.3),0)
im=Image.new('RGB',(1024,512),(30,30,30)); d=ImageDraw.Draw(im)
for r in range(4):
    x=6
    while x<1000: ww=rs.randint(60,90); c=tuple(rs.randint(60,240,3)); d.rectangle([x,8+r*126,x+ww,122+r*126],fill=c); d.rectangle([x+4,14+r*126,x+ww-4,34+r*126],fill=tuple(rs.randint(0,255,3))); d.ellipse([x+12,50+r*126,x+ww-12,100+r*126],fill=tuple(rs.randint(40,220,3))); x+=ww+6
a=np.asarray(im)/255.; save('journaux',a*.8,None,np.full(a.shape[:2],.4),0)
im=Image.new('RGB',(512,140),(18,52,130)); d=ImageDraw.Draw(im); d.text((256,70),'METRO',font=F('Futura.ttc',96),fill=(245,245,240),anchor='mm'); save('metro_txt',np.asarray(im)/255.,None,np.full((140,512),.3),0)
# leaves: twig clusters on a 2 x 2 sheet
def leafsheet(n_,fn,base,cnt,size):
    q=2048; im=Image.new('RGBA',(q,q),(*[int(c*255) for c in C(base)*.8],0)); r=np.random.RandomState(7); hmap=np.zeros((q,q),np.float32)
    for cl in range(4):
        cx,cy=(cl%2)*q//2+q//4,(cl//2)*q//2+q//4; d=ImageDraw.Draw(im); pts=[]
        for t in range(5): a=r.uniform(0,6.28); d.line([(cx,cy),(cx+math.cos(a)*q*.17,cy+math.sin(a)*q*.17)],fill=(70,58,40,255),width=5)
        for i in range(cnt):
            a=r.uniform(0,6.28); ra=q*.175*math.sqrt(r.uniform(0,1)); s=int(size*r.uniform(.75,1.2)); px,py=cx+math.cos(a)*ra,cy+math.sin(a)*ra; lf=Image.new('RGBA',(s*2,s*2),(0,0,0,0)); ld=ImageDraw.Draw(lf); f=r.uniform(.68,1.18); hue=r.uniform(-.06,.1); c=C(base)*f+np.array([hue,hue*.45,0]); c=tuple(int(np.clip(v,0,1)*255) for v in c); fn(ld,s,c,r); lf=lf.rotate(math.degrees(-a)+r.uniform(-50,50),Image.BICUBIC); im.alpha_composite(lf,(int(np.clip(px-s,0,q-2*s)),int(np.clip(py-s,0,q-2*s))))
    im=im.resize((1024,1024),Image.LANCZOS); a=np.asarray(im)/255.; al=a[...,3]; k=gf(al,6)+1e-3; rgb=np.dstack([gf(a[...,i]*al,6)/k for i in range(3)]); rgb=np.where(al[...,None]>.5,a[...,:3],rgb); save(n_,rgb,a[...,:3].mean(2)*18*(al>.3),.62,0,alpha=al,nk=.6)
def plane(d,s,c,r):
    P=[]
    for k in range(5): a=math.pi/2+(k-2)*.98; R=s*(.95 if k==2 else .8 if k in(1,3) else .55); P+=[(s+math.cos(a-.42)*s*.36,s-math.sin(a-.42)*s*.36),(s+math.cos(a-.16)*R*.72,s-math.sin(a-.16)*R*.72),(s+math.cos(a)*R,s-math.sin(a)*R),(s+math.cos(a+.16)*R*.72,s-math.sin(a+.16)*R*.72)]
    P+=[(s-.1*s,s*1.12),(s+.1*s,s*1.12)][::-1]; d.polygon(P,fill=c+(255,)); v=tuple(min(255,int(q*1.28)) for q in c)+(255,)
    for k in range(5): a=math.pi/2+(k-2)*.98; d.line([(s,s*1.1),(s+math.cos(a)*s*.6,s-math.sin(a)*s*.6)],fill=v,width=3)
    d.line([(s,s*1.1),(s,s*1.7)],fill=(120,110,60,255),width=4)
def lime(d,s,c,r):
    P=[(s+math.sin(t)*s*.5*(1+.25*math.cos(t)),s-math.cos(t)*s*.78+(.0 if abs(t)<2.9 else -.12*s)) for t in np.linspace(-math.pi,math.pi,26)]; d.polygon(P,fill=c+(255,)); d.line([(s,s*1.8),(s,s*.3)],fill=tuple(min(255,int(q*1.3)) for q in c)+(255,),width=3)
leafsheet('feuilles_platane',plane,'5c7430',46,105); leafsheet('feuilles_tilleul',lime,'4f6d2c',85,66)
# small tiles for the metro, checker 15 cm
bx,by=(X*8)%1,(Y*16+0)%1; bx=(X*8+(np.floor(Y*16)%2)*.5)%1; g=(np.minimum(bx,1-bx)<.02)|(np.minimum(by,1-by)<.04); save('carrelage',np.where(g,.42,.82+rs.uniform(-.03,.03,(16,8))[(Y*16).astype(int),(X*8).astype(int)])[...,None]*np.array([1,.99,.94]),np.where(g,0,4)+np.minimum(np.minimum(bx,1-bx)*30,3),np.where(g,.8,.12),0)
# canal surface normals
h=noise(n,[26,11,5,2.4],50); save('eau',np.ones((n,n,3))*C('28332a')*.55,h*3.2,.06,0,nk=1)
# painted crossings: worn white
w_=np.clip(noise(n,[40,9,2],60)*.1+.9,.55,1); save('peinture',(w_*.74+.06)[...,None]*np.array([1,.99,.95]),noise(n,[2],61)*.4,.62,0,alpha=(noise(n,[34,7,1.6],62)>-1.75)*1.)
# griptape and stained deck bottom
# (the grip tape is painted in skater_tex.py)
print('ok',len(os.listdir(G)))
# scanned surfaces graded to the colours of the quarter: mean sRGB colour set, texture kept
def grade(src,dst,hexc,k=1.,sat=.25,seed=0,macro=.0):
    a=np.asarray(Image.open(A+f'Tex/{src}_d.jpg').convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(float)/255; l=a.mean(2,keepdims=True); d=(l-l.mean())*k; ch=(a-l)-(a-l).mean((0,1)); o=C(hexc)*(1+d/max(l.mean(),.05))+ch*sat; Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(G+dst+'_d.png'); 
    import shutil; shutil.copy(A+f'Tex/{src}_n.jpg',G+dst+'_n.jpg'); shutil.copy(A+f'Tex/{src}_k.png',G+dst+'_m.png')
for a_ in (('marble_01','taille_a','cfc6b4',1.1),('marble_01','taille_c','bdb5a6',1.3),('beige_wall_001','lisse','cdc4b2',1.2),('concrete_pavement','dalle','a9a49b',1.),('asphalt_04','trottoir','85847f',.9),('asphalt_02','asphalt','5b5b5d',.9),('white_plaster_02','enduit_a','cbc4b6',.8),('plastered_wall_04','enduit_b','d3cdc1',1.),('beige_wall_002','enduit_c','cfc2a8',.8),('brushed_concrete','beton','b3b0aa',.8),('gravel_concrete_02','granit','8f8e8d',.8),('gravel_concrete_02','sable','b5a78d',.9),('square_cobblestone','paves','7d7a76',1.),('beige_wall_001','pierre','a8a297',1.1),('white_plaster_02','pignon','b7ad9d',1.1),('brushed_concrete','gradin','b1aca2',.8)): grade(*a_)
