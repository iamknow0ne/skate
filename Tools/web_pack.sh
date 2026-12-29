#!/bin/bash
# Web/Out/{web,phone} -> Web/Site, the folder GitHub Pages serves. Everything heavy is gzipped; the page unpacks it.
cd "$(dirname "$0")/../Web"; rm -rf Site; mkdir -p Site; cp Out/web/{index.html,icon.png,title.ttf,text.ttf} Site/; cp -R Out/web/StreamingAssets Site/; touch Site/.nojekyll
for k in web phone; do [ -d Out/$k/Build ] || continue; d=Site/Build; [ $k = phone ] && d=Site/phone/Build; mkdir -p $d; t=0; for f in Out/$k/Build/*; do n=$(basename "$f"); n=pave.${n#*.}; gzip -9 -n -c "$f" > "$d/$n.gz"; s=$(stat -f%z "$d/$n.gz"); t=$((t+s)); echo "$k $n $(stat -f%z "$f") -> $s"; done
printf '{"total":%d,"data":"pave.data","code":"pave.wasm","framework":"pave.framework.js","loader":"pave.loader.js"}' $t > $d/files.json; done
cp Assets/WebGLTemplates/Pave/{index.html,app.webmanifest} Site/
[ -d Site/phone ] || sed -i '' 's/<canvas id="c"/<script>window.PAVE_PHONE_BUILD=false<\/script><canvas id="c"/' Site/index.html
v=$(date +%Y%m%d%H%M); sed -i '' "s/V='[^']*'/V='$v'/" Site/index.html; sips -Z 256 Site/icon.png >/dev/null; du -sh Site; find Site -size +90M
