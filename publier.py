"""Publie ce qui est arrivé à l'heure : Reels (plan.json), images et carrousels (posts.json).
Programme aussi chez Meta les Reels Facebook des 48 h à venir.
  python publier.py                 publie
  python publier.py --essai         vérifie l'accès, les fichiers en ligne et la préparation d'un Reel, sans rien publier
"""
import datetime as dt, json, sys, urllib.request
from meta import B, IG, MEDIAS, PAGE, TOK, TZ, appel, attendre

LIEUX = {"douala": "114961371848700", "yaounde": "2215288502093864"}
RETARD_MAX = dt.timedelta(hours=10)
maintenant = dt.datetime.now(TZ)
lire = lambda p: json.load(open(p, encoding="utf-8"))
heure = lambda it: dt.datetime.strptime(f"{it['date']} {it['heure']}", "%Y-%m-%d %H:%M").replace(tzinfo=TZ)

heure_ig = lambda it: heure({"date": it.get("ig_date", it["date"]), "heure": it.get("ig_heure", it["heure"])})  # horaire propre à Instagram, sinon celui du plan


def ecrire(p, d):
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def erreur(it, ou, e):
    print("ÉCHEC", ou, it.get("video") or it.get("nom"), ":", e)
    it.setdefault("erreurs", []).append(f"{maintenant:%m-%d %H:%M} {ou} : {e}")


def conteneur(params, it):
    """Avec le lieu ; si Meta refuse le lieu, sans."""
    lid = LIEUX.get(it.get("lieu", ""))
    if lid:
        try:
            return appel("POST", f"{B}/{IG}/media", {**params, "location_id": lid})["id"]
        except RuntimeError as e:
            if "location" not in str(e).lower():
                raise
            it.setdefault("erreurs", []).append(f"lieu refusé : {e}")
    return appel("POST", f"{B}/{IG}/media", params)["id"]


def reel(it):
    """« essai » à oui : Reel d'essai, montré aux non-abonnés et absent du profil tant que Rick ne le partage pas dans l'appli."""
    p = {"media_type": "REELS", "caption": it["description"], "video_url": MEDIAS + it["video"]}
    if it.get("essai") == "oui":
        return conteneur({**p, "trial_params": json.dumps({"graduation_strategy": "MANUAL"})}, it)
    return conteneur({**p, "share_to_feed": "true"}, it)


def images(it):
    urls = [MEDIAS + f for f in it["fichiers"]]
    if len(urls) == 1:
        return conteneur({"image_url": urls[0], "caption": it["description"]}, it)
    enfants = []
    for u in urls[:10]:
        e = appel("POST", f"{B}/{IG}/media", {"image_url": u, "is_carousel_item": "true"})["id"]
        attendre(e); enfants.append(e)
    return conteneur({"media_type": "CAROUSEL", "children": ",".join(enfants), "caption": it["description"]}, it)


def mots(t):
    """Instagram retire les lignes vides en trop : on compare les mots, pas les espaces."""
    return (t or "").split()


def deja_en_ligne(it):
    """Même légende publiée depuis moins de 20 h : un passage précédent a publié sans pouvoir l'enregistrer."""
    for m in appel("GET", f"{B}/{IG}/media", {"fields": "id,caption,timestamp", "limit": "25"}).get("data", []):
        age = maintenant - dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        if age < dt.timedelta(hours=20) and mots(m.get("caption")) == mots(it["description"]):
            return m["id"]


def instagram(p, preparer):
    plan = lire(p)
    for it in plan:
        if it["instagram"] != "à programmer" or heure_ig(it) > maintenant:
            continue
        if maintenant - heure_ig(it) > RETARD_MAX:
            it["instagram"] = "raté (plus de 10 h de retard)"
        else:
            try:
                mid = deja_en_ligne(it)
                if not mid:
                    cid = preparer(it); attendre(cid)
                    mid = appel("POST", f"{B}/{IG}/media_publish", {"creation_id": cid})["id"]
                it["instagram"] = f"publié {maintenant:%Y-%m-%d %H:%M} · media {mid}" + (" · essai" if it.get("essai") == "oui" else "")
                print("Instagram :", it.get("video") or it["nom"])
                if "fichiers" in it and it.get("facebook") == "oui":
                    try:
                        it["facebook"] = f"publié · {facebook_images(it)}"
                    except Exception as e:
                        erreur(it, "facebook images", e)
            except Exception as e:
                erreur(it, "instagram", e)
        ecrire(p, plan)


