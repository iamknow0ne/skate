// Paris surfaces on top of HDRP/Lit: stone with courses and grime, window panes with rooms behind, shops, roofs, paint, ground.
// The Lit surface is computed first, then changed. Per-instance values travel in the object's z scale: 1 + id * .0001, so instancing is never broken.
#define GetSurfaceAndBuiltinData PaveBase
#define ApplyVertexModification PaveVertBase
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Lit/LitData.hlsl"
#undef GetSurfaceAndBuiltinData
#undef ApplyVertexModification
// wind: the crown leans slowly, each spray flutters on its own; nothing moves at the trunk
void ApplyVertexModification(AttributesMesh input,float3 normalWS,inout float3 positionRWS,float3 timeParameters){
  PaveVertBase(input,normalWS,positionRWS,timeParameters);
#if defined(_PAVE_FEUILLE)
  float3 P=GetAbsolutePositionWS(positionRWS); float t=timeParameters.x,g=.6+.4*sin(t*.31+P.x*.021+P.z*.017),h=saturate(input.positionOS.y*.09); float a=t*1.1+dot(P.xz,float2(.13,.17)),f=t*4.3+dot(P,float3(1.7,2.3,1.9)); positionRWS+=g*(float3(sin(a),0,cos(a*.83))*.045*h+float3(sin(f),sin(f*1.31)*.6,cos(f*.91))*.016);
#endif
}
#if defined(VARYINGS_NEED_TANGENT_TO_WORLD) && defined(VARYINGS_NEED_TEXCOORD1) && defined(VARYINGS_NEED_COLOR) && !defined(SHADER_STAGE_RAY_TRACING)
#define PAVE_ON
#endif
#if defined(PAVE_ON)
TEXTURE2D(_PaveNoise); TEXTURE2D(_PaveTag); TEXTURE2D(_PaveShop); TEXTURE2D(_PaveLeaf);
float4 _PaveDay; // x daylight 0..1, y lamps lit 0..1
#define _Pv _IridescenceThicknessRemap // per material: x mean luminance of the base map, y variant, z w free
#define SRGB(r,g,b) (float3(r,g,b)*float3(r,g,b)/65025.0)
float H1(float2 p){ float3 q=frac(p.xyx*.1031); q+=dot(q,q.yzx+33.33); return frac((q.x+q.y)*q.z); }
float H1(float a,float b){ return H1(float2(a,b)); }
float4 No(float2 p){ return SAMPLE_TEXTURE2D(_PaveNoise,s_trilinear_repeat_sampler,p); }
int PvId(){ float4x4 m=GetObjectToWorldMatrix(); return (int)round((length(float3(m._m02,m._m12,m._m22))-1)*10000); }
void Tilt(inout SurfaceData s,float3 T,float3 B,float2 g){ s.normalWS=normalize(s.normalWS+T*g.x+B*g.y); }
// stone and render of the quarter; 0-15 limestone from freshly cleaned to sooty, 16-31 painted plaster
static const float3 PvTint[32]={ SRGB(222,209,184),SRGB(206,192,166),SRGB(214,203,184),SRGB(196,182,157),SRGB(226,216,196),SRGB(183,171,151),SRGB(209,195,166),SRGB(200,187,167),SRGB(217,201,170),SRGB(172,161,143),SRGB(230,221,204),SRGB(198,181,148),SRGB(207,198,180),SRGB(188,174,152),SRGB(219,208,187),SRGB(164,154,138),
 SRGB(230,224,212),SRGB(219,204,178),SRGB(208,197,180),SRGB(222,202,162),SRGB(202,193,180),SRGB(234,228,217),SRGB(212,186,148),SRGB(203,186,162),SRGB(186,179,168),SRGB(222,209,190),SRGB(215,210,199),SRGB(206,180,142),SRGB(226,214,193),SRGB(191,182,167),SRGB(212,196,170),SRGB(198,193,185) };
