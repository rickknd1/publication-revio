"""Reprogramme sur Facebook des vidéos dont le fichier a été corrigé : retire la publication programmée (jamais une publiée),
puis publier.py la recrée à la même heure avec le nouveau fichier.   python remplacer_facebook.py a.mp4,b.mp4"""
import json, re, sys
from meta import B, appel

plan, echec = json.load(open("plan.json", encoding="utf-8")), False
for nom in [x.strip() for x in sys.argv[1].split(",") if x.strip()]:
    its = [it for it in plan if it["video"] == nom]
    m = re.fullmatch(r"programmé \(API\) · video (\d+)", its[0]["facebook"]) if len(its) == 1 else None
    if not m:
        print("Ignoré (pas de publication programmée unique) :", nom); echec = True; continue
    try:
        v = appel("GET", f"{B}/{m[1]}", {"fields": "published,description"})
        if v.get("published") is not False or (v.get("description") or "").split() != its[0]["description"].split():
            print("Ignoré (déjà publiée ou texte différent) :", nom, v.get("published")); echec = True; continue
        r = appel("DELETE", f"{B}/{m[1]}")
        if not r.get("success"):
            print("Retrait refusé :", nom, r); echec = True; continue
        its[0]["facebook"] = "à programmer"
        json.dump(plan, open("plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Retirée, à reprogrammer :", nom, its[0]["date"], its[0]["heure"])
    except RuntimeError as e:
        print("ÉCHEC", nom, e); echec = True
sys.exit(1 if echec else 0)
