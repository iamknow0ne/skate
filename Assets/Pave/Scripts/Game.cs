using UnityEngine; using UnityEngine.InputSystem; using System; using System.Collections.Generic; using System.Linq;
namespace Pave {
public class Goal { public string id,text; public Func<string,int,bool> ok; public bool done; }
public enum Mode { Title,Free,Session,End }
// Modes, scoring, places and goals. Title, play, pause and restart all happen in the one scene.
public static partial class Game { static Skate s; public static readonly List<Goal> goals=new List<Goal>(); public static readonly List<KeyValuePair<string,Vector4>> spots=new List<KeyValuePair<string,Vector4>>(); public static bool paused; static float bailT; public static string bailWhy;
  public static Mode mode=Mode.Title; public static bool timed,live; public static int spot; static int parkN; // live: the first frame can be shown
  static bool In(float x,float z,float r){ var p=Skate.I.pos; return (new Vector2(p.x-x,p.z-z)).sqrMagnitude<r*r; } static bool Has(string n,params string[] k)=>k.Any(q=>n.IndexOf(q,StringComparison.OrdinalIgnoreCase)>=0);
  static void G(string id,string t,Func<string,int,bool> f){ goals.Add(new Goal{id=id,text=t,ok=f,done=PlayerPrefs.GetInt("g_"+id,0)==1}); }
  public static void Begin(Skate k){ s=k; goals.Clear(); spots.Clear(); G("ollie","Land an ollie",(n,p)=>Has(n,"ollie")); G("kick","Land a kickflip on the square",(n,p)=>Has(n,"kickflip")&&In(0,0,130)); G("steps","Ollie or flip down the six steps of the terrace",(n,p)=>In(-12,72,34)&&s.LastDrop>.55f); G("gradin","Grind or slide a terrace step",(n,p)=>Has(n,"50-50","5-0","grind","slide")&&In(-15,64,36)); G("ring","Grind the round bench of the statue",(n,p)=>Has(n,"50-50","5-0","grind","slide")&&In(0,0,12)); G("bench","Grind a boulevard bench",(n,p)=>Has(n,"50-50","5-0","grind","slide")&&s.pos.y-s.GroundY>.3f&&s.pos.y-s.GroundY<.62f&&!In(0,0,12)); G("tre","Land a 360 flip",(n,p)=>Has(n,"360 flip")); G("manual","Hold a manual for two seconds",(n,p)=>Has(n,"manual")&&p>=120); G("bridge","Skate over a canal footbridge",(n,p)=>false); G("line","Land five tricks in one line",(n,p)=>lineN>=5);
    S("Place de la République",24,-14,345); S("Terrace steps",-24,44,42); S("Statue bench",-19,-7,75); S("Boulevard de Magenta",-144,259,150); S("Quai de Valmy",143,300,153); S("Quai de Jemmapes",226,259,333); S("Rue Yves Toudic",55,171,147); S("Rue du Faubourg du Temple",179,100,65); parkN=spots.Count; foreach(var q in Park.Spots){ string n=q.name.StartsWith("Park ")?q.name.Substring(5):q.name; S(n=="Skatepark"?n:"Skatepark, "+char.ToLower(n[0])+n.Substring(1),q.pos.x,q.pos.z,q.yaw); }
    best=PlayerPrefs.GetInt("best",0); bestLine=PlayerPrefs.GetInt("bestline",0); timed=PlayerPrefs.GetInt("timed",0)==1; Cam.I.mode=PlayerPrefs.GetInt("cam",0); Inp.easy=PlayerPrefs.GetInt("easy",1)==1;
    s.Trick+=Landed; s.OnBail+=Fell; if(!Cam.I.GetComponent<Stage>()) Cam.I.gameObject.AddComponent<Stage>(); live=true; Title(); }
  static void S(string n,float x,float z,float y){ spots.Add(new KeyValuePair<string,Vector4>(n,new Vector4(x,z,y,0))); } public static bool IsPark(int i)=>i>=parkN;

