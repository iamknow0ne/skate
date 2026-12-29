"""Add the arcade integration to the packaged site, leaving Unity previews alone."""
import json
import sys
from pathlib import Path

site = Path(sys.argv[1])
index = site / "index.html"
page = index.read_text(encoding="utf-8")
loader = Path(__file__).with_name("cloud.html").read_text(encoding="utf-8")
if 'data-hostin-sync' not in page:
    page = page.replace("</head>", loader + "</head>", 1)
page = page.replace('rel="apple-touch-icon" href="icon.png"',
                    'rel="apple-touch-icon" sizes="180x180" href="home-180.png"')
if (page.count('data-hostin-sync') != 1
        or page.count('rel="manifest" href="app.webmanifest"') != 1
        or page.count('rel="apple-touch-icon"') != 1
        or 'href="home-180.png"' not in page):
    sys.exit("Check the Pavé template before publishing the arcade integration.")
index.write_text(page, encoding="utf-8")

manifest = site / "app.webmanifest"
app = json.loads(manifest.read_text(encoding="utf-8"))
app["id"] = app["start_url"]
app["icons"] = [
    {"src": f"home-{size}.png", "sizes": f"{size}x{size}",
     "type": "image/png", "purpose": purpose}
    for size, purpose in [(192, "any"), (512, "any"), (512, "maskable")]
]
data = json.dumps(app, indent=2, ensure_ascii=False) + "\n"
manifest.write_text(data, encoding="utf-8")
# Keep the original URL available to previously installed arcade clients.
(site / "manifest.webmanifest").write_text(data, encoding="utf-8")