static const float PvSoot[16]={.18,.42,.3,.62,.1,.85,.38,.5,.25,.95,.08,.55,.35,.72,.22,1};
static const float3 PvPaint[16]={ SRGB(24,42,33),SRGB(26,34,56),SRGB(70,23,26),SRGB(26,25,24),SRGB(52,60,58),SRGB(196,188,170),SRGB(94,38,31),SRGB(38,72,78),SRGB(92,74,50),SRGB(222,218,208),SRGB(20,52,44),SRGB(74,48,34),SRGB(120,126,122),SRGB(44,44,48),SRGB(158,122,58),SRGB(34,54,82) };

#if defined(_PAVE_MUR)
void Mur(FragInputs i,inout SurfaceData s,int ti,float streak,float top,float h,int sty,float2 q){
  float3 N=i.tangentToWorld[2],T=normalize(float3(-N.z,0,N.x)+1e-5),B=float3(0,1,0); float soot=PvSoot[ti&15]*(ti>15?.8:1); float2 fw=max(fwidth(q),1e-4);
  float l=dot(s.baseColor,float3(.3,.55,.15))/max(_Pv.x,.02); l=lerp(1,l,.75); float3 c=PvTint[ti&31]; c=lerp(dot(c,float3(.3,.55,.15)),c,.74)*1.12; float ao=1,flatWall=saturate(1-abs(N.y)*1.5);
  float4 n0=No(q*.043+ti*.37),n1=No(q*.21+ti*.11),n2=No(float2(q.x*1.35,q.y*.055)+ti*.23);
  if(sty<2){ // dressed limestone: courses, blocks each of its own tone; deep grooves low on the front
    float H=sty==1?.46:.37,L=sty==1?1.05:.86,r=floor(q.y/H),o=frac(r*.5)+H1(r,ti)*.16,bx=q.x/L+o,id=floor(bx); float2 e=float2(min(frac(bx),1-frac(bx))*L,min(frac(q.y/H),1-frac(q.y/H))*H); float hb=H1(id+ti*3,r); c*=1+(hb-.5)*.17; c=lerp(c,c*float3(1.03,.985,.92),H1(r,id+ti)*.8); float w=sty==1?.017:.0028; float2 k=saturate(w/fw*1.2); k.x*=sty==1?.45:.8; float2 j=(1-smoothstep(w,w+fw*1.2+.002,e))*k; float jj=max(j.x,j.y); ao*=1-jj*(sty==1?.62:.42); l*=1-jj*.28;
    if(sty==1){ float2 sg=float2(frac(bx)<.5?1:-1,frac(q.y/H)<.5?1:-1),sl=(1-smoothstep(w,w+.02,e))*smoothstep(w*.35,w,e)*k; Tilt(s,T,B,-sg*sl*1.1*flatWall); } }
  else if(sty==2){ float pt=smoothstep(.02,.09,n0.r-.62); l*=1+pt*.07-smoothstep(.55,.75,n1.r)*.05; float cr=smoothstep(.93,.985,No(q*.13+ti*.31).a)*smoothstep(.45,.7,n0.g); l*=1-cr*.5*saturate(.01/fw.x); if(H1(ti,3)<.45) c=lerp(c,c*float3(.55,.56,.57),(1-smoothstep(1.02,1.05,h))*step(.01,h)); }
  // rain washes the stone and leaves soot where it cannot reach
  float under=smoothstep(.80-.10*n1.r,1.,top),run=streak*streak*smoothstep(.36,.72,n2.g)*(.55+.45*n1.r),foot=exp(-max(h,0)*2.6)*.75+exp(-max(h,0)*.62)*.32*n1.r,veil=saturate(n0.r*1.5-.5)*.28,drip=smoothstep(.55,.85,n2.g)*smoothstep(.15,1,top)*.55;
  float d=saturate((under*.75+run*.95+veil+drip*.8)*soot*1.05+foot*(.35+.4*soot)); c=lerp(c,c*float3(.40,.39,.39)+.004,d*.8); float splash=exp(-abs(h-.12)*9)*(h>0?1:0); c=lerp(c,float3(.085,.085,.07),splash*.35*n1.r);
  s.baseColor=c*l; s.ambientOcclusion*=ao*(1-under*.25); s.perceptualSmoothness=lerp(s.perceptualSmoothness,.08,d*.6);
  // hand styles and torn paper at arm's height
  if(h>.02&&h<2.6&&flatWall>.9&&sty>0){ float cw=2.9,ci=floor(q.x/cw),r=H1(ci+ti*17,ti+3); if(r<.42){ float k=floor(frac(r*97.7)*16); float2 z=float2(frac(q.x/cw)*1.5-.25,(h-.45-frac(r*31.3)*.5)/1.35); if(z.x>0&&z.x<1&&z.y>0&&z.y<1){ float4 g=SAMPLE_TEXTURE2D_GRAD(_PaveTag,s_trilinear_repeat_sampler,(float2(fmod(k,4),floor(k/4))+clamp(z,.01,.99))/4,ddx(q)/cw*.375,ddy(q)/1.35*.25); float a=g.a*(.72+.28*frac(r*13.1)); s.baseColor=lerp(s.baseColor,g.rgb,a); s.perceptualSmoothness=lerp(s.perceptualSmoothness,.42,a*.6); } } } }
