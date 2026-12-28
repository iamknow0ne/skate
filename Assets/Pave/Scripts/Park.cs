using UnityEngine; using UnityEngine.Rendering; using System; using System.Collections.Generic; using System.Runtime.InteropServices;
namespace Pave {
// The skatepark on Place de la République. Tools/park_geo.py makes the shapes (Resources/park.bytes); this puts them in the world.
// Local frame: x runs along the square away from the terrace steps, z away from the statue. One poured platform holds the bowl; its outside is the quarter pipe, the banks, the stairs and the long ramp.
public static class Park { public static Transform root;
  public const float Yaw=41,Slab=.175f,Deck=1.775f,Plateau=1.195f,BowlR=2.1f,BowlDepth=1.8f,ShallowDepth=1.2f; // heights in the world, metres
  public static readonly Quaternion Rot=Quaternion.Euler(0,Yaw,0); public static Vector3 ToWorld(float x,float y,float z)=>Rot*new Vector3(x,y,z); public static Vector3 ToPark(Vector3 w)=>Quaternion.Inverse(Rot)*w;
  public static readonly Vector3 Center=ToWorld(3,Slab,27),BowlCenter=ToWorld(-10.3f,Deck-BowlDepth,31),ShallowCenter=ToWorld(-10.3f,Deck-ShallowDepth,23.8f);
  public class Spot { public string name; public Vector3 pos; public float yaw; } public static readonly List<Spot> Spots=new List<Spot>();
  // quarter pipes: x of the lip, side they face, height, radius, z from, z to
  public static readonly (float x,int side,float h,float r,float z0,float z1)[] Quarters={(-2f,1,1.6f,2.1f,26.4f,35.7f),(25.6f,-1,1.2f,1.8f,26.2f,35.8f)};
  public static bool Inside(Vector3 w){ var p=ToPark(w); return p.x>-22.4f&&p.x<28.1f&&p.z>14.5f&&p.z<42; }
  // inside the lip of the bowl (12 m round, 8 m shallow end, a neck between them) and below the coping
  public static bool InBowl(Vector3 w){ if(w.y>Deck+.02f||w.y<Deck-BowlDepth-.5f) return false; return OverBowl(w); }
  public static bool OverBowl(Vector3 w){ var p=ToPark(w); float x=p.x+10.3f,a=p.z-31,b=p.z-23.8f; if(x*x+a*a<36||x*x+b*b<16) return true; x=Mathf.Abs(x); if(p.z<24.5f||p.z>28.5f||x>5.54f) return false; float c=p.z-25.508f,f=x-5.541f; return f*f+c*c>3.24f; }
  class Rd { public byte[] b; public int o; public int I(){ int v=BitConverter.ToInt32(b,o); o+=4; return v; } public float F(){ float v=BitConverter.ToSingle(b,o); o+=4; return v; } public Vector3 V(){ return new Vector3(F(),F(),F()); } public string S(){ int n=I(); var s=System.Text.Encoding.UTF8.GetString(b,o,n); o+=n; return s; } public T[] A<T>(int n) where T:struct { int z=Marshal.SizeOf<T>()*n; var a=new T[n]; var h=GCHandle.Alloc(a,GCHandleType.Pinned); Marshal.Copy(b,o,h.AddrOfPinnedObject(),z); h.Free(); o+=z; return a; } }
  static GameObject Obj(string n,int layer=0){ var g=new GameObject(n); g.transform.SetParent(root,false); g.layer=layer; return g; }
  public static void Build(City c){ var ta=Resources.Load<TextAsset>("park"); if(!ta) return; root=new GameObject("park").transform; root.SetParent(c.transform); Spots.Clear(); var r=new Rd{b=ta.bytes}; Resources.UnloadAsset(ta);
    for(int i=r.I();i>0;i--){ string n=r.S(); int nv=r.I(),ni=r.I(); var m=new Mesh{name="park_"+n,indexFormat=nv>65000?IndexFormat.UInt32:IndexFormat.UInt16}; m.vertices=r.A<Vector3>(nv); m.normals=r.A<Vector3>(nv); m.uv=r.A<Vector2>(nv); if(r.I()==1) m.uv2=r.A<Vector2>(nv); m.triangles=r.A<int>(ni); m.RecalculateTangents(); m.UploadMeshData(true); var g=Obj(n); g.AddComponent<MeshFilter>().sharedMesh=m; var mr=g.AddComponent<MeshRenderer>(); mr.sharedMaterial=City.Mat(n=="terre"||n=="lampe"||n=="noir_mat"?n:"park_"+n); mr.shadowCastingMode=n=="tags"?ShadowCastingMode.Off:n=="herbe"||n=="lampe"?ShadowCastingMode.On:ShadowCastingMode.TwoSided; mr.motionVectorGenerationMode=MotionVectorGenerationMode.Camera; }
    for(int i=r.I();i>0;i--){ string n=r.S(); int nv=r.I(),ni=r.I(); var m=new Mesh{name=n,indexFormat=nv>65000?IndexFormat.UInt32:IndexFormat.UInt16}; m.vertices=r.A<Vector3>(nv); m.triangles=r.A<int>(ni); var g=Obj(n,L.Ground); var k=g.AddComponent<MeshCollider>(); k.cookingOptions=MeshColliderCookingOptions.EnableMeshCleaning|MeshColliderCookingOptions.WeldColocatedVertices|MeshColliderCookingOptions.UseFastMidphase; k.sharedMesh=m; }
    for(int i=r.I();i>0;i--){ int k=r.I(); City.AddEdge(k,r.A<Vector3>(r.I())); }
    for(int i=r.I();i>0;i--){ var p=r.V(); var s=r.V(); var g=Obj("metal",L.Prop); g.transform.SetPositionAndRotation(p,Quaternion.Euler(0,r.F(),0)); g.AddComponent<BoxCollider>().size=s; }
    for(int i=r.I();i>0;i--){ string n=r.S(); var p=r.V(); float a=r.F(),k=r.F(); City.Part q; if(!c.parts.TryGetValue(n,out q)) continue; var g=Obj(n,L.Prop); g.transform.SetPositionAndRotation(p,Quaternion.Euler(0,a,0)); g.transform.localScale=Vector3.one*k; g.AddComponent<MeshFilter>().sharedMesh=q.m; var mr=g.AddComponent<MeshRenderer>(); mr.sharedMaterials=q.mats; mr.motionVectorGenerationMode=MotionVectorGenerationMode.Camera; if(n.StartsWith("jeune")){ var t=g.AddComponent<CapsuleCollider>(); t.radius=.09f; t.height=5; t.center=new Vector3(0,2.4f,0); } else { var b=g.AddComponent<BoxCollider>(); b.size=n=="banc"?new Vector3(2.2f,.46f,.88f):new Vector3(.58f,.98f,.58f); b.center=new Vector3(0,b.size.y/2,0); } }
    for(int i=r.I();i>0;i--){ string n=r.S(); var p=r.V(); Spots.Add(new Spot{name=n,pos=p,yaw=r.F()}); }
    for(int i=r.I();i>0;i--){ var p=r.V(); float a=r.F(); Lamp(p,a); }
    Physics.SyncTransforms(); }
#if !PAVE_WEB
  static void Lamp(Vector3 p,float yaw){ var g=Obj("lamp"); g.transform.SetPositionAndRotation(p,Quaternion.Euler(58,yaw,0)); var l=g.AddComponent<Light>(); l.type=LightType.Spot; l.spotAngle=118; l.innerSpotAngle=60; l.range=26; l.shadows=LightShadows.Soft; var h=g.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>(); l.lightUnit=LightUnit.Lumen; l.intensity=UnityEngine.Rendering.LightUnitUtils.ConvertIntensity(l,14000,LightUnit.Lumen,UnityEngine.Rendering.LightUnitUtils.GetNativeLightUnit(LightType.Spot)); l.useColorTemperature=true; l.colorTemperature=3000; h.SetShadowResolutionOverride(false); h.fadeDistance=120; h.volumetricDimmer=.5f; l.enabled=Cfg.hour>21.2f||Cfg.hour<5.8f; Sky.lamps.Add(l); }
  // puts the skater on a spot: 0 flat approach ... (for tests and films)
  public static string To(int i){ var s=Spots[i]; Skate.I.Place(s.pos+Vector3.up*.2f,s.yaw); Rider.I.Snap(); Cam.I.Cut(); return s.name+" "+s.pos.ToString("F2")+" yaw "+s.yaw; }
  // a still from a point in the park's own frame: height above the ground there, heading and pitch in the park's frame
  public static string Shot(string file,float x,float y,float z,float yaw,float pit,float fov=60,int w=1600,int h=900){ var p=ToWorld(x,0,z); return Snap.Go(file,p.x,y,p.z,yaw+Yaw,pit,fov,w,h,28); }
  // drops rays all over the park and compares with the ground under it
  public static string Check(){ int n=0,holes=0,low=0; float worst=0; var cols=new Dictionary<string,int>(); for(float x=-22;x<28;x+=.083f) for(float z=14.6f;z<41.5f;z+=.071f){ var h=Physics.RaycastAll(ToWorld(x,9,z),Vector3.down,14,1<<L.Ground); float a=-99,b=-99; string nm=""; foreach(var q in h){ if(q.collider.transform.parent==root){ if(q.point.y>a){ a=q.point.y; nm=q.collider.name; } } else b=Mathf.Max(b,q.point.y); } n++; if(a<-50){ if(x>-17.9f&&x<27.9f&&z>15.5f&&z<38.9f) holes++; continue; } int k; cols.TryGetValue(nm,out k); cols[nm]=k+1; if(a<b){ low++; worst=Mathf.Min(worst,a-b); } } var sb=new System.Text.StringBuilder(); foreach(var k in cols) sb.Append(k.Key+" "+k.Value+" "); return n+" rays, holes "+holes+", ground above "+low+" worst "+worst.ToString("F4")+" | "+sb; }
#else
  static void Lamp(Vector3 p,float yaw){ }
#endif
}
}
