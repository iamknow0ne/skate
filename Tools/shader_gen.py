# Writes Assets/Pave/Ville/Shaders/Ville.shader from the installed HDRP Lit shader, with our surface function in place of Lit's.
import glob,os,re
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../'); S=A+'Assets/Pave/Ville/Shaders/'; os.makedirs(S,exist_ok=True)
p=glob.glob(A+'Library/PackageCache/com.unity.render-pipelines.high-definition@*/Runtime/Material/Lit/Lit.shader')[0]; t=open(p).read()
i=[m.start() for m in re.finditer(r'\n    SubShader\n',t)]; t=t[:i[1]]+'\n    FallBack "Hidden/HDRP/FallbackError"\n    CustomEditor "Rendering.HighDefinition.LitGUI"\n}\n' # raster passes only
t=t.replace('Shader "HDRP/Lit"','// Made by Tools/shader_gen.py from HDRP/Lit; the city\'s surfaces are in PaveData.hlsl\nShader "Pave/Ville"',1).replace('"Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Lit/LitData.hlsl"','"Assets/Pave/Ville/Shaders/PaveData.hlsl"')
t=t.replace('    Properties\n    {\n','    Properties\n    {\n        [NoScaleOffset] _PaveNoise("Noise", 2D) = "gray" {}\n        [NoScaleOffset] _PaveTag("Tags", 2D) = "black" {}\n        [NoScaleOffset] _PaveShop("Shops", 2D) = "black" {}\n        [NoScaleOffset] _PaveLeaf("Leaves", 2D) = "black" {}\n',1)
t=t.replace('    #pragma target 4.5\n','    #pragma target 4.5\n    #pragma shader_feature_local_fragment _ _PAVE_MUR _PAVE_VERRE _PAVE_BOUTIQUE _PAVE_BOIS _PAVE_BANNE _PAVE_TOIT _PAVE_SOL _PAVE_RIDEAU _PAVE_FEUILLE _PAVE_TEINTE\n',1)
for n in('META','TransparentBackface','TransparentDepthPrepass','TransparentDepthPostpass','RayTracingPrepass','FullScreenDebug'): # passes the city never uses
    m=re.search(r'        Pass\n        \{\n            Name "'+n+'"',t)
    if not m: print('no pass',n); continue
    j=t.index('\n        }\n',m.start())+11; t=t[:m.start()]+t[j:]
t=re.sub(r'\n *#pragma multi_compile\w* [^\n]*(LIGHTMAP|SHADOWS_SHADOWMASK|PROBE_VOLUMES|DEBUG_DISPLAY|LOD_FADE)[^\n]*','',t) # no baked light, probes or cross-fades here: a tenth of the variants
open(S+'Ville.shader','w').write(t); print(len(t),t.count('PaveData.hlsl'),re.findall(r'Name "(\w+)"',t))