#endif

#if defined(_PAVE_VERRE)||defined(_PAVE_BOUTIQUE)
float3 PvT(FragInputs i){ float3 N=normalize(i.tangentToWorld[2]); return normalize(float3(-N.z,0,N.x)+1e-5); }
float3 PvRay(FragInputs i,float3 V){ return normalize(float3(dot(-V,PvT(i)),-V.y,max(dot(V,normalize(i.tangentToWorld[2])),.06))); }
// a box room behind the pane: p on the glass, d the ray, S its size, o where the pane sits in the room's front. Returns the face hit (0 side 1 floor 2 ceiling 3 back)
int PvBox(float2 p,float3 d,float3 S,float2 o,out float3 hp){ float3 a=float3(clamp(p+o,.02,S.xy-.02),0); /* always start inside the room: outside, the ray runs backwards and the light blows up */ float dx=abs(d.x)<1e-4?1e-4:d.x,dy=abs(d.y)<1e-4?1e-4:d.y; float tx=((dx>0?S.x:0)-a.x)/dx,ty=((dy>0?S.y:0)-a.y)/dy,tz=S.z/d.z; float t=min(tz,min(tx,ty)); hp=a+d*t; return t==tz?3:t==tx?0:(dy>0?2:1); }
#endif

#if defined(_PAVE_VERRE)
void Verre(FragInputs i,float3 V,inout SurfaceData s,out float3 glow){ int id=PvId(); float2 q=i.texCoord0.xy,sz=max(i.texCoord1.xy,.3); if(id==0) id=(int)(i.color.r*255+.5)*7; float k=H1(id,1.7),k2=H1(id,5.1),k3=H1(id,9.7); float3 d=PvRay(i,V),T=PvT(i); float day=_PaveDay.x; bool bas=i.color.b>.5;
  float3 S=float3(sz.x+1.4+k*1.6,2.95,3.4+k2*2),hp; int f=PvBox(q,d,S,float2(.5+k3*.9,.18),hp); float3 wall=lerp(float3(.62,.58,.5),float3(.5,.56,.58),k2); if(k>.8) wall=float3(.36,.18,.13); if(k3>.86) wall=float3(.2,.27,.24);
  float3 c=f==0?wall*.9:f==1?float3(.2,.115,.06)*(.75+.5*H1(floor(hp.x*9),floor(hp.z*1.1))):f==2?float3(.72,.70,.66):wall; if(f==3){ float2 g=float2(hp.x/S.x,hp.y),e=abs(g-float2(.3+k*.35,1.62)); if(e.x<.13&&e.y<.33) c=lerp(float3(.09,.07,.05),float3(.5,.36,.2)*k3+.05,step(e.x,.115)*step(e.y,.28)); if(g.x>.68&&g.y<2.05&&k2>.4) c=float3(.23,.15,.09); if(g.y<.12) c*=1.3; } if(f==0&&hp.y<1.9&&hp.z>1.2&&hp.z<2.6&&k2<.55) c=lerp(float3(.12,.07,.04),float3(.30,.17,.12)*H1(floor(hp.z*28),floor(hp.y*3.2)),step(.08,frac(hp.y*3.2)));
  float fall=exp(-hp.z*.62)*.75+.05; float lit=step(.88-.55*_PaveDay.y,k3); glow=c*(fall*day*day*1500+lit*(700*day*day+60*_PaveDay.y)*float3(1,.78,.5)*(1.25-.12*hp.z)); float2 ld=hp.xy-float2(S.x*.5,2.45); if(lit>0&&f==3) glow+=float3(1,.8,.5)*(300+3600*day*day)*exp(-dot(ld,ld)*60)*(.25+_PaveDay.y);
  // curtains hang just inside and take the daylight themselves
  float2 cp=q+d.xy/d.z*.14; float u=cp.x/sz.x,fo=No(float2(cp.x*.9+k*7,k2+cp.y*.02)).g,fold=.62+.55*fo+.12*sin(cp.x*(60+k*50)+fo*7); float cov=0; float3 cc=float3(.60,.57,.50); int kind=(int)(k*8);
  if(kind<3){ cov=.62+.25*fold; if(kind==2) cov*=step(cp.y,sz.y*(.55+.2*k2)); } else if(kind<5){ cov=smoothstep(.02,-.02,.5-abs(u-.5)-.16-.07*sin(cp.y*1.3+k*5))*.97; cc=k3<.3?float3(.42,.16,.12):k3<.5?float3(.2,.26,.3):float3(.62,.55,.42); } else if(kind==5){ float e=sz.y*(.35+.5*k2); cov=step(e,cp.y)*.96; fold=.86+.1*step(.5,frac(cp.y*18)); }
  if(bas) cov=max(cov,.8*step(cp.y,sz.y*.55)); cov=saturate(cov); s.baseColor=cc*fold*cov*.66; glow*=1-cov*.9;
  float dirt=No(q*.5+k*3).r; s.baseColor+=.012*dirt; s.metallic=0; s.perceptualSmoothness=lerp(.87,.82,saturate(dirt*1.6-.6)); s.ambientOcclusion=1; s.specularOcclusion=1;
  // old panes: each leans a little, and is not quite flat
  float2 pane=float2(floor(q.x/sz.x*2),floor(q.y/sz.y*3)); float2 w=(No(q*.17+k*5).rg-.5)*.030+float2(H1(pane+id)-.5,H1(pane.yx+id*3.)-.5)*.034; s.normalWS=normalize(i.tangentToWorld[2]+T*w.x+float3(0,1,0)*w.y); }
