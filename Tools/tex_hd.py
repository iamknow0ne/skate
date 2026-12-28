# Textures only the Mac game loads (Assets/Pave/Art/HD): shop windows, hand styles, ironwork, bark, litter, cast iron, noise. Everything is drawn here; no photographs, no real names.
import numpy as np,os,math,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt
O=os.environ.get('HDOUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/Pave/Art/HD/'); os.makedirs(O,exist_ok=True); ONLY=sys.argv[1:]
want=lambda n:not ONLY or n in ONLY
def noise(n,ks,seed):
    r=np.random.RandomState(seed); o=np.zeros((n,n),np.float32); a=1.
    for k in ks: q=gf(r.normal(size=(n,n)).astype(np.float32),k,mode='wrap'); o+=q/q.std()*a; a*=.6
    return o/o.std()
def F(n,s,i=0):
    for p in('/System/Library/Fonts/Supplemental/','/System/Library/Fonts/'):
        if os.path.exists(p+n): return ImageFont.truetype(p+n,int(s),index=i)
    for p in('/System/Library/Fonts/Supplemental/Futura.ttc','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p,int(s))
def nrm(h,k): dx=(np.roll(h,1,1)-np.roll(h,-1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(dx*dx+dy*dy+1); return Image.fromarray(((np.dstack([dx/l,dy/l,1/l])*.5+.5)*255).astype(np.uint8))
def mask(ao,sm,metal=0.):
    f=lambda v:np.broadcast_to(np.asarray(v,np.float32),ao.shape); return Image.fromarray((np.clip(np.dstack([f(metal),ao,f(0),f(sm)]),0,1)*255).astype(np.uint8))
def bleed(a,s): al=a[...,3]/255; k=gf(al,s)+1e-3; b=np.dstack([gf(a[...,j]*al,s)/k for j in range(3)]); return Image.fromarray(np.dstack([np.where(al[...,None]>.5,a[...,:3],b),a[...,3]]).clip(0,255).astype(np.uint8)) # colour carried past the cut edge, so mips stay clean
if want('bruit'):
    n=512; ch=[noise(n,k,i+1)*.17+.5 for i,k in enumerate(([60,24,9,3],[30,12,5,2],[8,3,1.2]))]; rid=1-np.abs(noise(n,[26,11,5],9))*.9; Image.fromarray((np.clip(np.dstack(ch+[np.clip(rid,0,1)]),0,1)*255).astype(np.uint8)).save(O+'bruit_m.png')
# ---- shop windows. Eight 512 px cells across, four rows; left half goods in front (alpha), right half the wall of shelves behind
S=1024
def cell(bg=None): im=Image.new('RGBA',(S,S),(0,0,0,0) if bg is None else (*bg,255)); return im,ImageDraw.Draw(im)
rs=np.random.RandomState(11); R=lambda a,b:rs.uniform(a,b); pick=lambda *a:a[rs.randint(len(a))]
def sh(c,f): return tuple(int(min(255,max(0,q*f))) for q in c[:3])
def cyl(d,x,y,w,h,c,top=True):
    n=max(4,int(w/3))
    for i in range(n): t=(i+.5)/n*2-1; f=.45+.75*math.sqrt(max(0,1-(t+.3)**2/1.7)); d.rectangle([x+w*i/n,y-h,x+w*(i+1)/n,y],fill=(*sh(c,f),255))
    if top: d.ellipse([x,y-h-w*.12,x+w,y-h+w*.12],fill=(*sh(c,1.15),255))
def bx(d,x,y,w,h,c,band=None):
    d.rectangle([x,y-h,x+w,y],fill=(*sh(c,.92),255)); d.rectangle([x,y-h,x+w*.12,y],fill=(*sh(c,1.2),255)); d.rectangle([x+w*.9,y-h,x+w,y],fill=(*sh(c,.6),255)); d.rectangle([x,y-h,x+w,y-h+3],fill=(*sh(c,1.3),255))
    if band: d.rectangle([x+w*.1,y-h*.7,x+w*.9,y-h*.35],fill=(*band,255))
def bottle(d,x,y,h,c,lab=(225,215,190)):
    w=h*.27; cyl(d,x,y,w,h*.62,c,False); d.polygon([(x,y-h*.62),(x+w,y-h*.62),(x+w*.66,y-h*.76),(x+w*.34,y-h*.76)],fill=(*sh(c,.85),255)); cyl(d,x+w*.33,y-h*.74,w*.34,h*.26,c,False); d.rectangle([x+w*.06,y-h*.46,x+w*.94,y-h*.16],fill=(*lab,255)); d.rectangle([x+w*.33,y-h,x+w*.67,y-h*.92],fill=(*pick((120,20,30),(160,130,60),(30,30,34)),255))
def plant(d,x,y,h,c,pot=(150,88,62),fl=None):
    w=h*.42; d.polygon([(x-w*.4,y-h*.3),(x+w*.4,y-h*.3),(x+w*.28,y),(x-w*.28,y)],fill=(*pot,255)); d.rectangle([x-w*.44,y-h*.35,x+w*.44,y-h*.28],fill=(*sh(pot,1.2),255))
    for i in range(46): a=R(-1.5,1.5); l=h*R(.3,.72); ex,ey=x+math.sin(a)*l*.75,y-h*.32-math.cos(a)*l*.95; g=sh(c,R(.5,1.35)); r=h*R(.035,.075); d.line([(x,y-h*.3),(ex,ey)],fill=(*sh(c,.6),255),width=3); d.ellipse([ex-r,ey-r*1.7,ex+r,ey+r*1.7],fill=(*g,255))
    if fl:
        for i in range(16): a=R(-1.2,1.2); l=h*R(.45,.75); ex,ey=x+math.sin(a)*l*.75,y-h*.32-math.cos(a)*l; r=h*R(.035,.06); d.ellipse([ex-r,ey-r,ex+r,ey+r],fill=(*sh(fl,R(.8,1.2)),255)); d.ellipse([ex-r*.4,ey-r*.4,ex+r*.4,ey+r*.4],fill=(*sh(fl,.6),255))
def dummy(d,x,y,h,c,c2):
    w=h*.24; sk=(206,198,186); d.rectangle([x-3,y-h*.2,x+3,y],fill=(120,120,122,255)); d.ellipse([x-w*.5,y-8,x+w*.5,y+2],fill=(90,90,92,255))
    d.polygon([(x-w*.38,y-h*.52),(x+w*.38,y-h*.52),(x+w*.42,y-h*.14),(x+w*.06,y-h*.13),(x,y-h*.42),(x-w*.06,y-h*.13),(x-w*.42,y-h*.14)],fill=(*c2,255)); d.polygon([(x-w*.62,y-h*.8),(x-w*.2,y-h*.86),(x+w*.2,y-h*.86),(x+w*.62,y-h*.8),(x+w*.72,y-h*.5),(x+w*.52,y-h*.49),(x+w*.44,y-h*.68),(x+w*.42,y-h*.48),(x-w*.42,y-h*.48),(x-w*.44,y-h*.68),(x-w*.52,y-h*.49),(x-w*.72,y-h*.5)],fill=(*c,255))
    for i in range(9): u=x+w*R(-.4,.4); d.line([(u,y-h*R(.7,.8)),(u+R(-9,9),y-h*.5)],fill=(*sh(c,R(.7,1.25)),255),width=4)
    d.rectangle([x-w*.12,y-h*.9,x+w*.12,y-h*.84],fill=(*sk,255)); d.ellipse([x-w*.21,y-h,x+w*.21,y-h*.885],fill=(*sk,255)); d.ellipse([x-w*.16,y-h*.99,x,y-h*.9],fill=(*sh(sk,1.15),255))
def bread(d,x,y,l,a):
    c=pick((196,134,66),(176,112,52),(210,152,82)); w=l*.12; ca,sa=math.cos(a),math.sin(a); e=lambda t:math.sin(min(max(t,0),1)*math.pi)
    e=lambda t:max(0,math.sin(t*math.pi))**.5
    d.polygon([(x+ca*l*t+sa*w*e(t)*s,y-sa*l*t+ca*w*e(t)*s) for s,ts in((1,np.linspace(0,1,14)),(-1,np.linspace(1,0,14))) for t in ts],fill=(*c,255))
    for k in range(5): t=.18+k*.16; d.line([(x+ca*l*t+sa*w*.6,y-sa*l*t+ca*w*.6),(x+ca*l*(t+.07)-sa*w*.6,y-sa*l*(t+.07)-ca*w*.6)],fill=(*sh(c,1.35),255),width=6)
def table(d,x,y,h):
    d.rectangle([x-4,y-h,x+4,y],fill=(30,30,32,255)); d.ellipse([x-h*.3,y-9,x+h*.3,y+4],fill=(34,34,36,255)); d.ellipse([x-h*.52,y-h-14,x+h*.52,y-h+12],fill=(164,152,134,255)); d.ellipse([x-h*.52,y-h-18,x+h*.52,y-h+7],fill=(204,194,176,255)); cyl(d,x-20,y-h-6,24,26,(236,234,228)); cyl(d,x+30,y-h-6,16,46,(180,196,198))
def chair(d,x,y,h,c):
    for u in(-.22,.22): d.line([(x+u*h,y),(x+u*h*.86,y-h*.48)],fill=(*c,255),width=9)
    d.rectangle([x-h*.25,y-h*.52,x+h*.25,y-h*.46],fill=(*sh(c,1.4),255)); d.arc([x-h*.25,y-h,x+h*.25,y-h*.1],180,360,fill=(*c,255),width=10)
    for u in np.linspace(-.17,.17,5): d.line([(x+u*h,y-h*.5),(x+u*h,y-h*.9)],fill=(*sh(c,1.15),255),width=4)
def lampe(d,x,l,c=(40,40,42)): d.line([(x,0),(x,l)],fill=(20,20,20,255),width=3); d.pieslice([x-46,l-24,x+46,l+58],180,360,fill=(*c,255)); d.ellipse([x-26,l+10,x+26,l+36],fill=(255,238,204,255))
def txt(d,x,y,t,s,c,f='Futura.ttc',i=0): d.text((x,y),t,font=F(f,s,i),fill=(*c,255),anchor='mm')
def ground(d,c,h=70): d.rectangle([0,S-h,S,S],fill=(*c,255)); d.rectangle([0,S-h,S,S-h+7],fill=(*sh(c,1.35),255))
def front(l):
    im,d=cell(); y=S-62
    if l==0:
        ground(d,(118,84,52))
        for r in range(3):
            yy=y-r*170; d.rectangle([40,yy-6,S-40,yy+10],fill=(150,118,80,255)); x=60
            while x<S-130:
                k=rs.randint(3)
                if k==0: w=R(90,150); d.pieslice([x,yy-w*.62,x+w,yy+w*.5],180,360,fill=(*pick((190,128,62),(168,104,48)),255)); d.arc([x+10,yy-w*.52,x+w-10,yy+w*.4],200,340,fill=(230,180,110,255),width=6); x+=w+14
                elif k==1: cyl(d,x,yy-4,84,30,(232,214,186)); d.ellipse([x+8,yy-52,x+76,yy-22],fill=(*pick((170,30,44),(238,226,206),(94,52,30)),255)); x+=100
                else: d.rectangle([x,yy-26,x+120,yy-4],fill=(212,166,96,255)); [d.ellipse([x+6+q*28,yy-40,x+32+q*28,yy-16],fill=(*pick((180,40,40),(200,120,50),(226,206,170)),255)) for q in range(4)]; x+=134
        for i in range(9): bread(d,R(690,760)+i*16,y-420+R(-10,10),R(270,330),R(1.35,1.75))
        d.polygon([(660,y-340),(960,y-340),(930,y-500),(690,y-500)],fill=(146,104,58,255))
    if l in(1,2,3):
        if l==3: d.rectangle([0,S-430,S,S],fill=(226,220,206,235)); d.rectangle([0,S-438,S,S-424],fill=(178,146,76,255)); [d.line([(x,S-424),(x+R(-3,3),S)],fill=(198,192,178,235),width=5) for x in range(0,S,26)]
        else: [(table(d,x,S-10,400),chair(d,x-190,S-4,470,pick((112,44,26),(58,38,24)) )) for x in(260,780)]
        for x in((210,512,810) if l!=3 else(300,720)): lampe(d,x,R(170,260),pick((150,40,34),(30,60,50),(36,36,38)))
        if l!=3: d.rectangle([700,330,900,560],fill=(26,28,28,255)); txt(d,800,380,'MENU',40,(236,232,220)); [d.line([(730,430+i*24),(870-R(0,50),430+i*24)],fill=(190,190,182,255),width=4) for i in range(5)]
    if l==4:
        ground(d,(224,228,224))
        for r,yy in enumerate((y,y-250,y-480)):
            d.rectangle([30,yy-4,S-30,yy+8],fill=(236,240,238,255)); x=50
            while x<S-120:
                w,h=R(46,96),R(70,170)
                if rs.rand()<.6: bx(d,x,yy-4,w,h,pick((232,236,234),(90,160,120),(236,190,150),(120,170,204)),pick((40,130,90),(210,80,70),(60,90,160)))
                else: cyl(d,x,yy-4,w*.7,h,pick((240,240,236),(214,196,160),(80,140,120)))
                x+=w+R(8,40)
        d.rectangle([600,120,960,470],fill=(206,228,214,255)); txt(d,780,220,'SOLAIRE',58,(24,110,72)); d.ellipse([720,270,840,390],fill=(250,196,70,255)); txt(d,780,430,'-20 %',50,(24,110,72))
    if l==5:
        ground(d,(70,48,34)); [bx(d,40+i*62,y,56,R(120,240),pick((170,40,36),(40,64,120),(220,190,90),(60,60,64),(230,228,220)),pick((240,236,226),(30,30,34))) for i in range(15)]
        d.rectangle([60,180,470,560],fill=(222,214,196,255)); txt(d,265,250,'JEUX',70,(150,30,34)); [d.ellipse([96+i*92,330,170+i*92,404],fill=(*pick((220,170,50),(60,110,170),(180,50,44)),255)) for i in range(4)]; txt(d,265,490,'CARTES POSTALES',34,(60,50,44)); [[bx(d,560+i*98,330+r*170,86,124,pick((110,160,196),(214,170,110),(90,130,90),(190,100,90)),(236,230,214)) for i in range(4)] for r in range(3)]
    if l==6:
        [(d.rectangle([x,240,x+250,700],fill=(196,206,210,255)),d.rectangle([x+10,250,x+240,690],fill=(142,156,164,255)),d.rectangle([x-20,740,x+270,770],fill=(222,216,206,255))) for x in(90,620)]
        for x in(215,745): d.rectangle([x-9,S-150,x+9,S],fill=(150,152,156,255)); d.rounded_rectangle([x-110,S-330,x+110,S-150],30,fill=(34,32,34,255)); d.rounded_rectangle([x-96,S-560,x+96,S-300],36,fill=(48,46,48,255))
        [cyl(d,100+i*42,740,26,R(40,90),pick((30,30,34),(210,190,150),(150,60,70),(230,230,226))) for i in range(5)]
    if l==7:
        ground(d,(96,66,42))
        for r,yy in enumerate((y,y-210,y-420)):
            d.rectangle([20,yy-2,S-20,yy+12],fill=(120,86,54,255)); x=40
            while x<S-120: w,h=R(80,125),R(130,180); c=pick((180,48,40),(236,226,200),(34,70,110),(220,160,60),(50,96,76),(30,30,34),(200,120,130)); bx(d,x,yy,w,h,c); d.rectangle([x+w*.2,yy-h*.8,x+w*.8,yy-h*.68],fill=(*pick((245,240,226),(24,24,28)),255)); d.ellipse([x+w*.3,yy-h*.5,x+w*.7,yy-h*.24],fill=(*sh(c,R(.4,1.8)),255)); x+=w+R(12,34)
    if l==8:
        ground(d,(70,72,64)); [plant(d,x,y+R(-6,20),R(300,560),pick((66,104,50),(48,88,56),(96,120,62)),pick((150,88,62),(60,62,64),(200,196,186)),pick(None,(214,70,90),(240,200,80),(236,232,226),(170,90,170))) for x in range(90,S-40,118)]; [plant(d,x,y+30,R(180,280),pick((86,120,60),(60,98,54)),pick((90,92,92),(170,110,80)),pick((226,90,60),(240,214,110),(230,150,180))) for x in range(40,S,96)]
    if l==9:
        ground(d,(214,216,216))
        for yy in(y,y-190,y-380,y-570):
            d.rectangle([60,yy-5,S-60,yy+3],fill=(220,232,234,255))
            for x in range(90,S-170,150): c=pick((24,22,22),(120,70,36),(40,60,90),(150,30,40)); [d.ellipse([x+u,yy-60,x+u+48,yy-16],outline=(*c,255),fill=(170,190,196,160),width=7) for u in(0,62)]; d.line([(x+48,yy-42),(x+62,yy-42)],fill=(*c,255),width=6)
    if l==10: ground(d,(186,180,170),40); [dummy(d,x,S-34,R(780,850),pick((160,44,40),(38,52,84),(214,204,182),(88,98,72),(30,30,34)),pick((40,48,70),(70,64,56),(28,28,30),(176,160,130))) for x in(190,500,810)]; bx(d,300,S-36,130,90,(200,170,120)); bx(d,620,S-36,120,60,(60,60,66))
    if l==11:
        for r in range(3):
            yy=S-20-r*140
            for x in range(20,S-150,196): d.polygon([(x,yy-84),(x+180,yy-84),(x+170,yy),(x+10,yy)],fill=(146,106,62,255)); c=pick((214,60,40),(236,160,40),(96,150,50),(232,206,70),(120,50,90),(224,120,60)); [d.ellipse([x+8+q%7*24,yy-108-(q//7)*16+R(-4,4),x+40+q%7*24,yy-76-(q//7)*16],fill=(*sh(c,R(.75,1.2)),255)) for q in range(14)]
        d.rectangle([60,150,420,430],fill=(242,222,90,255)); txt(d,240,240,'PROMO',84,(190,30,34)); txt(d,240,350,'2,50 €',74,(24,24,28))
    if l==12: d.rectangle([80,140,470,820],fill=(34,78,130,255)); txt(d,275,300,'VOTRE',70,(240,240,240)); txt(d,275,380,'PROJET',70,(240,240,240)); txt(d,275,600,'1,9 %',110,(250,210,90)); d.rectangle([540,140,930,820],fill=(222,226,228,255)); d.ellipse([620,250,850,480],fill=(120,160,190,255)); txt(d,735,600,'ÉPARGNE',62,(34,78,130)); ground(d,(150,152,154),50)
    if l==13: d.rectangle([0,0,130,S],fill=(120,34,38,255)); d.rectangle([S-130,0,S,S],fill=(120,34,38,255)); [d.line([(x,0),(x+R(-4,4),S)],fill=(*sh((120,34,38),R(.55,1.3)),255),width=8) for x in list(range(0,130,17))+list(range(S-130,S,17))]; plant(d,300,S-10,520,(52,92,54),(52,52,56)); chair(d,640,S-10,520,(120,92,60)); lampe(d,540,220,(176,150,90))
    if l==14:
        ground(d,(92,62,40)); [bottle(d,30+i*66+R(-5,5),y,R(230,290),pick((30,46,30),(24,34,26),(90,24,34),(170,150,80),(40,28,22))) for i in range(15)]; [[bx(d,x,y-330-r*110,190,98,(168,126,78)) for r in range(2)] for x in(60,300,700)]; [bottle(d,80+i*70,y-552,R(210,250),pick((30,46,30),(120,30,40),(180,160,90))) for i in range(11)]
        cyl(d,540,y-330,130,190,(126,84,50))
    if l==15:
        ground(d,(60,60,62),40)
        for i,x in enumerate(range(70,S-120,124)): c=pick((190,50,40),(40,70,130),(230,180,60),(40,120,90),(230,226,214),(28,28,30),(200,90,130)); d.rounded_rectangle([x,150,x+92,560],46,fill=(*c,255)); [d.ellipse([x+20,q,x+72,q+52],fill=(*sh(c,R(.4,1.6)),255)) for q in(250,340,420)]; [d.ellipse([x+38+u,v,x+44+u,v+6],fill=(20,20,22,255)) for u in(0,12) for v in(200,216,496,512)]
        [(d.polygon([(x,S-60),(x+150,S-60),(x+150,S-92),(x+96,S-104),(x+60,S-150),(x+4,S-146)],fill=(*c,255)),d.rectangle([x,S-60,x+152,S-46],fill=(236,232,222,255))) for x,c in((60,(30,30,34)),(260,(150,40,40)),(480,(90,96,70)),(700,(40,56,90)))]
    return im
def back(l):
    base=[(148,112,74),(112,76,48),(92,60,40),(150,120,92),(222,228,224),(96,70,50),(206,202,196),(116,82,54),(132,142,124),(226,228,228),(208,202,192),(206,204,196),(196,202,208),(164,136,100),(84,58,40),(176,174,170)][l]; im,d=cell(base)
    for i in range(24): x=R(0,S); d.line([(x,0),(x+R(-20,20),S)],fill=(*sh(base,R(.93,1.07)),255),width=int(R(6,50)))
    if l in(1,2,3,13): # bar or panelling with mirror
        d.rectangle([60,120,S-60,520],fill=(70,78,80,255)); d.rectangle([60,120,S-60,520],outline=(176,142,76,255),width=14); [bottle(d,90+i*52,500,R(150,200),pick((40,70,40),(150,90,40),(180,190,190),(110,30,40),(60,80,120))) for i in range(16)]; d.rectangle([0,620,S,S],fill=(*sh(base,.55),255)); d.rectangle([0,600,S,634],fill=(*sh(base,1.6),255)); [d.rectangle([x,680,x+170,S-60],outline=(*sh(base,.9),255),width=8) for x in range(30,S,206)]
    elif l==12: d.rectangle([100,200,460,760],fill=(120,130,140,255)); d.rectangle([560,430,S,470],fill=(90,96,104,255)); d.rectangle([560,470,S,S],fill=(150,156,162,255))
    elif l==10 or l==15:
        for yy in(330,760): d.rectangle([40,yy-250,S-40,yy-240],fill=(120,120,122,255))
        for yy in(330,760):
            x=60
            while x<S-90: c=pick((60,60,66),(150,50,44),(200,190,170),(60,80,110),(110,120,90),(220,214,204)); w=R(26,48); d.polygon([(x,yy-226),(x+w,yy-226),(x+w+6,yy+R(20,70)),(x-6,yy+R(20,70))],fill=(*sh(c,R(.7,1.1)),255)); x+=w*.72
    else:
        for r in range(6):
            yy=170+r*165; d.rectangle([0,yy-2,S,yy+12],fill=(*sh(base,1.18),255)); d.rectangle([0,yy+12,S,yy+34],fill=(*sh(base,.6),255)); x=R(6,30)
            while x<S-20:
                w,h=R(20,74),R(60,132)
                if l==14: bottle(d,x,yy-2,R(110,136),pick((30,46,30),(90,24,34),(150,130,70),(36,30,26))); x+=42; continue
                if l==7: w=R(14,32); h=R(90,136); bx(d,x,yy-2,w,h,pick((150,50,44),(44,64,96),(200,186,150),(60,90,70),(40,38,40),(190,140,60))); x+=w+1; continue
                if l==0: d.ellipse([x,yy-50,x+w+34,yy-2],fill=(*pick((180,120,60),(200,146,80),(156,98,46)),255)); x+=w+40; continue
                if l==8: plant(d,x+40,yy-2,R(110,150),pick((66,104,50),(48,88,56)),pick((150,88,62),(90,90,92))); x+=84; continue
                (bx if rs.rand()<.65 else cyl)(d,x,yy-2,w,h,pick((200,190,170),(150,60,50),(70,100,130),(214,170,80),(96,130,90),(230,228,222),(60,56,54))); x+=w+R(2,22)
    return im
if want('vitrines'):
    A=Image.new('RGBA',(4096,2048))
    for l in range(16):
        for k,im in((0,front(l)),(4,back(l))):
            a=np.asarray(im.filter(ImageFilter.GaussianBlur(1.4 if k==0 else 3.)).resize((512,512),Image.LANCZOS)).astype(np.float32); y=np.linspace(0,1,512)[:,None,None]; lum=(.62+.55*np.exp(-((y-.12)/.35)**2)) if k==0 else (.55+.6*np.exp(-((y-.25)/.4)**2)); g=np.random.RandomState(l).normal(0,2.2,a[...,:3].shape); A.paste(bleed(np.dstack([np.clip(a[...,:3]*lum+g,0,255),a[...,3]]),5),((l%4+k)*512,l//4*512))
    os.makedirs(O+'Tex',exist_ok=True); A.save(O+'Tex/vitrines_d.png')
# ---- hand styles: invented words, spray and marker, one poster row, stickers
if want('tags'):
    N=1024; A=Image.new('RGBA',(4096,4096)); W=['NOMO','Vega','ORKA','lune','BISE','Rive','KRAB','miel','TOC','Azur','PLOUF','BRUT']; fo=['MarkerFelt.ttc','Brush Script.ttf','Chalkduster.ttf','SignPainter.ttc','Bradley Hand Bold.ttf','Noteworthy.ttc']; col=[(18,18,20),(20,20,22),(24,28,60),(150,24,30),(24,24,30),(30,84,60),(18,18,20),(186,190,196),(70,34,96),(20,22,26),(24,60,120),(200,96,30)]
    for i in range(16):
        r=np.random.RandomState(60+i); im=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(im)
        if i<12:
            t=W[i]; c=col[i]; s=430; f=F(fo[i%6],s)
            while d.textlength(t,font=f)>820: s*=.93; f=F(fo[i%6],s)
            m=Image.new('L',(N,N),0); md=ImageDraw.Draw(m)
            if i in(4,8,10): # throw-up: fat letters, pale fill, dark outline
                s=430; f=F('Arial Rounded Bold.ttf',s)
                while md.textlength(t,font=f)*.9>760: s*=.93; f=F('Arial Rounded Bold.ttf',s)
                x=90
                ink=np.zeros((N,N),bool)
                for ch in t:
                    lm=Image.new('L',(N,N),0); ImageDraw.Draw(lm).text((x,N/2+r.uniform(-40,40)),ch,font=f,fill=255,anchor='lm',stroke_width=26); x+=md.textlength(ch,font=f)*.9; la=np.asarray(lm)>128; ink=(ink&~la)|(la&(edt(la)<11)); m.paste(255,(0,0),lm)
                e=edt(np.asarray(m)<128); a=np.asarray(m)>128; fill=np.array([(188,196,204),(222,170,190),(226,206,120)][(i//2)%3],np.float32); o=np.zeros((N,N,4),np.float32); g=np.linspace(1.12,.8,N)[:,None]; o[...,:3]=np.where((a&~ink)[...,None],fill*(g*(1+.05*noise(N,[60,9],i)))[...,None],np.array(c)); o[...,3]=np.clip((22-e)/3,0,1)*255
                im=Image.fromarray(o.clip(0,255).astype(np.uint8))
            else:
                md.text((N/2,N/2),t,font=f,fill=255,anchor='mm',stroke_width=int(r.uniform(2,9))); md.line([(150+k*90,N/2+s*.42+30*math.sin(k*.9+i)) for k in range(9)],fill=255,width=int(r.uniform(12,22)),joint='curve'); m=m.rotate(r.uniform(2,12),Image.BICUBIC).transform((N,N),Image.AFFINE,(1,.22,-110,0,1,0),Image.BICUBIC); spray=i%3!=1; a=np.asarray(m.filter(ImageFilter.GaussianBlur(3.2 if spray else 1.2))).astype(np.float32)/255
                if spray:
                    a=np.clip(a*1.35,0,1); h=gf(a,16); a=np.maximum(a,(r.rand(N,N)<h*.16)*.75); ys,xs=np.where(a>.95)
                    for k in r.choice(len(xs),7): y1=min(N,ys[k]+int(r.uniform(40,190))); a[ys[k]:y1,xs[k]:xs[k]+5]=np.maximum(a[ys[k]:y1,xs[k]:xs[k]+5],.9)
                im=Image.fromarray(np.dstack([np.full((N,N),q,np.float32) for q in c]+[a*245]).astype(np.uint8))
        elif i<14: # posters pasted in a row, corners torn
            for k in range(3):
                x,y=30+k*325,90; pal=[((232,206,60),(24,24,30)),((210,60,44),(240,232,214)),((36,92,132),(240,220,120)),((236,232,222),(170,30,60)),((40,120,92),(240,236,226)),((30,30,34),(232,120,50))][(k+i*3)%6]; d.rectangle([x,y,x+310,y+840],fill=(*pal[0],255))
                if (k+i)%2: [d.ellipse([x+155-q,y+430-q,x+155+q,y+430+q],fill=(*pal[(j+1)%2],255)) for j,q in enumerate(range(130,10,-26))]
                else: [d.polygon([(x,y+300+j*70),(x+310,y+230+j*70),(x+310,y+262+j*70),(x,y+332+j*70)],fill=(*pal[1],255)) for j in range(6)]
                d.multiline_text((x+20,y+30),['LA NUIT\nDES PAVÉS','CANAL\nSONORE','BAL DU\nQUAI'][k],font=F('Futura.ttc',46),fill=(*pal[1],255)); d.text((x+20,y+770),['12 JANVIER','TOUS LES SOIRS','DU 3 AU 28'][k],font=F('Futura.ttc',30),fill=(*pal[1],255))
            a=np.asarray(im).astype(np.float32); nn=noise(N,[70,18,5],80+i); e=np.minimum(edt(a[...,3]>0),60)/60; q=nn+e*2.6-.3*(i==13); tear=q>-.2; w=(q<.12)&tear; rgb=np.where(w[...,None],np.array([226,222,212]),a[...,:3])*(.95+.03*noise(N,[2,14],90+i))[...,None]; im=Image.fromarray(np.dstack([rgb.clip(0,255),a[...,3]*tear]).astype(np.uint8))
        else: # stickers, scraps of glue
            for k in range(26 if i==14 else 14):
                s=int(r.uniform(60,170)); st=Image.new('RGBA',(s,s),(0,0,0,0)); sd=ImageDraw.Draw(st); c1=tuple(int(q) for q in r.randint(30,240,3)); (sd.ellipse if r.rand()<.5 else sd.rectangle)([4,int(s*.1),s-4,int(s*.9)],fill=(*c1,255),outline=(236,234,228,255),width=5); sd.text((s/2,s/2),W[r.randint(12)].upper()[:4],font=F('Futura.ttc',s*.26),fill=(*((20,20,22) if sum(c1)>380 else (240,238,230)),255),anchor='mm'); st=st.rotate(r.uniform(-25,25),Image.BICUBIC,expand=True); im.alpha_composite(st,(int(np.clip(r.normal(N/2,190),20,N-260)),int(np.clip(r.normal(N/2,170),20,N-260))))
        A.paste(bleed(np.asarray(im).astype(np.float32),8),(i%4*N,(3-i//4)*N))
    A.resize((2048,2048),Image.LANCZOS).save(O+'tags_d.png')
# ---- cast and wrought iron: four patterns of 1 m, two by two
if want('ferronnerie'):
    q=2048; tiles=[]
    for t in range(4):
        im=Image.new('L',(q,q),0); d=ImageDraw.Draw(im)
        def L(P,w): d.line([(x*q,(1-y)*q) for x,y in P],fill=255,width=int(w*q),joint='curve'); [d.ellipse([x*q-w*q/2,(1-y)*q-w*q/2,x*q+w*q/2,(1-y)*q+w*q/2],fill=255) for x,y in(P[0],P[-1])]
        E=lambda x,y,r,w:d.ellipse([(x-r)*q,(1-y-r)*q,(x+r)*q,(1-y+r)*q],outline=255,width=int(w*q)); D=lambda x,y,r:d.ellipse([(x-r)*q,(1-y-r)*q,(x+r)*q,(1-y+r)*q],fill=255)
        def sp(cx,cy,r,a0,turn,sg,w=.017): L([(cx+r*(1-.8*u)*math.cos(a0+sg*u*turn),cy+r*(1-.8*u)*math.sin(a0+sg*u*turn)) for u in np.linspace(0,1,46)],w); D(cx+r*.2*math.cos(a0+sg*turn),cy+r*.2*math.sin(a0+sg*turn),.013)
        for y in(.025,.975): L([(0,y),(1,y)],.03)
        if t==0: # scrolls between bars
            for y in(.14,.85): L([(0,y),(1,y)],.02)
            for x in np.arange(0,1.01,.25): L([(x,0),(x,1)],.022)
            for i in range(4):
                cx=.125+i*.25
                for s in(-1,1): sp(cx+s*.054,.65,.056,math.pi/2,4.9,-s); sp(cx+s*.054,.33,.056,-math.pi/2,4.9,s); L([(cx+s*.054,.706),(cx+s*.012,.6),(cx,.49),(cx+s*.012,.38),(cx+s*.054,.274)],.016)
                D(cx,.49,.024); E(cx,.08,.044,.015); E(cx,.912,.044,.015)
        if t==1: # cast balusters, swelling at the middle
            for y in(.12,.80): L([(0,y),(1,y)],.02)
            for i in range(8):
                x=.0625+i*.125; P=[(.009,.12),(.02,.17),(.012,.2),(.012,.28),(.028,.4),(.031,.47),(.018,.56),(.012,.62),(.02,.66),(.012,.7),(.012,.8)]; d.polygon([((x+w)*q,(1-y)*q) for w,y in P]+[((x-w)*q,(1-y)*q) for w,y in P[::-1]],fill=255); E(x,.888,.047,.016); D(x,.888,.017); L([(x-.0625,.12),(x,.055),(x+.0625,.12)],.013)
        if t==2: # ovals and a frieze of rings
            for y in(.16,.83): L([(0,y),(1,y)],.018)
            for x in(0,.5,1.): L([(x,0),(x,1)],.026)
            for cx in(.25,.75):
                d.ellipse([(cx-.12)*q,(1-.76)*q,(cx+.12)*q,(1-.24)*q],outline=255,width=int(.02*q)); d.ellipse([(cx-.07)*q,(1-.67)*q,(cx+.07)*q,(1-.33)*q],outline=255,width=int(.014*q)); D(cx,.5,.028); L([(cx,.16),(cx,.24)],.018); L([(cx,.76),(cx,.83)],.018); L([(cx,.33),(cx,.67)],.014)
                for s in(-1,1): sp(cx+s*.185,.69,.052,math.pi/2*(1+s),4.6,s); sp(cx+s*.185,.31,.052,math.pi/2*(1+s),4.6,-s); L([(cx+s*.12,.5),(cx+s*.25,.5)],.016); L([(cx+s*.185,.36),(cx+s*.185,.64)],.014)
            for i in range(10): E(.05+i*.1,.905,.036,.012); E(.05+i*.1,.09,.036,.012)
        if t==3: # plain bars with a collar and a low frieze
            for y in(.13,.27,.86): L([(0,y),(1,y)],.02)
            for i in range(9): x=i*.125; L([(x,.0),(x,.98)],.02); D(x,.58,.022); L([(x-.018,.545),(x+.018,.545)],.012); L([(x-.018,.615),(x+.018,.615)],.012)
            for i in range(8): x=.0625+i*.125; sp(x-.018,.2,.034,0,4.4,1,.012); sp(x+.018,.2,.034,math.pi,4.4,-1,.012)
        tiles.append(np.asarray(im.resize((1024,1024),Image.LANCZOS)))
    a=np.vstack([np.hstack(tiles[2:]),np.hstack(tiles[:2])]).astype(np.float32)/255; dd=edt(a>.5); nn=noise(2048,[9,2.5],4); rust=np.clip(noise(2048,[60,14,4],5)-1.1,0,1)*.6; c=np.array([.030,.031,.034])[None,None]*(1+nn[...,None]*.14); c=c*(1-rust[...,None])+np.array([.20,.10,.055])*rust[...,None]; c=np.clip(c,0,1)**(1/2.2); Image.fromarray((np.clip(np.dstack([c,a]),0,1)*255).astype(np.uint8)).save(O+'ferronnerie_hd_d.png'); nrm(np.minimum(dd,9)*.9+nn*.12,.45).save(O+'ferronnerie_hd_n.png'); mask(np.clip(.6+dd*.06,0,1).astype(np.float32),.52-rust*.35).save(O+'ferronnerie_hd_m.png')
# ---- plane tree bark: grey-olive plates fallen off over cream, and the lime's fissures
if want('ecorce'):
    n=1024; a=noise(n,[70,26],31); b=noise(n,[44,15,6],32); f=noise(n,[5,1.6],33); st=lambda x,t,w:np.clip((x-t)/w+.5,0,1); p1,p2=st(a+f*.05,.15,.05),st(b+f*.05,.55,.05); c=np.array([188,181,150])*np.ones((n,n,1)); c=c*(1-p1[...,None])+np.array([140,135,110])*p1[...,None]; c=c*(1-p2[...,None])+np.array([100,93,77])*p2[...,None]; ed=((np.abs(a+f*.05-.15)<.05)|(np.abs(b+f*.05-.55)<.05)).astype(np.float32); c=c*(1+f*.045-ed*.16)[...,None]*(1-.10*np.clip(noise(n,[120,40],34),-1,1.5))[...,None]; h=p1*2.4+p2*3.2+f*.35; Image.fromarray(c.clip(0,255).astype(np.uint8)).save(O+'ecorce_platane_d.png'); nrm(gf(h,.8),.9).save(O+'ecorce_platane_n.png'); mask(1-ed*.3,.16).save(O+'ecorce_platane_m.png')
    u=gf(np.random.RandomState(35).normal(size=(n,n)),(46,5),mode='wrap'); u/=u.std(); rid=np.abs(u+.14*f); fis=np.exp(-(rid/.22)**2); c=np.array([112,102,88])*((1-.62*fis+.05*f)*(1+.09*noise(n,[80,20],36)))[...,None]; Image.fromarray(c.clip(0,255).astype(np.uint8)).save(O+'ecorce_tilleul_d.png'); nrm(gf(-fis*7+f*.4,1.),.9).save(O+'ecorce_tilleul_n.png'); mask((1-fis*.55).astype(np.float32),.14).save(O+'ecorce_tilleul_m.png')
# ---- four dry leaves for the ground, one row
if want('litiere'):
    im=Image.new('RGBA',(2048,512),(0,0,0,0)); d=ImageDraw.Draw(im)
    for k,c in enumerate(((150,112,52),(120,82,44),(118,124,58),(168,136,70))):
        cx,cy=256+k*512,270; P=[]
        if k==1: P=[(cx+math.sin(t)*120*(1+.25*math.cos(t)),cy-math.cos(t)*190) for t in np.linspace(-math.pi,math.pi,40)]
        else:
            for j in range(5): a=math.pi/2+(j-2)*.98; q=232*(1 if j==2 else .86 if j in(1,3) else .6); P+=[(cx+math.cos(a+o)*w,cy-math.sin(a+o)*w) for o,w in((-.42,86),(-.17,q*.7),(0,q),(.17,q*.7))]
        d.polygon(P,fill=(*c,255)); [d.line([(cx,cy+60),(cx+math.cos(math.pi/2+(j-2)*.98)*170,cy-math.sin(math.pi/2+(j-2)*.98)*170)],fill=(*sh(c,.62),255),width=7) for j in range(5)]; d.line([(cx,cy+50),(cx+20,cy+225)],fill=(*sh(c,.6),255),width=9)
    a=np.array(im).astype(np.float32); a[...,:3]*=(1+.16*np.hstack([noise(512,[40,12,3],40+k) for k in range(4)]))[...,None]; bleed(a,9).save(O+'litiere_d.png')
# ---- red geraniums on the sills
if want('geranium'):
    n=1024; im=Image.new('RGBA',(n,n//2),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.RandomState(8)
    for i in range(520): x,y=r.uniform(20,n-20),n//2-30-abs(r.normal(0,130)); s=r.uniform(16,34); c=sh((70,104,46),r.uniform(.45,1.3)); [d.ellipse([x+math.cos(a)*s*.5-s*.6,y+math.sin(a)*s*.5-s*.6,x+math.cos(a)*s*.5+s*.6,y+math.sin(a)*s*.5+s*.6],fill=(*c,255)) for a in np.linspace(0,6.28,6)]; d.ellipse([x-s*.3,y-s*.3,x+s*.3,y+s*.3],fill=(*sh(c,.8),255))
    for i in range(46):
        x,y=r.uniform(40,n-40),r.uniform(60,n//2-130); c0=(196,30,38) if i%5 else (226,92,120); d.line([(x,y),(x+r.uniform(-20,20),y+90)],fill=(80,100,50,255),width=4)
        for j in range(24): a,l=r.uniform(0,6.28),r.uniform(0,30); s=r.uniform(7,13); X,Y=x+math.cos(a)*l,y+math.sin(a)*l*.8; d.ellipse([X-s,Y-s,X+s,Y+s],fill=(*sh(c0,r.uniform(.6,1.25)),255))
    bleed(np.asarray(im).astype(np.float32),6).save(O+'feuilles_geranium_d.png')
# ---- cast iron covers, drain gratings, cellar vents: four squares. House numbers: ten by ten
if want('fonte'):
    n=1024; s=512; Y,X=np.mgrid[0:s,0:s]/s-.5; r=np.hypot(X,Y); g=((np.floor(X*22)+np.floor(Y*22))%2); H=[np.where(r<.47,1+g*(r<.36)+.9*((r>.38)&(r<.44)),0),np.where((np.abs(X)<.48)&(np.abs(Y)<.48),1+g*.9*((np.abs(X)<.42)&(np.abs(Y)<.42)),0),np.where((np.abs(X)<.48)&(np.abs(Y)<.48),1.6*((((X+.5)*9)%1>.42)|(np.abs(Y)>.42)|(np.abs(Y)<.03)|(np.abs(X)>.44)),0),np.where((np.abs(X)<.48)&(np.abs(Y)<.48),1.6*((((X+.5)*14)%1>.55)|(np.abs(Y)>.4)|(np.abs(X)>.45)),0)]
    h=np.vstack([np.hstack(H[:2]),np.hstack(H[2:])]); nn=noise(n,[14,4,1.5],21); al=np.vstack([np.hstack([r<.485,np.ones((s,s))]),np.ones((s,n))]).astype(np.float32); c=np.array([74,70,66])*(np.where(h>.5,.75+.22*h,.10)*(1+.13*nn))[...,None]; Image.fromarray(np.dstack([c,al*255]).clip(0,255).astype(np.uint8)).save(O+'fonte_d.png'); nrm(gf(h*4+nn*.3,.9),.6).save(O+'fonte_n.png'); mask(np.where(h>.5,1,.35).astype(np.float32),np.clip(.36+.12*(h>1.3)+nn*.05,0,1),.25).save(O+'fonte_m.png')
    im=Image.new('RGB',(2560,1600),(20,44,116)); d=ImageDraw.Draw(im)
    for i in range(100): x,y=i%10*256,i//10*160; d.rectangle([x,y,x+255,y+159],fill=(24,82,60)); d.rectangle([x+8,y+8,x+247,y+151],fill=(18,46,122)); d.text((x+128,y+82),str(i+1),font=F('HelveticaNeue.ttc',118),fill=(240,240,234),anchor='mm')
    im.resize((1280,800),Image.LANCZOS).save(O+'numeros_d.png')
if want('enseignes'):
    N16=[['Boulangerie','Au Pain Doré','Le Fournil du Quai','PÂTISSERIE','La Mie Tendre','Levain & Fils','Boulanger','PAINS SPÉCIAUX'],['CAFÉ','Le Zinc','Café du Canal','Le Petit Noir','BAR','Au Comptoir','Café des Arts','Chez Lucette'],['BRASSERIE','Le Grand Vélo','Brasserie du Faubourg','La Chope','Le Balcon','L’Ardoise','BIÈRES & VINS','Aux Trois Marches'],['RESTAURANT','Le Lampion','La Table de Rose','Cuisine Maison','BISTROT','Chez Marcel','L’Assiette','Le Potager'],['PHARMACIE','Pharmacie du Marché','PARAPHARMACIE','Pharmacie','Herboristerie','Pharmacie Centrale','ORTHOPÉDIE','Pharmacie du Quai'],['TABAC','Le Briquet','PRESSE','Tabac des Sports','LOTO','La Civette du Coin','JOURNAUX','Tabac Presse'],['COIFFEUR','Salon Irène','Coupe & Barbe','L’Atelier du Cheveu','BARBIER','Mèche','Coiffure Mixte','Le Peigne'],['LIBRAIRIE','La Page Blanche','Livres Anciens','Le Marque-Page','BD & MANGAS','L’Encrier','PAPETERIE','Librairie du Passage'],['FLEURISTE','Brin d’Herbe','Au Jardin','Pivoine','FLEURS','L’Arrosoir','Les Tulipes','Vert Tendre'],['OPTICIEN','Clair Regard','LUNETTES','L’Œil Neuf','Optique du Centre','La Monture','Points de Vue','OPTIQUE'],['MODE','Maison Aubin','Friperie','Fil & Aiguille','PRÊT-À-PORTER','Le Vestiaire','Chaussures','Atelier 27'],['ALIMENTATION','Primeur','Épicerie Fine','Fruits & Légumes','LE PANIER','Fromagerie','Produits d’Ici','ÉPICERIE'],['BANQUE','ASSURANCES','Agence du Canal','IMMOBILIER','Crédit de Quartier','Notaire','VOYAGES','Agence'],['HÔTEL','Hôtel du Square','Hôtel des Quais','PENSION','Hôtel Beau Séjour','Résidence','Hôtel de la Place','L’Escale'],['CAVISTE','La Cave d’Émile','Vins & Terroirs','Le Bouchon','CAVE','Les Vendanges','Champagnes','Au Tonneau'],['SKATE SHOP','Bitume','Planches & Roues','CURB','Quatre Roues','La Rampe','WHEELS','Le Plan B']]
    FS=[('Didot.ttc',2,1),('Futura.ttc',0,1),('SignPainter.ttc',0,1.25),('Rockwell.ttc',0,.95),('GillSans.ttc',1,1),('Snell Roundhand.ttf',0,1.15),('Baskerville.ttc',0,1),('AmericanTypewriter.ttc',0,.95),('Copperplate.ttc',1,.9),('Phosphate.ttc',1,1.05),('Optima.ttc',0,1),('Bodoni 72.ttc',1,1)]
    im=Image.new('L',(8192,3072),0); d=ImageDraw.Draw(im)
    for r in range(16):
        for c in range(8):
            t_=N16[r][c]; fn,ix,k=FS[(r*5+c*7)%12]; s=128*k
            try: f=F(fn,s,ix)
            except Exception: f=F(fn,s)
            while d.textlength(t_,font=f)>900 or f.getbbox(t_)[3]-f.getbbox(t_)[1]>140: s*=.94; f=ImageFont.truetype(f.path,int(s),index=f.index)
            d.text((c*1024+512,r*192+96),t_,font=f,fill=255,anchor='mm')
    a=np.asarray(im.resize((4096,1536),Image.LANCZOS)); os.makedirs(O+'Tex',exist_ok=True); Image.fromarray(np.dstack([np.full_like(a,255)]*3+[a])).save(O+'Tex/enseignes_d.png')
# ---- foliage: small sprays with sky between them, one leaf lighter than the next
if want('feuillage'):
    for name,base,cnt,size,kind in(('platane',(84,108,46),125,142,0),('tilleul',(74,102,42),190,100,1)):
        q=4096; im=Image.new('RGBA',(q,q),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.RandomState(17+kind)
        for cl in range(4):
            cx,cy=(cl%2)*q//2+q//4,(cl//2)*q//2+q//4; tw=[]
            for t in range(15):
                a=t*2.4+r.uniform(-.3,.3); L=q*r.uniform(.12,.215); P=[(cx,cy)]; b=a
                for j in range(6): b+=r.normal(0,.16); P.append((P[-1][0]+math.cos(b)*L/6,P[-1][1]+math.sin(b)*L/6))
                d.line(P,fill=(78,66,44,255),width=9); tw+=[(P[j],b) for j in range(1,7)]
            for i in range(cnt):
                (px,py),b=tw[r.randint(len(tw))]; px+=r.normal(0,58); py+=r.normal(0,58); s=size*r.uniform(.7,1.2); th=b+r.normal(0,.7); f=r.uniform(.62,1.3); c=(int(min(255,base[0]*f*r.uniform(.92,1.2))),int(min(255,base[1]*f)),int(min(255,base[2]*f*r.uniform(.8,1.1)))); fold=r.uniform(.45,1.); ux,uy=math.cos(th),math.sin(th); T=lambda u,v:(px+(ux*u-uy*v*fold)*s,py+(uy*u+ux*v*fold)*s)
                if kind==0: pts=[(0,-.05),(.18,-.30),(.10,-.62),(.42,-.40),(.62,-.70),(.70,-.30),(1.22,0),(.70,.30),(.62,.70),(.42,.40),(.10,.62),(.18,.30),(0,.05)]
                else: pts=[(.06+1.05*t,(.44*math.sin(math.pi*min(1,t*1.02))**.75)*(1-.25*t)) for t in np.linspace(0,1,9)]; pts=pts+[(u,-v) for u,v in pts[::-1]]
                d.polygon([T(u,v) for u,v in pts],fill=(*c,255)); hi=tuple(min(255,int(k*1.24)) for k in c); lo=tuple(int(k*.80) for k in c); half=[T(u,v) for u,v in pts if v>=0]; d.polygon(half+[T(0,0)],fill=(*lo,255)); d.line([T(-.18,0),T(1.05,0)],fill=(*hi,255),width=5)
                if kind==0: d.line([T(.12,0),T(.55,.55)],fill=(*hi,255),width=3); d.line([T(.12,0),T(.55,-.55)],fill=(*hi,255),width=3)
        a=np.asarray(im.resize((2048,2048),Image.LANCZOS)).astype(np.float32); bleed(a,7).save(O+f'feuilles_{name}_hd_d.png'); g=a[...,:3].mean(2)/255*(a[...,3]>90); nrm(gf(g*9,1.),.9).save(O+f'feuilles_{name}_hd_n.png')
print('hd textures',sorted(f for f in os.listdir(O) if f.endswith('.png')))