  // ---------- the score. A line is every trick he links by a manual, a grind or a quick next pop: the sum of its tricks times how many he landed clean. Rolling away clean for a moment banks it, a fall loses it
  public static int line,sum,mult,lineN,best,bestLine,score; public static float link; public const float LINK=1.5f; public static readonly List<string> names=new List<string>(); static readonly List<string> recent=new List<string>(); static readonly float[] Rep={1,.7f,.5f,.35f,.25f};
  public static int topLine,topMult,topSum,tricks; public static readonly List<string> topNames=new List<string>(); // the best line of this session
  public static string Plain(string n)=>n.EndsWith(" (sketchy)")?n.Substring(0,n.Length-10):n;
  static void Landed(string n,int p){ string k=Plain(n); bool sk=k.Length!=n.Length; int seen=0; foreach(var q in recent) if(q==k) seen++; recent.Add(k); if(recent.Count>12) recent.RemoveAt(0);
    float st=1; if(s.st==St.Roll&&s.landT<=0&&!sk){ if((s.flipN!=0||s.shuvN!=0)&&s.catchT>.06f&&s.catchT<2) st+=.2f; st+=Mathf.Min(.3f,s.airMax*.5f)+.2f*Mathf.InverseLerp(3,7,s.vel.magnitude); } // caught above the ground, height, speed
    int v=Mathf.Max(10,Mathf.RoundToInt((p+(k.Contains(" to ")?120:0))*Rep[Mathf.Min(seen,4)]*st/10)*10); sum+=v; lineN++; if(!sk||mult==0) mult=Mathf.Min(mult+1,12); names.Add(k); link=0; line=sum*mult; if(mode==Mode.Session) tricks++;
    Hud.I.Trick(k,v,sk); if(mode!=Mode.Title) foreach(var g in goals) if(!g.done&&g.ok(n,p)) Win(g); }
  static void Fell(string w){ bailT=0; bailWhy=w; int lost=line; Wipe(); Hud.I.Bail(w,lost); Sfx.I.Shot("clatter",.7f,s.pos); Replay.Note("clatter",.7f); }
  static void Wipe(){ line=sum=mult=lineN=0; link=0; names.Clear(); }
  static void Bank(){ if(lineN==0) return; bool top=line>bestLine; if(top){ bestLine=line; Keep("bestline",line); } if(mode==Mode.Session){ score+=line; if(line>topLine){ topLine=line; topMult=mult; topSum=sum; topNames.Clear(); topNames.AddRange(names); } } Hud.I.Banked(line,lineN,top&&lineN>1); Wipe(); }

  public static void Keep(string k,int v){ if(Inp.bot==null&&!Application.isBatchMode) PlayerPrefs.SetInt(k,v); } // scripted runs leave no records
  // ---------- modes
  public const float LEN=120; public static float left=LEN,over; public static bool begun,newBest; static float ease; public static Vector3 markP; public static bool marked;
  static void Fresh(){ s.frozen=false; Wipe(); recent.Clear(); score=tricks=topLine=topMult=topSum=0; topNames.Clear(); left=LEN; over=0; begun=false; newBest=false; marked=false; Time.timeScale=1; AudioListener.pause=false; }
  public static void Title(){ if(Replay.on) Replay.End(); mode=Mode.Title; paused=true; Fresh(); Put(0); s.frozen=true; Stage.I.Set(1); Hud.I.Open("title"); }
  // Play from the title keeps the camera's shot and glides behind him; everything else cuts
  public static void Start(Mode m,int at){ bool glide=mode==Mode.Title&&at==0&&spot==0&&s.st==St.Roll&&s.speed<.3f; mode=m; paused=false; if(m!=Mode.Title){ timed=m==Mode.Session; PlayerPrefs.SetInt("timed",timed?1:0); } Fresh(); if(glide){ Replay.Clear(); Stage.I.Set(0); } else { Put(at); Stage.I.Cut(); } Calm(); Hud.I.Open(null); }
  public static void Play()=>Start(timed?Mode.Session:Mode.Free,spot); public static void Restart()=>Start(timed?Mode.Session:Mode.Free,spot);
  // a scripted test took the controls, or something put him elsewhere: the title gets out of the way and touches nothing else
  static void Yield(){ mode=Mode.Free; paused=false; Fresh(); Stage.I.Cut(); Cam.I.Cut(); Hud.I.Open(null); }
  static void Calm(){ Inp.tap=null; Inp.tapHold=false; Inp.Spent(); }
  static void Put(int i){ spot=i; Replay.Clear(); var v=spots[i].Value; bool up=Rider.I&&Rider.I.root; if(up&&Rider.I.rag) Rider.I.Up(); RaycastHit h; float y=Physics.Raycast(new Vector3(v.x,60,v.y),Vector3.down,out h,120,1<<L.Ground)?h.point.y:0; s.Place(new Vector3(v.x,y,v.y),v.z); if(up) Rider.I.Snap(); Cam.I.Cut(); } // at the very start the skater is not built yet
  public static void Go(int i){ if(mode==Mode.Title||mode==Mode.End) Yield(); Wipe(); Put(i); }
  public static void Pause(bool on){ if(mode==Mode.Title||mode==Mode.End){ if(!on) return; Yield(); } paused=on; Time.timeScale=on?0:1; AudioListener.pause=on; if(!on) Calm(); Hud.I.Menu(on); }
  static void Finish(){ mode=Mode.End; paused=true; ease=1; newBest=score>best; if(newBest){ best=score; Keep("best",best); } PlayerPrefs.Save(); Hud.I.Open("end"); }
  static void Win(Goal g){ g.done=true; Keep("g_"+g.id,1); Hud.I.Toast(g.text); Sfx.I.Shot("good",.5f,s.pos); }