#endif

#if defined(_PAVE_BOUTIQUE)
void Boutique(FragInputs i,float3 V,inout SurfaceData s,out float3 glow){ int id=PvId(); int lab=(id>>4)&15; float k=H1(id,2.3),k2=H1(id,7.9); float2 q=i.texCoord0.xy,sz=max(i.texCoord1.xy,.4); float3 d=PvRay(i,V),T=PvT(i); float2 cell=float2(lab&3,3-(lab>>2));
  float3 S=float3(sz.x+1.6,3.25,4.4+k*2),hp; int f=PvBox(q,d,S,float2(.8,.5),hp); float on=k2<.86?1:.12; float3 wall=lerp(float3(.66,.62,.55),PvPaint[id&15]*1.6+.06,.35*k),c; float2 g;
  if(f==1){ g=floor(hp.xz/.33); c=lerp(float3(.30,.27,.23),float3(.12,.11,.10),fmod(abs(g.x+g.y),2)*step(.5,k)); c*=.9+.2*H1(g); } else if(f==2){ c=float3(.6,.58,.54); float2 r=frac(hp.xz/float2(1.15,1.3))-.5; float a=dot(r,r); c+=float3(1,.86,.66)*(smoothstep(.012,.004,a)*26+exp(-a*30)*1.1)*on; } else { float2 w=f==3?float2(hp.x/2.4,hp.y/2.45):float2(hp.z/2.4+.37,hp.y/2.45); c=wall; if(w.y<1){ float4 a=SAMPLE_TEXTURE2D_GRAD(_PaveShop,s_trilinear_repeat_sampler,float2((frac(w.x)+cell.x)*.125+.5,(saturate(w.y)*.98+.01+cell.y)*.25),ddx(q)*.09,ddy(q)*.12); c=lerp(c*.6,a.rgb,a.a); } }
  float E=((165+260*k)*on+190*exp(-hp.z*.7))*(.25+9.8*_PaveDay.x*_PaveDay.x); glow=c*E*float3(1,.90,.76)*lerp(1,.72,saturate(hp.z/S.z));
  // goods in the window, on a shelf half a metre deep
  // a counter across the shop, with a lit top
  { float3 o=float3(clamp(q+float2(.8,.5),.02,S.xy-.02),0),lo=float3(S.x*(.12+.2*k),0,2.1),hi=float3(S.x*(.62+.3*k2),1.02,2.75),iv=1/(abs(d)<1e-4?1e-4:d),a=(lo-o)*iv,b=(hi-o)*iv,mn=min(a,b),mx=max(a,b); float t0=max(mn.x,max(mn.y,mn.z)),t1=min(mx.x,min(mx.y,mx.z)); if(t0>0&&t0<t1){ float3 h=o+d*t0; float3 w=t0==mn.y?float3(.55,.50,.42):lerp(float3(.20,.115,.06),PvPaint[(id+5)&15]*1.3+.03,step(.5,k2))*(frac(h.x*2.2)<.03?.5:1); glow=w*E*float3(1,.90,.76)*(t0==mn.y?1.15:.62); } }
  // six cuts through the goods give them sides; the ones behind are in the shade of the first
#if 1
  float2 gx=ddx(q)*.061,gy=ddy(q)*.122; [loop] for(int j=0;j<7;j++){ float2 p1=q+d.xy/d.z*(.20+.030*j),a1=float2(p1.x/2.05+k*.31,(p1.y-.02)/2.05); if(p1.x<-.3||p1.x>sz.x+.3||a1.y<0||a1.y>.995) continue; float4 a=SAMPLE_TEXTURE2D_GRAD(_PaveShop,s_trilinear_repeat_sampler,float2((clamp(frac(a1.x),.004,.996)+cell.x)*.125,(a1.y+cell.y)*.25),gx,gy); if(a.a>.5){ glow=a.rgb*((55+2000*_PaveDay.x*_PaveDay.x)*on+3200*saturate(1.1-p1.y*.18)*_PaveDay.x)*(j==0?1:.52-.03*j); break; } }
#else
  float2 p1=q+d.xy/d.z*.30; float2 a1=float2(p1.x/2.05+k*.31,(p1.y-.02)/2.05); if(p1.x>-.3&&p1.x<sz.x+.3&&a1.y>0&&a1.y<.995){ float4 a=SAMPLE_TEXTURE2D_GRAD(_PaveShop,s_trilinear_repeat_sampler,float2((clamp(frac(a1.x),.004,.996)+cell.x)*.125,(a1.y+cell.y)*.25),ddx(q)*.061,ddy(q)*.122); float3 lt=a.rgb*((55+2000*_PaveDay.x*_PaveDay.x)*on+3200*saturate(1.1-p1.y*.18)*_PaveDay.x); glow=lerp(glow,lt,a.a); }
#endif
  s.metallic=0; s.perceptualSmoothness=.87; s.ambientOcclusion=1; s.specularOcclusion=1; float sm=No(q*.6+k*4).r; s.baseColor=.012+saturate(sm-.55)*.05+exp(-q.y*9)*.02; float2 w2=(No(q*.08+k*5).rg-.5)*.012; s.normalWS=normalize(i.tangentToWorld[2]+T*w2.x+float3(0,1,0)*w2.y); }
