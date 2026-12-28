using UnityEngine; using System.Collections; using System.Collections.Generic; using System.IO;
namespace Pave {
public class Boot : MonoBehaviour { public static Boot I; public Skate sk; void Awake(){ I=this; Time.fixedDeltaTime=1/120f; Time.maximumDeltaTime=.05f; Physics.gravity=new Vector3(0,-9.81f,0); Application.targetFrameRate=-1; Physics.IgnoreLayerCollision(L.Body,L.Body,false); Cfg.Load(); Sky.Make(); var c=new GameObject("Camera"); c.tag="MainCamera"; var cam=c.AddComponent<Camera>(); cam.nearClipPlane=.06f; cam.farClipPlane=1800; cam.fieldOfView=62; Sky.Eye(c); c.AddComponent<AudioListener>(); c.AddComponent<Cam>(); c.transform.position=new Vector3(-20,3,-20); gameObject.AddComponent<Hud>(); }
  IEnumerator Start(){ var mc=Camera.main; mc.enabled=false; yield return Files.Fetch(); var city=new GameObject("City").AddComponent<City>(); yield return city.Load(); sk=new GameObject("Skate").AddComponent<Skate>(); sk.goofy=Cfg.goofy; sk.gameObject.AddComponent<Rider>(); sk.gameObject.AddComponent<Sfx>(); sk.gameObject.AddComponent<Vfx>(); sk.Place(new Vector3(24,0,-14),345); Sky.Probes(); Sky.Quality(); Game.Begin(sk); yield return null; mc.enabled=true; Files.Drop(); } }
public static class Cfg { public static bool goofy,clouds=true,gi=true; public static float vol=1,sens=1,hour=17.2f; public static int quality=2; public static void Load(){ goofy=PlayerPrefs.GetInt("goofy",0)==1; vol=PlayerPrefs.GetFloat("vol",1); sens=PlayerPrefs.GetFloat("sens",1); hour=PlayerPrefs.GetFloat("hour",17.2f); quality=PlayerPrefs.GetInt("quality",2); Form.cur=PlayerPrefs.GetInt("form",0); Inp.sens=sens; AudioListener.volume=vol; } public static void Save(){ PlayerPrefs.SetInt("goofy",goofy?1:0); PlayerPrefs.SetFloat("vol",vol); PlayerPrefs.SetFloat("sens",sens); PlayerPrefs.SetFloat("hour",hour); PlayerPrefs.SetInt("quality",quality); PlayerPrefs.SetInt("form",Form.cur); PlayerPrefs.Save(); Inp.sens=sens; AudioListener.volume=vol; } }
// The city's data files: read from disk in the Mac game, fetched and unpacked in the browser (see Web/).
public static partial class Files {
#if !PAVE_WEB
  public static IEnumerator Fetch(){ yield break; } public static byte[] Get(string n)=>File.ReadAllBytes(Application.streamingAssetsPath+"/City/"+n); public static void Drop(){}
#endif
}
}
