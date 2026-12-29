using UnityEngine; using System.Collections.Generic; using System.Text;
namespace Pave {
// One body pose in the board's axes: z along the board, x towards a regular skater's toes, y up. Lengths are shares of the leg. Index 0 is the left limb.
public class Body3 { public Vector3 hip; public readonly Quaternion[] q=new Quaternion[8]; public readonly Vector3[] leg=new Vector3[2],knee=new Vector3[2],toe=new Vector3[2],ua=new Vector3[2],fa=new Vector3[2];
  public void Set(Body3 o){ hip=o.hip; for(int i=0;i<8;i++) q[i]=o.q[i]; for(int i=0;i<2;i++){ leg[i]=o.leg[i]; knee[i]=o.knee[i]; toe[i]=o.toe[i]; ua[i]=o.ua[i]; fa[i]=o.fa[i]; } }
  public void Mix(Body3 o,float w){ if(w<=0) return; if(w>=1){ Set(o); return; } hip=Vector3.Lerp(hip,o.hip,w); for(int i=0;i<8;i++) q[i]=Quaternion.Slerp(q[i],o.q[i],w); for(int i=0;i<2;i++){ leg[i]=Vector3.Lerp(leg[i],o.leg[i],w); knee[i]=Vector3.Slerp(knee[i],o.knee[i],w); toe[i]=Vector3.Slerp(toe[i],o.toe[i],w); ua[i]=Vector3.Slerp(ua[i],o.ua[i],w); fa[i]=Vector3.Slerp(fa[i],o.fa[i],w); } }
  static Vector3 X(Vector3 v)=>new Vector3(-v.x,v.y,v.z); static Quaternion X(Quaternion a)=>new Quaternion(a.x,-a.y,-a.z,a.w); static void Sw<T>(T[] a,int i,int j){ var t=a[i]; a[i]=a[j]; a[j]=t; }
  // goofy: mirrored across the board. nose: the same trick off the other end
  public void Turn(bool goofy,bool nose){ if(goofy!=nose){ hip=X(hip); for(int i=0;i<8;i++) q[i]=X(q[i]); Sw(q,6,7); foreach(var a in new[]{leg,knee,toe,ua,fa}){ a[0]=X(a[0]); a[1]=X(a[1]); Sw(a,0,1); } } if(nose){ var y=new Quaternion(0,1,0,0); hip=new Vector3(-hip.x,hip.y,-hip.z); for(int i=0;i<8;i++) q[i]=y*q[i]; foreach(var a in new[]{leg,knee,toe,ua,fa}) for(int i=0;i<2;i++) a[i]=new Vector3(-a[i].x,a[i].y,-a[i].z); } } }
// Recorded performances of real skaters, 30 frames a second. Made by Tools/moves.py; source and licence in docs/motion.md
public class Take { public string name; public int pop,land,n; float[] d; const int C=65; static readonly Dictionary<string,Take> all=new Dictionary<string,Take>();
  public static Take Get(string s){ if(all.Count==0) Load(); return all[s]; }
  static void Load(){ var b=Resources.Load<TextAsset>("moves").bytes; int o=0; System.Func<int> I=()=>{ int v=System.BitConverter.ToInt32(b,o); o+=4; return v; }; int k=I(); for(int i=0;i<k;i++){ int l=I(); var t=new Take{name=Encoding.ASCII.GetString(b,o,l)}; o+=l; t.pop=I(); t.land=I(); t.n=I(); int c=I(); t.d=new float[t.n*c]; System.Buffer.BlockCopy(b,o,t.d,0,t.n*c*4); o+=t.n*c*4; all[t.name]=t; } }
  static readonly float[] r=new float[C];
  public void At(float f,Body3 p){ f=Mathf.Clamp(f,0,n-1.001f); int i=(int)f; float x=f-i,x2=x*x,x3=x2*x; int a=Mathf.Max(i-1,0)*C,b=i*C,c=(i+1)*C,e=Mathf.Min(i+2,n-1)*C; float w0=-.5f*x3+x2-.5f*x,w1=1.5f*x3-2.5f*x2+1,w2=-1.5f*x3+2*x2+.5f*x,w3=.5f*x3-.5f*x2; for(int j=0;j<C;j++) r[j]=d[a+j]*w0+d[b+j]*w1+d[c+j]*w2+d[e+j]*w3;
    p.hip=V(0); for(int j=0;j<8;j++){ int z=3+j*4; float m=1/Mathf.Sqrt(r[z]*r[z]+r[z+1]*r[z+1]+r[z+2]*r[z+2]+r[z+3]*r[z+3]+1e-9f); p.q[j]=new Quaternion(r[z]*m,r[z+1]*m,r[z+2]*m,r[z+3]*m); } for(int s=0;s<2;s++){ p.leg[s]=V(35+s*9); p.knee[s]=V(38+s*9).normalized; p.toe[s]=V(41+s*9).normalized; p.ua[s]=V(53+s*6).normalized; p.fa[s]=V(56+s*6).normalized; } }
  static Vector3 V(int i)=>new Vector3(r[i],r[i+1],r[i+2]);
  public void Loop(float a,float b,float t,Body3 p){ float L=b-a; t=Mathf.PingPong(t,L)/L; At(a+L*(.5f-.5f*Mathf.Cos(t*Mathf.PI)),p); } // back and forth between two frames, easing at the ends
  // which performance for which family of tricks (Skate.Fam). The style in the menu decides which skater leads
  static readonly string[] Oll={"ollie1","ollie2","ollie4","kick3"},Kic={"kick1","kick3","kick1","kick3"},Shu={"shuv1","shuv2","ollie1","shuv1"},Var={"kick3","kick1","shuv1","kick1"},Tre={"tre2","tre1","tre2","kick1"},Hee={"heel1","heel2","flip4","heel1"};
  // half turns, by the way his chest opens (frontside or backside, off the tail), alone and with a flip. Shoulders lead, hips follow, the board comes last
  static readonly string[] Fs={"half2","half3","half4"},Bs={"half1","half5"},Fk={"khalf2","half3","khalf2"}; public bool Half=>name[0]=='h'&&name[1]=='a'||name[0]=='k'&&name[1]=='h'; public bool Front=>System.Array.IndexOf(Bs,name)<0;
  public static Take Turn(bool fs,bool flip){ if(force!=null) return Get(force); var L=!fs?Bs:flip?Fk:Fs; return Get(L[(Form.cur+Random.Range(0,2))%L.Length]); }
  static int last=-1; public static string force; public static string Force(string s){ force=s=="0"?null:s; return s; } public static Take Pick(int fam,float high){ if(force!=null) return Get(force); var L=fam<0||fam>=8?Oll:fam==0||fam==7?Shu:fam==3||fam==4?Var:fam==5?Tre:fam==2?Hee:Kic; if(fam<0&&high>.52f) return Get("ollie3"); int k=(Form.cur+(Random.value<.4f?1:0))%4; if(k==last&&Random.value<.6f) k=(k+1)%4; last=k; return Get(L[k]); } }
}