#endif

#if defined(_PAVE_BOIS) // painted joinery: uv in metres. _Pv.y: 0 colour from the id, 1 keep the material's colour
void Bois(FragInputs i,inout SurfaceData s){ int id=PvId(); float3 P=GetAbsolutePositionWS(i.positionRWS); float2 q=i.texCoord0.xy; float4 n=No(q*.37+P.xz*.03),n2=No(q*float2(2.7,.21)+.4); float3 c=_Pv.y>.5?s.baseColor:PvPaint[id&15]; c*=.90+.18*n.r; float worn=smoothstep(.66,.80,n.r*.6+n2.g*.5),dust=saturate(i.tangentToWorld[2].y)*.7+n.g*.10; c=lerp(c,c*1.35+float3(.05,.045,.04),worn*.35); c=lerp(c,float3(.20,.185,.16),dust*.35); s.baseColor=c; s.perceptualSmoothness=lerp(s.perceptualSmoothness*(.86+.2*n.b),.18,saturate(worn*.5+dust*.6)); float2 g=(n2.rg-.5)*.03; s.normalWS=normalize(s.normalWS+float3(g.x,0,g.y)); }
#endif

#if defined(_PAVE_BANNE) // awning canvas: stripes in metres, sun-bleached, stained at the hem
void Banne(FragInputs i,inout SurfaceData s){ int id=PvId(); float4x4 m=GetObjectToWorldMatrix(); float wx=length(float3(m._m00,m._m10,m._m20)); float2 q=float2(i.texCoord0.x*wx,i.texCoord0.y); float3 a=PvPaint[id&15],b=((id>>4)&1)?float3(.62,.58,.50):a; float w=.17,fx=fwidth(q.x)/w*.5,e=abs(frac(q.x/(2*w))-.5)*2,sg=smoothstep(.5-fx,.5+fx,e); float3 c=lerp(a*1.1+.012,b,sg); float4 n=No(q*float2(.6,.13)+(id&63)*.21); c=lerp(c,dot(c,.33)*1.2+.05,.12+.25*n.r*n.r); c*=1-.38*smoothstep(.6,1.6,q.y)*n.g-.14*smoothstep(.55,.8,n.r); s.baseColor=c; s.perceptualSmoothness=.12; float2 g=(No(q*float2(.35,.12)+.3).rg-.5)*.16; s.normalWS=normalize(s.normalWS+float3(g.x,0,g.y)); }
#endif

