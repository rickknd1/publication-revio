"""Annonce unique (annonce.json) : longue vidéo + story, sur Instagram et Facebook. Chaque envoi réussi est noté : relancer ne republie rien.
Les Reels Facebook de l'API sont limités à 90 s, la longue vidéo part donc en vidéo normale de la Page."""
import json, urllib.request
from meta import B, IG, MEDIAS, PAGE, TOK, appel, attendre
from publier import deja_en_ligne, ecrire, lire

F = "annonce.json"
a = lire(F); fait = a.setdefault("fait", {}); a["erreurs"] = []


def etape(nom, f):
    if fait.get(nom):
        return
    try:
        fait[nom] = f(); print("OK", nom, fait[nom])
    except Exception as e:
        a["erreurs"].append(f"{nom} : {e}"); print("ÉCHEC", nom, ":", e)
    ecrire(F, a)


def ig(params):
    cid = appel("POST", f"{B}/{IG}/media", params)["id"]; attendre(cid)
    return appel("POST", f"{B}/{IG}/media_publish", {"creation_id": cid})["id"]


def fb_story():
    brut = urllib.request.urlopen(MEDIAS + a["story"], timeout=300).read()
    d = appel("POST", f"{B}/{PAGE}/video_stories", {"upload_phase": "start"})
    appel("POST", d["upload_url"], brut=brut, headers={"Authorization": f"OAuth {TOK}", "offset": "0", "file_size": str(len(brut)), "Content-Type": "application/octet-stream"})
    return appel("POST", f"{B}/{PAGE}/video_stories", {"upload_phase": "finish", "video_id": d["video_id"]}).get("post_id") or d["video_id"]


legende = {"description": a["instagram"]}
etape("instagram", lambda: deja_en_ligne(legende) or ig({"media_type": "REELS", "caption": a["instagram"], "share_to_feed": "true", "video_url": MEDIAS + a["video"], "thumb_offset": a["vignette_ms"]}))
etape("facebook", lambda: appel("POST", f"{B}/{PAGE}/videos", {"file_url": MEDIAS + a["video"], "title": a["titre"], "description": a["facebook"]})["id"])
etape("story_instagram", lambda: ig({"media_type": "STORIES", "video_url": MEDIAS + a["story"]}))
etape("story_facebook", fb_story)
for nom, u, champs in (("instagram", "{}", "permalink"), ("facebook", "{}", "permalink_url,status")):
    if fait.get(nom):
        try:
            print("LIEN", nom, json.dumps(appel("GET", f"{B}/{fait[nom]}", {"fields": champs})))
        except Exception as e:
            print("lien", nom, e)
raise SystemExit(1 if a["erreurs"] else 0)
