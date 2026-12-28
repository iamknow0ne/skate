#if !PAVE_WEB
using UnityEngine; using System.IO; using System.Text; using System.Globalization;
namespace Pave {
// Follows the player's own camera through a scripted run: writes one line per frame, and pictures if asked, so shake, pops and cut-off feet show up as numbers.
[DefaultExecutionOrder(300)] public class CamTest : MonoBehaviour { string name; float len,t,t0; int every,k,n,cols,W,H; RenderTexture rt; Texture2D sheet,one; StringBuilder b=new StringBuilder(); Camera c; static readonly string[] B={"ball_l","ball_r","foot_l","foot_r","head","hand_l","hand_r"};
  // shots: frames from t0, one every "every" frames, n of them (0: numbers only). w<h films as an upright phone
  public static string Go(string name,float len,float t0=0,int every=1,int n=0,int w=640,int h=360){ var x=new GameObject("camtest").AddComponent<CamTest>(); x.name=name; x.len=len; x.t0=t0; x.every=every; x.n=n; x.W=w; x.H=h; return "logging "+name; }
  public static string Run(string name,float x,float z,float yaw,float v0,string steps,float len,float t0=0,int every=1,int n=0,int w=640,int h=360){ Test.Run(name,x,z,yaw,v0,steps,"0,1,0",0,3,len); Cam.I.Cut(); return Go(name,len-.05f,t0,every,n,w,h); }
  // the same from one of the park's marked places; yaw 999 keeps the place's own heading
  public static string At(string name,int spot,float yaw,float v0,string steps,float len,float t0=0,int every=1,int n=0,int w=640,int h=360){ var q=Park.Spots[spot]; return Run(name,q.pos.x,q.pos.z,yaw>=999?q.yaw:yaw,v0,steps,len,t0,every,n,w,h)+" "+q.name; }
  public static string Spots(){ var b=new StringBuilder(); for(int i=0;i<Park.Spots.Count;i++) b.Append(i+" "+Park.Spots[i].name+" "+Park.Spots[i].pos.ToString("F1")+" "+Park.Spots[i].yaw.ToString("F0")+"; "); return b.ToString(); }
  public static string Prog()=>City.ready&&Rider.I&&Rider.I.root?"READY":"LOADING "+City.progress.ToString("F2")+" frame "+Time.frameCount;
  public static string Mode(int m){ Cam.I.mode=m; Cam.I.Cut(); return "mode "+m; } public static string Rep(int on){ if(on>0) Replay.Begin(); else Replay.End(); return "replay "+Replay.on+" "+Replay.Len; } public static string RepCam(int k){ Replay.cam=k; return "cam "+k; }
  void Start(){ c=Cam.I.GetComponent<Camera>(); rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB); rt.Create(); c.targetTexture=rt; if(n>0){ cols=Mathf.Min(n,W>H?5:8); sheet=new Texture2D(W*cols,H*((n+cols-1)/cols),TextureFormat.RGB24,false); } b.Append("t dt st speed px py pz rx ry rz fov bx by bz pvx pvy hid in wx wy wz"); foreach(var q in B) b.Append(" "+q+"_x "+q+"_y"); b.Append('\n'); }
  static string F(float f)=>f.ToString("F5",CultureInfo.InvariantCulture)+" ";
  void LateUpdate(){ if(!Rider.I||Rider.I.root==null||t0<0) return; float dt=Time.deltaTime; t+=dt; var r=Rider.I; var p=c.transform.position; var e=c.transform.eulerAngles; var w=r.board.position; var v=c.WorldToViewportPoint(w+r.board.up*.06f); var pe=r.Focus; var u=c.WorldToViewportPoint(pe); int m=(1<<L.Ground)|(1<<L.Prop); int hid=(Physics.Linecast(w+Vector3.up*.15f,p,m)?1:0)+(Physics.Linecast(pe,p,m)?2:0); int inn=Physics.CheckSphere(p,.07f,m)?1:0;
    b.Append(F(t)+F(dt)+(int)Skate.I.st+" "+F(Skate.I.speed)+F(p.x)+F(p.y)+F(p.z)+F(e.x)+F(e.y)+F(e.z)+F(c.fieldOfView)+F(v.x)+F(v.y)+F(v.z)+F(u.x)+F(u.y)+hid+" "+inn+" "+F(w.x)+F(w.y)+F(w.z)); foreach(var q in B){ var x=c.WorldToViewportPoint(r.Bone(q).position+(q=="head"?Vector3.up*.16f:Vector3.zero)); b.Append(F(x.x)+F(x.y)); } b.Append('\n');
    if(n>0&&t>t0-.15f&&k<n){ c.Render(); if(t>=t0&&(Mathf.RoundToInt((t-t0)*60)%every==0)){ var a=RenderTexture.active; RenderTexture.active=rt; sheet.ReadPixels(new Rect(0,0,W,H),(k%cols)*W,(sheet.height/H-1-k/cols)*H); RenderTexture.active=a; k++; } }
    if(t>=len){ if(sheet){ sheet.Apply(); File.WriteAllBytes("/tmp/lab/cam/"+name+".jpg",sheet.EncodeToJPG(88)); Destroy(sheet); } File.WriteAllText("/tmp/lab/cam/"+name+".txt",b.ToString()); c.targetTexture=null; rt.Release(); File.AppendAllText("/tmp/pave_out.txt","CAMTEST "+name+"\n"); t0=-1; Destroy(gameObject); } } }
}
#endif