#if defined(_PAVE_TOIT) // zinc sheets and slates, each its own age. _Pv.y 0 zinc, 1 slate
void Toit(FragInputs i,inout SurfaceData s){ float2 q=i.texCoord0.xy; float3 P=GetAbsolutePositionWS(i.positionRWS); float4 n=No(P.xz*.021+P.y*.013),r=No(float2(q.x*.8,q.y*.05)+n.a),f=No(q*.4); if(_Pv.y<.5){ float id=floor(q.x/.65),row=floor(q.y/2.+H1(id,3)*.9),t=H1(id+floor(P.x/6)*7,row+floor(P.z/6)*5); float e=min(frac(q.x/.65),1-frac(q.x/.65))*.65; float3 c=float3(.27,.29,.315)*(.80+.42*t); c=lerp(c,float3(.44,.455,.46),smoothstep(.55,.85,r.g)*.45); c=lerp(c,float3(.10,.095,.09),smoothstep(.60,.85,f.r*.5+n.r*.55)*.6); c*=1-.45*(1-smoothstep(.012,.04+fwidth(q.x),e))*saturate(.05/max(fwidth(q.x),1e-4)); s.baseColor=c; s.metallic=.35; s.perceptualSmoothness=.42+.16*t-.12*r.g; } else { float l=dot(s.baseColor,.333)/max(_Pv.x,.01); float3 c=float3(.082,.089,.104)*l; c=lerp(c,c*float3(1.5,1.45,1.2)+.012,smoothstep(.55,.8,n.r*.6+f.g*.4)*.55); s.baseColor=c; } }
#endif

