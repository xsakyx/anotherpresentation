# Builds one self-contained file (fonts, photos, three.js inside) that works by double-click, offline.
import base64, re, html, pathlib
root = pathlib.Path(__file__).parent
src = (root / "dev.html").read_text(encoding="utf-8")
def data(path, mime):
    return f"data:{mime};base64," + base64.b64encode((root / path).read_bytes()).decode()
out = re.sub(r"url\((assets/fonts/[^)]+\.woff2)\)", lambda m: f"url({data(m.group(1), 'font/woff2')})", src)
out = out.replace('<script src="assets/three.min.js"></script>', "<script>" + (root / "assets/three.min.js").read_text(encoding="utf-8") + "</script>")
imgs = {p.stem: data(p.relative_to(root), "image/webp") for p in (root / "assets/img").glob("*.webp")}
# the deck asks for images by name through IMG(); give it the embedded copies
out = out.replace('const IMG = n => "assets/img/" + n + ".webp";', "const __IMG = " + repr(imgs).replace("'", '"') + "; const IMG = n => __IMG[n];")
out = re.sub(r'src="assets/img/([\w-]+)\.webp"', lambda m: f'src="{imgs[m.group(1)]}"', out)
assert "assets/" not in out.replace("assets/img/\" + n", ""), "a file path is still referenced"
(root / "You are living in the past.html").write_text(out, encoding="utf-8")
(root / "index.html").write_text(out, encoding="utf-8")  # GitHub Pages opens index.html

# phone script from the speaker notes
slides = re.findall(r'<section class="slide"[^>]*>(.*?)</section>', src, re.S)
items = []
for i, b in enumerate(slides, 1):
    h = re.sub(r"<[^>]+>", " ", re.search(r"<h[12][^>]*>(.*?)</h[12]>", b, re.S).group(1))
    n = html.escape(html.unescape(re.search(r"<aside>(.*?)</aside>", b, re.S).group(1).strip()))
    n = re.sub(r"\[(.*?)\]", r"<i>[\1]</i>", n)
    items.append(f"<section><b>{i}</b><h2>{html.escape(' '.join(h.split()))}</h2><p>{n}</p></section>")
words = sum(len(re.sub(r"\[.*?\]", "", re.search(r"<aside>(.*?)</aside>", b, re.S).group(1)).split()) for b in slides)
(root / "Speaker script.html").write_text(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Speaker script</title><style>body{{background:#2b36f5;color:#fbfbfa;font:19px/1.6 system-ui,sans-serif;margin:0 auto;padding:26px 20px 80px;max-width:700px}}
header{{opacity:.75;font-size:14px;margin-bottom:22px}}section{{background:#fbfbfa;color:#16141b;border-radius:18px;padding:18px 20px;margin:12px 0}}
b{{display:inline-block;background:#d6f35b;border-radius:99px;padding:0 10px;font-size:14px}}h2{{font-size:15px;margin:.5em 0;opacity:.6}}p{{margin:0;font-size:20px}}
i{{background:#ff9fd4;font-style:normal;font-size:.8em;border-radius:6px;padding:0 4px}}</style></head><body>
<header>You are living in the past: what to say. About {words} words, roughly 6 minutes. Pink brackets are what to do, not what to say.</header>
{''.join(items)}</body></html>""", encoding="utf-8")
print("built", round(len(out) / 1e6, 2), "MB,", words, "words")
