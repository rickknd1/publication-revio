"""Sur le PC : prend le plan local de C:/taf/publication-revio, prépare les fichiers dans medias/ (vidéos au format attendu
par Meta, images en JPEG) et écrit plan.json et posts.json avec ce qui reste à publier.
  python -P preparer.py [--plans-seuls]"""
import concurrent.futures as cf, json, os, sys
from preparer_video import video
L = "C:/taf/publication-revio"
os.makedirs("medias", exist_ok=True)
reste = lambda it: "à programmer" in (it.get("instagram"), it.get("facebook"))
ecrire = lambda p, d: json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
plan = [it for it in json.load(open(f"{L}/plan.json", encoding="utf-8")) if reste(it)]
posts = [it for it in json.load(open(f"{L}/posts_images.json", encoding="utf-8")) if reste(it)]
images = {}
for it in posts:
    noms = []
    for f in it["fichiers"]:
        n = f"{it['nom']}_{os.path.splitext(os.path.basename(f))[0]}.jpg"; images[n] = f; noms.append(n)
    it["fichiers"] = noms


if "--plans-seuls" not in sys.argv:
    from PIL import Image
    for n, f in images.items():
        if not os.path.exists(f"medias/{n}"):
            Image.open(f).convert("RGB").save(f"medias/{n}", quality=95)
    with cf.ThreadPoolExecutor(3) as x:
        list(x.map(video, plan))
ecrire("plan.json", plan); ecrire("posts.json", posts)
if not os.path.exists("dm_etat.json"):
    json.dump(json.load(open(f"{L}/dm_etat.json")), open("dm_etat.json", "w"), indent=1)
print(len(plan), "Reels,", len(posts), "posts,", len(images), "images")