#if defined(_PAVE_SOL) // ground: vertex colour r gutter side, g leaves, b damp, a parking oil
void Sol(FragInputs i,inout SurfaceData s){ float3 P=GetAbsolutePositionWS(i.positionRWS); float2 q=P.xz; float4 v=min(min(i.color.r,i.color.g),min(i.color.b,i.color.a))>.99?0:i.color,n0=No(q*.017),n1=No(q*.083+.3),n2=No(q*.47); float up=saturate(i.tangentToWorld[2].y*3-2); if(up<=0){ s.baseColor*=.8+.2*n1.r; return; }
  float L=1.1+(n0.r-.5)*.30+(n1.r-.5)*.16; float3 c=s.baseColor*L; c=lerp(c,c*float3(1.04,1,.93),n0.g);
  float grime=saturate(v.r*(.45+.8*n1.g)); c*=1-grime*.30; c=lerp(c,float3(.12,.105,.085),grime*smoothstep(.45,.75,n2.r)*.35);
  float oil=saturate(v.a*smoothstep(.52,.72,No(q*.29+.17).r+.10*n2.g)); c*=1-oil*.62; float sp=smoothstep(.66,.86,No(q*.19+.6).r+.10*n2.r)*.16; c*=1-sp;
  float wet=v.b*1.5-1+n1.r*1.1+n2.r*.12; wet=smoothstep(.30,.62,wet)*saturate(v.b*4); c*=1-wet*.52; s.perceptualSmoothness=saturate(s.perceptualSmoothness+oil*.28+sp*.05); s.perceptualSmoothness=lerp(s.perceptualSmoothness,.88,wet); s.normalWS=normalize(lerp(s.normalWS,float3(0,1,0),wet*.75)); s.baseColor=c;
  // fallen leaves, one try per small cell
  if(v.g>.02){ float cs=.26; float2 cp=q/cs,ci=floor(cp); float r=H1(ci),d=v.g*(.35+2.6*n1.b*n0.g); if(r<d*.8){ float a=H1(ci+7.7)*6.283,sc=.30+.22*H1(ci+3.1); float2 z=frac(cp)-.5-(float2(H1(ci+1.3),H1(ci+2.9))-.5)*.4,o=float2(z.x*cos(a)-z.y*sin(a),z.x*sin(a)+z.y*cos(a))/sc; if(max(abs(o.x),abs(o.y))<.5){ float k=floor(H1(ci+5.5)*3.99); float4 g=SAMPLE_TEXTURE2D_GRAD(_PaveLeaf,s_trilinear_repeat_sampler,float2(k*.25+.125,.5)+o*float2(.24,.96),ddx(q)/cs/sc*.25,ddy(q)/cs/sc*.25); float m=smoothstep(.35,.6,g.a); s.baseColor=lerp(s.baseColor,g.rgb*(.6+.7*H1(ci+9.1)),m); s.perceptualSmoothness=lerp(s.perceptualSmoothness,.3,m); } } } }
#endif