def facebook_images(it):
    photo = lambda f, **k: appel("POST", f"{B}/{PAGE}/photos", {"url": MEDIAS + f, **k})["id"]
    if len(it["fichiers"]) == 1:
        return photo(it["fichiers"][0], message=it["description"])
    ids = [photo(f, published="false") for f in it["fichiers"]]
    return appel("POST", f"{B}/{PAGE}/feed", {"message": it["description"], **{f"attached_media[{k}]": json.dumps({"media_fbid": i}) for k, i in enumerate(ids)}})["id"]


def facebook_reels(p, limite=6):
    """Par petits lots : trop de programmations d'affilée déclenchent l'anti-spam de Meta."""
    plan = lire(p)
    for it in plan:
        q = heure(it)
        if limite == 0 or it["facebook"] != "à programmer" or q > maintenant + dt.timedelta(hours=48):
            continue
        if q < maintenant + dt.timedelta(minutes=15):  # Meta refuse une heure trop proche : programmé 20 min plus tard
            if maintenant - q > RETARD_MAX:
                it["facebook"] = "raté (plus de 10 h de retard)"; ecrire(p, plan); continue
            q = maintenant + dt.timedelta(minutes=20)
        try:
            brut = urllib.request.urlopen(MEDIAS + it["video"], timeout=300).read()
            d = appel("POST", f"{B}/{PAGE}/video_reels", {"upload_phase": "start"})
            appel("POST", d["upload_url"], brut=brut, headers={"Authorization": f"OAuth {TOK}", "offset": "0", "file_size": str(len(brut)), "Content-Type": "application/octet-stream"})
            appel("POST", f"{B}/{PAGE}/video_reels", {"upload_phase": "finish", "video_id": d["video_id"], "video_state": "SCHEDULED", "scheduled_publish_time": str(int(q.timestamp())), "description": it["description"]})
            it["facebook"] = f"programmé (API) · video {d['video_id']}"
            print("Facebook programmé :", it["date"], it["heure"], it["video"])
        except Exception as e:
            erreur(it, "facebook", e)
            if len([x for x in it["erreurs"] if "facebook" in x]) >= 5:
                it["facebook"] = "abandonné après 5 échecs"
        limite -= 1
        ecrire(p, plan)


def essai():
    print("Compte Instagram :", appel("GET", f"{B}/{IG}", {"fields": "username"})["username"], "| Page :", appel("GET", f"{B}/{PAGE}", {"fields": "name"})["name"])
    plan, posts = lire("plan.json"), lire("posts.json")
    noms = {it["video"] for it in plan if "à programmer" in (it["instagram"], it["facebook"])} | {f for it in posts if it["instagram"] == "à programmer" for f in it["fichiers"]}
    absents = []
    for n in sorted(noms):
        try:
            urllib.request.urlopen(urllib.request.Request(MEDIAS + n, method="HEAD"), timeout=60)
        except Exception:
            absents.append(n)
    print(len(noms), "fichiers attendus,", len(absents), "absents", absents)
    for nom, lot, f in (("Reel", plan, reel), ("carrousel", [x for x in posts if len(x["fichiers"]) > 1], images)):
        it = next((x for x in lot if x["instagram"] == "à programmer"), None)
        if not it:
            print(nom, ": plus rien à programmer"); continue
        attendre(f(dict(it))); print(nom, "accepté par Instagram, non publié")
    if absents:
        raise SystemExit(1)


if __name__ == "__main__":
    if "--essai" in sys.argv:
        essai()
    else:
        instagram("plan.json", reel)
        instagram("posts.json", images)
        facebook_reels("plan.json")
