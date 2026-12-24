"""Refait les dates du plan en mélangeant les styles, sans renvoyer aucune vidéo.
  python replanifier.py 2026-12-26            montre le résultat sans rien écrire
  python replanifier.py 2026-12-26 --ecrire   écrit plan.json (à pousser ensuite)
Ne touche qu'aux Reels encore « à programmer » sur Instagram ET Facebook, à partir de la date donnée.
Règles : un métier une fois par jour au plus, et si possible pas deux jours de suite ; chaque style change d'heure tous les jours, pour ne pas confondre l'effet du style et celui de l'heure."""
import collections, datetime as dt, json, sys

HEURES = ["09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "16:00", "17:00", "18:00"]  # 15 h : image ou carrousel
FAMILLES = {"onglerie": "ongles", "costume": "pressing", "bonbonne": "gaz", "contours": "barbier", "barbe": "barbier", "coiffeuse": "coiffure", "perruque": "coiffure", "maquilleuse": "maquillage", "repas": "restaurant", "gateau": "patisserie"}


def style(x):
    v = x["video"]
    if x.get("style") in ("3d-mixte", "3d-humain"): return x["style"]
    if "_jouet" in v or "_motion" in v: return "3d-three"
    if "_dessin" in v: return "dessin"
    return "montage" if x["dossier"] == "metiers_fidelia" else "3d-blender"


def metier(x):
    m = x["video"].split("_")[0].removesuffix(".mp4")
    return FAMILLES.get(m, m)


def refaire(plan, debut):
    images = {(x["date"], x["heure"]) for x in json.load(open("posts.json", encoding="utf-8"))}
    for x in plan: x["style"] = style(x)
    libre = lambda x: x["date"] >= debut and x["instagram"] == x["facebook"] == "à programmer"
    files, fixes = collections.defaultdict(list), [x for x in plan if not libre(x)]
    for x in plan:
        if libre(x): files[x["style"]].append(x)
    jour, sortie = dt.date.fromisoformat(debut), []
    while any(files.values()):
        d = jour.isoformat(); n = (jour - dt.date(2026, 12, 26)).days
        pris, occupe = {metier(x) for x in fixes if x["date"] == d}, {x["heure"] for x in fixes if x["date"] == d}
        # patron du jour, tourné d'un cran différent chaque jour
        patron = ["3d-three", "dessin", "3d-blender", "dessin", "montage", "dessin", "3d-three", "3d-blender", "dessin"]
        k = (n * 2) % 9; patron = patron[k:] + patron[:k]
        for h, s in zip(HEURES, patron):
            if h in occupe or (d, h) in images: continue
            if d < "2026-12-26": s = "dessin"   # jours déjà pleins de montages et de Blender
            voisins = {metier(y) for y in fixes + sortie if y["date"] in ((jour - dt.timedelta(days=1)).isoformat(), (jour + dt.timedelta(days=1)).isoformat())}
            x = next((y for y in files[s] if metier(y) not in pris | voisins), None) or next((y for y in files[s] if metier(y) not in pris), None)
            if not x: continue
            files[s].remove(x); pris.add(metier(x)); x["date"], x["heure"] = d, h; sortie.append(x)
        jour += dt.timedelta(days=1)
    return sorted(fixes + sortie, key=lambda x: (x["date"], x["heure"], x["video"]))


if __name__ == "__main__":
    plan = json.load(open("plan.json", encoding="utf-8")); avant = sorted(x["video"] for x in plan)
    plan = refaire(plan, sys.argv[1]); assert sorted(x["video"] for x in plan) == avant, "vidéos perdues"
    creneaux = [(x["date"], x["heure"]) for x in plan]; assert len(set(creneaux)) == len(creneaux), "deux vidéos à la même heure"
    for d in sorted({x["date"] for x in plan}):
        L = [x for x in plan if x["date"] == d]; m = [metier(x) for x in L]
        print(d, len(L), dict(collections.Counter(x["style"] for x in L)), "" if len(set(m)) == len(m) else "MÉTIER EN DOUBLE", " ".join(f"{x['heure'][:2]}h {x['video'].split('.')[0].split('__')[0]}" for x in L) if "--detail" in sys.argv else "")
    if "--ecrire" in sys.argv: json.dump(plan, open("plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