#if defined(_PAVE_RIDEAU) // steel shutter: galvanised or painted, most of them written on
void Rideau(FragInputs i,inout SurfaceData s){ int id=PvId(); float2 q=i.texCoord0.xy; float k=H1(id,4.4),k2=H1(id,8.8); float4 n=No(q*.3+k*3); float3 c=k<.45?float3(.36,.37,.38):k<.75?float3(.55,.53,.48):PvPaint[id&15]*1.5+.02; float l=dot(s.baseColor,.333)/max(_Pv.x,.02); c*=l*(.85+.3*n.r); c=lerp(c,c*.45,exp(-q.y*2.2)*.8); s.metallic=k<.45?.55:0; for(int j=0;j<2;j++){ float r=H1(id,j*3.1+.7); if(r<.9){ float w=(j?1.15:1.9)*(.8+.4*k2); float2 z=(q-float2(.06+(j?.45:0)*k,.25+.75*k2*j))/float2(w,w*.62); if(z.x>0&&z.x<1&&z.y>0&&z.y<1){ float t=floor(frac(r*57.3)*16); float4 g=SAMPLE_TEXTURE2D_GRAD(_PaveTag,s_trilinear_repeat_sampler,(float2(fmod(t,4),floor(t/4))+clamp(z,.01,.99))/4,ddx(q)*.25/w,ddy(q)*.4/w); c=lerp(c,g.rgb*(.8+.2*l),g.a*.93); s.metallic*=1-g.a; } } } s.baseColor=c; s.perceptualSmoothness=.42-.15*n.r; }
#endif

#if defined(_PAVE_FEUILLE) // foliage: every tree its own green, dusty and dark inside the crown
void Feuille(FragInputs i,inout SurfaceData s){ float4x4 m=GetObjectToWorldMatrix(); float2 o=floor(GetAbsolutePositionWS(float3(m._m03,m._m13,m._m23)).xz*.5); float k=H1(o),k2=H1(o+17); float3 P=GetAbsolutePositionWS(i.positionRWS); float4 n=No(P.xz*.19+P.y*.11); float g=dot(s.baseColor,float3(.3,.6,.1)); float3 c=lerp(s.baseColor,g*float3(.86,1.06,.42),.25); float3 L=mul((float3x3)GetWorldToObjectMatrix(),P-GetAbsolutePositionWS(float3(m._m03,m._m13,m._m23))); s.ambientOcclusion*=lerp(.45,1,smoothstep(.8,4.2,length(L.xz)+max(0,L.y-9)*.6)); c*=lerp(float3(.80,.90,.80),float3(1.08,1,.72),k)*(.92+.26*k2); c=lerp(c,c*float3(1.5,1.18,.6),smoothstep(.70,.86,n.r)*.5*k); s.baseColor=c*1.12; s.perceptualSmoothness=.34+.2*n.g; }
#endif
#endif

void GetSurfaceAndBuiltinData(FragInputs input,float3 V,inout PositionInputs posInput,out SurfaceData s,out BuiltinData b){
  PaveBase(input,V,posInput,s,b);
#if defined(PAVE_ON)
#if defined(_PAVE_MUR)
  { int k=PvId(); if(k>0){ k-=1; Mur(input,s,k&31,0,input.color.g,2.8,0,input.texCoord0.xy+(k>>5)*.37); } else Mur(input,s,(int)(input.color.r*255+.5),input.color.b,input.texCoord1.y,input.texCoord1.x,(int)(input.color.a*255+.5),input.texCoord0.xy); }
#elif defined(_PAVE_VERRE)
  float3 glow; Verre(input,V,s,glow); b.emissiveColor=clamp(glow,0,60000);
#elif defined(_PAVE_BOUTIQUE)
  float3 glow; Boutique(input,V,s,glow); b.emissiveColor=clamp(glow,0,60000);
#elif defined(_PAVE_BOIS)
  Bois(input,s);
#elif defined(_PAVE_BANNE)
  Banne(input,s);
#elif defined(_PAVE_TOIT)
  Toit(input,s);
#elif defined(_PAVE_SOL)
  Sol(input,s);
#elif defined(_PAVE_RIDEAU)
  Rideau(input,s);
#elif defined(_PAVE_FEUILLE)
  Feuille(input,s);
#elif defined(_PAVE_TEINTE)
  s.baseColor=input.color.rgb*input.color.rgb;
#endif
#endif
}
