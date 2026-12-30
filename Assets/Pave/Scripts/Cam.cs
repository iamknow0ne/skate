using UnityEngine;
namespace Pave {
// The filmer: rolls behind him, low and close, a little on his toe side so board and shoes are open to the lens. He sees walls and trees coming and moves in time, so nothing pops; the only cuts are resets.
[DefaultExecutionOrder(100)] public class Cam : MonoBehaviour { public static Cam I; public static float Lens; public static bool steady; public static float Stop=6.3f; public int mode; public void Cut(){ snap=true;
#if !PAVE_WEB
    Sky.Cut();
#endif
  }
  Camera c; Skate s; bool snap=true,wasAir,wasBail,focusOn; float dt,yw,ywV,yT=.34f,wait,Y,YV,aY,aV,y0,spd,spdV,act,actV,tr,trV,bl,blV,side=1,sideV,turn,turnV,yo,yoV,eo,eoV,L_,LV,lift,liftV,fov=54,fovV,b,bv,trauma,roll,rollV,soft; int wi; Vector3 pa,pb,err,fs,fsV,nud,nudV,upS=Vector3.up;
  // filmer, further back, fisheye: distance, height, sideways, field of view
  static readonly float[] D={2.42f,4.1f,1.42f},H={.68f,1.7f,.40f},W={.60f,.6f,.55f},V={50,52,92}; const int G=1<<L.Ground,GP=(1<<L.Ground)|(1<<L.Prop);
  static readonly Vector2[] wk={new Vector2(0,0),new Vector2(16,0),new Vector2(-16,0),new Vector2(34,0),new Vector2(-34,0),new Vector2(58,0),new Vector2(-58,0),new Vector2(0,16),new Vector2(0,32),new Vector2(0,50),new Vector2(26,24),new Vector2(-26,24)}; static readonly RaycastHit[] hs=new RaycastHit[12]; static readonly Collider[] co=new Collider[12];
  void Awake(){ I=this; c=GetComponent<Camera>(); }
  // critically damped springs worked out exactly; Unity's own SmoothDamp stops dead when it would pass its target, and that shows as a pop
  float S(float x,float to,ref float v,float T){ if(snap){ v=0; return to; } float w=2/T,e=Mathf.Exp(-w*dt),d=x-to,q=(v+w*d)*dt; v=(v-w*q)*e; return to+(d+q)*e; } Vector3 S3(Vector3 x,Vector3 to,ref Vector3 v,float T)=>new Vector3(S(x.x,to.x,ref v.x,T),S(x.y,to.y,ref v.y,T),S(x.z,to.z,ref v.z,T));
  float SA(float x,float to,ref float v,float T){ if(snap){ v=0; return to; } float d=Mathf.Clamp(Mathf.DeltaAngle(x,to),-130*T,130*T); return S(x,x+d,ref v,T); }
  // his path without the small jumps contact makes: they go into err and fade out
  void FixedUpdate(){ var k=Skate.I; if(!k||!City.ready) return; pa=pb; pb=k.pos; var d=pb-pa; if(d.sqrMagnitude>1){ pa=pb; return; } if(k.st==St.Bail||k.frozen) return; d-=k.vel*Time.fixedDeltaTime; d.y=0; if(d.sqrMagnitude>.0009f){ pa+=d; err-=d; } }
  void Hit(float v){ float k=Mathf.Clamp01((v-1.2f)/6); trauma=Mathf.Max(trauma,k); bv-=.9f*k; }
  static bool Thin(Collider k){ if(k is MeshCollider) return false; var z=k.bounds.size; return Mathf.Max(z.x,z.z)<.6f; }
  static bool thin; // set when a trunk or a post stands in the line
  static float Near(int n,float len){ float m=len; for(int i=0;i<n;i++){ if(hs[i].distance<=0) continue; if(Thin(hs[i].collider)) thin=true; else m=Mathf.Min(m,hs[i].distance); } return m; }
  public static float Clear(Vector3 o,Vector3 d,float len,float r=.2f){ thin=false; float a=Near(Physics.RaycastNonAlloc(o,d,hs,len+r,GP),len+r)-r; return Mathf.Max(0,Mathf.Min(a,Near(Physics.SphereCastNonAlloc(o,r,d,hs,len,GP),len))); }
  static Vector3 Dir(float yaw,float p0,Vector3 l){ var h=Quaternion.Euler(0,yaw,0)*new Vector3(l.x,0,l.z).normalized; return h*Mathf.Cos(p0)+Vector3.up*Mathf.Sin(p0); }
  void LateUpdate(){ if(!City.ready||!Skate.I||!Rider.I||Rider.I.root==null) return; if(Replay.on){ Replay.Film(c); return; } dt=Time.deltaTime; if(dt<=0) return; if(s!=Skate.I){ s=Skate.I; s.OnLand+=()=>Hit(s.impact); s.OnBail+=w=>Hit(Mathf.Max(3.5f,s.speed)); pa=pb=s.pos; snap=true; } Replay.Grab(); if(snap){ pa=pb=s.pos; err=Vector3.zero; }
    int m=mode; bool tall=c.aspect<1,bail=s.st==St.Bail,air=s.st==St.Air; RaycastHit h; var raw=Vector3.Lerp(pa,pb,Mathf.Clamp01((Time.time-Time.fixedTime)/Time.fixedDeltaTime)); var v=s.vel; var hv=new Vector3(v.x,0,v.z);
    // ---------- where he is
    err*=Mathf.Exp(-6*dt); var a=raw+err; if(bail){ var f=Rider.I.Focus; if(!wasBail){ fs=a; fsV=s.bailV; fsV.y=0; } else fs=S3(fs,new Vector3(f.x,fs.y,f.z),ref fsV,.26f); a=fs; a.y=Physics.Raycast(f+Vector3.up*.3f,Vector3.down,out h,4,G)?h.point.y:f.y-.3f; hv=Vector3.zero; } wasBail=bail;
    if(air&&!wasAir) y0=snap?a.y:Y; wasAir=air; bool hop=air&&!s.vert; float yt=!hop?a.y:a.y>y0?Mathf.Lerp(y0,a.y,.45f):a.y+Mathf.Min(0,v.y)*.09f; Y=S(Y,yt,ref YV,bail?.3f:hop?.19f:.14f); aY=S(aY,yt,ref aV,bail?.22f:.11f); a.y=Y;
    // ---------- which way the filmer rolls. On a wall his speed turns over: the camera keeps its side, backs away as he comes down, and only swings round once he rolls off on the flat
    float sp=hv.magnitude,ty=yw,T=.8f; bool steep=s.vert||s.st!=St.Air&&s.st!=St.Bail&&s.wall<=0&&(s.InBowl||s.Up.y<.9f); if(snap){ var q=sp>.7f?hv:s.Fwd; ty=Mathf.Atan2(q.x,q.z)*Mathf.Rad2Deg; }
    else if(sp>.6f){ float hd=Mathf.Atan2(hv.x,hv.z)*Mathf.Rad2Deg; if(Mathf.Abs(Mathf.DeltaAngle(yw,hd))>100){ if(steep) wait=.5f; else if(s.st==St.Roll) wait-=dt; if(wait<=0){ ty=hd; T=.95f; } } else { wait=.5f; if(!steep||sp>1.4f){ ty=hd; T=steep?.6f:air?.55f:.34f; } } }
    else if(sp<.4f&&s.st==St.Roll&&!steep){ float hd=Mathf.Atan2(s.Fwd.x,s.Fwd.z)*Mathf.Rad2Deg; if(Mathf.Abs(Mathf.DeltaAngle(yw,hd))<100) ty=hd; } yT=snap?T:Mathf.MoveTowards(yT,T,dt*.9f); if(ty==yw&&!snap){ yw+=ywV*dt; ywV*=Mathf.Exp(-5*dt); } else yw=SA(yw,ty,ref ywV,yT); turn=S(turn,Mathf.Clamp(ywV/75,-1,1),ref turnV,.3f);
    // ---------- the rig
    tr=S(tr,steep?1:0,ref trV,steep?.28f:.6f); bl=S(bl,bail?1:0,ref blV,.35f); act=S(act,!bail&&(s.fl.loading||s.wind>=0||s.st!=St.Roll||s.landT<.45f)?1:0,ref actV,actV>.01f||s.fl.loading?.24f:.5f); side=S(side,s.Mir?-1:1,ref sideV,1.1f); spd=S(spd,bail?0:s.speed,ref spdV,.45f); float k=Mathf.Clamp01(spd/7); bool wide=m==2; var l=new Vector3((W[m]+(wide?0:act*.52f))*side,H[m]-.75f+(tall&&!wide?.24f:0)+(wide?0:tr*.35f+bl*.35f-act*.10f),-(D[m]*(tall&&!wide?1.34f:1)+(wide&&tall?.45f:0)+k*(wide?.12f:.62f)-(wide||tall?0:act*.36f)+tr*(wide?.5f:.9f)+bl*.5f)); float len=l.magnitude,p0=Mathf.Asin(l.y/len);
    upS=snap?Vector3.up:Vector3.Slerp(upS,s.st==St.Bail?Vector3.up:s.Up,1-Mathf.Exp(-6*dt)); var bodyUp=Vector3.Slerp(Vector3.up,upS,tr); var o=a+bodyUp*.75f;
    // ---------- look around: a dozen places to stand, tried where he will be in a third of a second
    var go=hv; float reach=sp*.45f; if(sp>.3f&&Physics.SphereCast(o,.15f,hv/sp,out h,reach+.3f,GP)) go*=Mathf.Clamp01((h.distance-.15f)/Mathf.Max(.01f,reach)); var foot=raw+err+bodyUp*.16f; int bi=wi; float bc=1e9f; for(int i=0;i<wk.Length;i++){ var dw=Dir(yw+wk[i].x,p0+wk[i].y*Mathf.Deg2Rad,l); float fr=Clear(o+go*.3f,dw,len)/len; float cost=Mathf.Abs(wk[i].x)*.006f+wk[i].y*.007f+(1-fr)*2.2f+(thin?.3f:0)+(i==wi?0:.12f); if(Physics.Linecast(foot,o+dw*len,GP)) cost+=.45f; if(cost<bc){ bc=cost; bi=i; } } wi=bi; yo=SA(yo,wk[wi].x,ref yoV,.5f); eo=S(eo,wk[wi].y,ref eoV,.42f);
    var d=Dir(yw+yo,p0+eo*Mathf.Deg2Rad,l); float now=Clear(o,d,len),lim=now; for(int i=1;i<5;i++){ float t_=i*.11f; lim=Mathf.Min(lim,Mathf.Max(.5f,Clear(o+go*t_,d,len)-(.03f+.05f*i))+3.2f*t_); } if(now>=len-.001f&&lim>len-.02f) lim=len; L_=S(L_,lim,ref LV,lim<L_?.08f:.5f); if(L_>now){ L_=now; LV=Mathf.Min(LV,0); } L_=Mathf.Max(L_,.5f); var p=o+d*L_;
    // trunks and posts: he steps aside for them
    var push=Vector3.zero; var ahead=p+nud+go*.16f; int n=Physics.OverlapSphereNonAlloc(ahead,.9f,co,1<<L.Prop); for(int i=0;i<n;i++) if(Thin(co[i])){ var aw=ahead-co[i].bounds.center; aw.y=0; float r_=Mathf.Max(co[i].bounds.extents.x,co[i].bounds.extents.z),g=aw.magnitude-r_; if(sp>1){ var f=hv/sp; var lat=aw-f*Vector3.Dot(aw,f); if(lat.sqrMagnitude<.0025f) lat=Vector3.Cross(Vector3.up,f)*side; aw=lat; } push+=aw.normalized*Mathf.Clamp(.9f-g,0,.8f)*.75f; } nud=S3(nud,Vector3.ClampMagnitude(push,.9f),ref nudV,push==Vector3.zero?.4f:.13f); if(nud.sqrMagnitude>.0004f){ p+=nud; var e=p-o; float q=e.magnitude; p=o+e/q*Mathf.Min(q,Clear(o,e/q,q)); }
    n=Physics.OverlapSphereNonAlloc(p,.16f,co,1<<L.Prop); for(int i=0;i<n;i++) if(Thin(co[i])){ var aw=p-co[i].bounds.center; aw.y=0; float r_=Mathf.Max(co[i].bounds.extents.x,co[i].bounds.extents.z)+.16f; if(aw.magnitude<r_&&aw.sqrMagnitude>1e-6f) p+=aw.normalized*(r_-aw.magnitude); }
    // the ground under the lens, now and a moment ahead
    float clr=wide?.13f:.24f,n0=0,n1=0; if(Physics.Raycast(p+Vector3.up*.55f,Vector3.down,out h,1.6f,G)&&h.normal.y>.3f) n0=h.point.y+clr-p.y; if(Physics.Raycast(p+go*.2f+Vector3.up*.55f,Vector3.down,out h,1.6f,G)&&h.normal.y>.3f) n1=h.point.y+clr-p.y; lift=S(lift,Mathf.Max(0,Mathf.Max(n0,n1)),ref liftV,.1f); lift=Mathf.Max(Mathf.Max(0,lift),n0-(clr-.08f)); p.y+=lift;
    // ---------- hands: breathing, the knock of a landing
    for(int i=0;i<3;i++){ bv+=(-400*b-18*bv)*dt/3; b+=bv*dt/3; } trauma=Mathf.MoveTowards(trauma,0,dt*1.5f); float t=Time.time,hh=steady?0:1,q2=trauma*trauma*1.7f*hh; float N(float f,float z)=>Mathf.PerlinNoise(t*f,z)-.5f; float amp=(.35f+.45f*k)*hh; p+=new Vector3(N(.7f,3.1f),N(.9f,7.7f),N(.6f,5.3f))*(.016f+.014f*k)*hh; p.y+=b*hh;
    // ---------- framing: board in the lower third with air above for the jump, him a little to the side, room on the side he turns to
    float fw=V[m]+k*(wide?3:8)-(wide?0:act*1.5f); if(tall) fw=wide?100:Mathf.Min(84,2*Mathf.Rad2Deg*Mathf.Atan(Mathf.Tan(18*Mathf.Deg2Rad)/c.aspect)); fov=S(fov,fw,ref fovV,.4f); float tan=Mathf.Tan(fov*Mathf.Deg2Rad/2),vy=Mathf.Lerp(tall?.42f:wide?.36f:.385f-act*.04f,.5f,tr),vx=wide?.5f:.5f-(tall?.35f:1)*(.05f*side+.07f*turn); var tg=new Vector3(a.x,aY,a.z)+bodyUp*Mathf.Lerp(wide?.5f:.66f-act*.08f,.34f,bl); roll=S(roll,bail||steep?0:Mathf.Clamp(-s.lean*.16f,-3.2f,3.2f),ref rollV,.22f);
    var rot=Quaternion.LookRotation(tg-p,Vector3.up)*Quaternion.Euler(Mathf.Atan((vy-.5f)*2*tan)*Mathf.Rad2Deg,-Mathf.Atan((vx-.5f)*2*tan*c.aspect)*Mathf.Rad2Deg,0)*Quaternion.Euler(N(1.1f,11)*amp+N(12,21)*q2,N(.9f,13)*amp+N(13,23)*q2,roll+N(.6f,17)*amp*1.6f+N(11,25)*q2); transform.SetPositionAndRotation(p,rot); c.fieldOfView=fov;
    // ---------- glass: the street behind goes a little soft when he stands or the lens is very near
    soft=Mathf.MoveTowards(soft,Cfg.quality>0&&!wide&&(spd<1.2f||L_<1.7f)?1:0,snap?1:dt*.7f); if(soft>.01f){ Sky.Focus(c,(tg-p).magnitude); c.aperture=22*Mathf.Pow(Stop/22,soft*soft*(3-2*soft)); focusOn=true; } else if(focusOn||snap){ Sky.Focus(c,0); focusOn=false; }
    float ln=snap?(wide?1:0):Mathf.MoveTowards(Lens,wide?1:0,dt*2.5f); if(ln!=Lens||snap){ Lens=ln; Sky.Lens(ln); } snap=false; } }
}
