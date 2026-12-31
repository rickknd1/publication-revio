"""Met la description de plan.json sur les Reels Facebook déjà programmés. L'heure ne change pas, et une vidéo publiée n'est pas touchée."""
import datetime as dt, json, re, sys
from meta import B, TZ, appel

echec, maintenant = False, dt.datetime.now(TZ).strftime("%Y-%m-%d %H:%M")
lire = lambda i: appel("GET", f"{B}/{i}", {"fields": "description,published,status"})
mots = lambda t: (t or "").split()
for it in json.load(open("plan.json", encoding="utf-8")):
    m = re.fullmatch(r"programmé \(API\) · video (\d+)", it["facebook"])
    if not m or f"{it['date']} {it['heure']}" <= maintenant: continue
    try:
        avant = lire(m[1])
        if avant.get("published") is not False or mots(avant.get("description")) == mots(it["description"]): continue
        appel("POST", f"{B}/{m[1]}", {"description": it["description"]})
        apres = lire(m[1]); phase = lambda v: (v.get("status") or {}).get("publishing_phase")
        ok = mots(apres.get("description")) == mots(it["description"]) and phase(avant) == phase(apres) and apres.get("published") is False
        echec |= not ok
        print("Texte Facebook", "à jour" if ok else "À VÉRIFIER", ":", it["date"], it["heure"], it["video"], phase(apres))
    except RuntimeError as e:
        echec = True; print("ÉCHEC", it["video"], e)
sys.exit(1 if echec else 0)