  public static void Tick(float dt){ if(s==null) return; float ud=Mathf.Min(Time.unscaledDeltaTime,.1f); Inp.Read(Time.unscaledDeltaTime); var c=Inp.c; if((mode==Mode.Title||mode==Mode.End)&&Inp.bot!=null){ Yield(); }
    if(mode==Mode.Title){ Hud.I.Nav(c); Inp.c=new Cmd(); return; }
    if(mode==Mode.End){ if(ease>0){ ease=Mathf.MoveTowards(ease,0,ud*1.1f); Time.timeScale=ease; if(ease<=0) AudioListener.pause=true; } if(c.reset){ Restart(); return; } Hud.I.Nav(c); Inp.c=new Cmd(); return; }
    if(paused){ Hud.I.Nav(c); return; }
    if(c.pause){ if(Replay.on) Replay.End(); else Pause(true); return; } if(c.replay){ if(Replay.on) Replay.End(); else Replay.Begin(); return; }
    if(Replay.on){ if(c.cam) Replay.cam=(Replay.cam+1)%Replay.Cams; if(Edge(c.push)) Replay.paused=!Replay.paused; if(Replay.cam!=2&&Mathf.Abs(c.move.x)>.3f) Replay.Scrub(c.move.x*dt*2.2f); Replay.speed=c.slide||c.slow?.25f:1; Replay.Step(dt); was=c.push; return; } was=c.push;
    if(c.cam){ Cam.I.mode=(Cam.I.mode+1)%3; PlayerPrefs.SetInt("cam",Cam.I.mode); } if(c.mark&&s.st==St.Roll){ s.Mark(); markP=s.pos; marked=true; Hud.I.Place("Marker set"); } if(c.reset){ if(Rider.I.rag) Rider.I.Up(); Wipe(); s.Reset(); Rider.I.Snap(); Cam.I.Cut(); Hud.I.Quiet(); } Time.timeScale=Mathf.MoveTowards(Time.timeScale,c.slow&&s.st!=St.Bail?.35f:1,Time.unscaledDeltaTime*5);
    if(s.st==St.Bail){ bailT+=dt; if(bailT>2.6f||bailT>.7f&&c.push){ var r=Rider.I; var p=r.Focus; float yw=Mathf.Atan2(s.bailV.x,s.bailV.z)*Mathf.Rad2Deg; RaycastHit h; r.Up(); if(p.y>-12&&Physics.Raycast(p+Vector3.up*1.2f,Vector3.down,out h,5,1<<L.Ground)&&h.normal.y>.9f&&h.collider.name!="eau"&&!Physics.CheckSphere(h.point+Vector3.up*.7f,.35f,(1<<L.Prop)|(1<<L.Ground))) s.Place(h.point,yw,false); else s.Reset(); r.Snap(); Cam.I.Cut(); } }
    if(lineN>0){ if(s.st==St.Roll&&s.manualDir==0){ link+=dt; if(link>LINK||s.speed<.3f) Bank(); } else link=0; }
    if(mode==Mode.Session){ if(!begun) begun=s.speed>.5f||s.st==St.Air; else if(left>0) left=Mathf.Max(0,left-ud); else { over+=ud; if(over>15) Bank(); if(lineN==0&&(s.st==St.Roll||s.st==St.Bail&&bailT>1)){ Finish(); return; } } } // time is up: the line he is in still counts
    if(s.st==St.Roll&&s.surf=="bois"&&s.pos.y-0>2){ foreach(var g in goals) if(g.id=="bridge"&&!g.done) Win(g); } Near(ud); Replay.Rec(dt); }
  static bool was; static bool Edge(bool b)=>b&&!was;
  // names the place he rolls into
  static float nearT; static int near=-1; static void Near(float dt){ nearT-=dt; if(nearT>0) return; nearT=.5f; int b=-1; float bd=38*38; for(int i=0;i<spots.Count;i++){ var v=spots[i].Value; float x=s.pos.x-v.x,z=s.pos.z-v.y,d=x*x+z*z; if(d<bd){ bd=d; b=i; } } if(b>=0&&b!=near){ near=b; Hud.I.Place(spots[b].Key); } } }

// The title's camera: a long lens low beside him, drifting. When play starts it glides over to the playing camera
[DefaultExecutionOrder(150)] public class Stage : MonoBehaviour { public static Stage I; Camera c; float w,to,t; bool foc; void Awake(){ I=this; c=GetComponent<Camera>(); }
  public void Set(float k){ to=k; if(k>0){ w=1; t=0; } } public void Cut(){ w=to=0; if(foc){ foc=false; Sky.Focus(null,0); } }
  void LateUpdate(){ if(w<=0||Time.deltaTime<=0||Skate.I==null||Rider.I==null||Rider.I.root==null) return; t+=Time.deltaTime; w=Mathf.MoveTowards(w,to,Time.deltaTime/1.3f); if(w<=0){ Cut(); return; } float k=Mathf.SmoothStep(0,1,w); var f=Skate.I.pos+Vector3.up*.98f; bool tall=c.aspect<1;
    float a=Skate.I.rot.eulerAngles.y+AZ+Mathf.Sin(t*.07f)*9,d=(tall?6.6f:DIST)-Mathf.Sin(t*.05f)*.35f,fv=tall?40:FOV; var dir=Quaternion.Euler(0,a,0)*Vector3.forward; var p=f+dir*d+Vector3.up*(HGT-.98f+Mathf.Sin(t*.09f)*.05f); float hx=Mathf.Tan(fv*.5f*Mathf.Deg2Rad)*c.aspect; var q=Quaternion.LookRotation(f-p); q=q*Quaternion.Euler(tall?2:PIT,-Mathf.Atan(hx*(tall?0:.42f))*Mathf.Rad2Deg,0);
    if(k<.999f){ Polar(transform.position,transform.rotation,f,out var g); Polar(p,q,f,out var h); /* round him, never through him */ a=Mathf.LerpAngle(g.a,h.a,k); d=Mathf.Lerp(g.r,h.r,k)+Mathf.Sin(k*Mathf.PI)*.8f; p=f+Quaternion.Euler(0,a,0)*Vector3.forward*d+Vector3.up*Mathf.Lerp(g.y,h.y,k); q=Quaternion.Euler(Mathf.LerpAngle(g.pit,h.pit,k),a+180+Mathf.LerpAngle(g.yaw,h.yaw,k),0); } transform.SetPositionAndRotation(p,q); c.fieldOfView=Mathf.Lerp(c.fieldOfView,fv,k); foc=true; Sky.Focus(c,Mathf.Max(.5f,Vector3.Distance(transform.position,f))); }
  struct Pol { public float a,r,y,yaw,pit; } static void Polar(Vector3 p,Quaternion q,Vector3 f,out Pol o){ var v=p-f; var e=q.eulerAngles; o.a=Mathf.Atan2(v.x,v.z)*Mathf.Rad2Deg; o.r=new Vector2(v.x,v.z).magnitude; o.y=v.y; o.yaw=Mathf.DeltaAngle(o.a+180,e.y); o.pit=Mathf.DeltaAngle(0,e.x); }
  public static float AZ=38,DIST=5.2f,HGT=.75f,FOV=32,PIT=-3; public static string Aim(float az,float d,float h,float fov,float pit){ AZ=az; DIST=d; HGT=h; FOV=fov; PIT=pit; return "aim"; } }
}
